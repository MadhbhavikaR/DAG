//! Transport-neutral RTSP session admission and lifecycle policy.
//!
//! This module deliberately does not open sockets or start a decoder. A concrete
//! media adapter must not be enabled until the target NVR URI/authentication
//! behavior and JetPack-compatible backend have been validated.

use std::collections::BTreeSet;
use std::error::Error;
use std::fmt::{Display, Formatter};
use std::sync::{Arc, Mutex};

/// Stable identity for a planned NVR stream.
#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
pub struct StreamKey {
    pub channel_id: u8,
    pub profile: StreamProfile,
}

/// Main or substream selection.
#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd)]
pub enum StreamProfile {
    Main,
    Sub,
}

/// Resource policy for on-demand media sessions.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct SessionPolicy {
    max_sessions: usize,
}

impl SessionPolicy {
    /// Construct a policy with a hard limit between 1 and 16 streams.
    pub fn new(max_sessions: usize) -> Result<Self, SessionError> {
        if !(1..=16).contains(&max_sessions) {
            return Err(SessionError::InvalidLimit);
        }
        Ok(Self { max_sessions })
    }

    pub fn max_sessions(self) -> usize {
        self.max_sessions
    }
}

impl Default for SessionPolicy {
    fn default() -> Self {
        Self { max_sessions: 1 }
    }
}

/// Current state of an admitted session lease.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum SessionState {
    Active,
    Cancelled,
    Released,
}

/// Errors returned by the bounded session coordinator.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum SessionError {
    InvalidLimit,
    InvalidChannel,
    CapacityReached,
    AlreadyActive,
    CoordinatorPoisoned,
}

impl Display for SessionError {
    fn fmt(&self, formatter: &mut Formatter<'_>) -> std::fmt::Result {
        let message = match self {
            Self::InvalidLimit => "session limit must be between 1 and 16",
            Self::InvalidChannel => "stream channel must be between 1 and 16",
            Self::CapacityReached => "RTSP session capacity reached",
            Self::AlreadyActive => "stream already has an active session",
            Self::CoordinatorPoisoned => "RTSP session coordinator is unavailable",
        };
        formatter.write_str(message)
    }
}

impl Error for SessionError {}

#[derive(Debug)]
struct CoordinatorState {
    next_id: u64,
    active: BTreeSet<(u64, StreamKey)>,
}

/// Thread-safe admission controller. It allocates no media resources.
#[derive(Clone, Debug)]
pub struct SessionCoordinator {
    policy: SessionPolicy,
    state: Arc<Mutex<CoordinatorState>>,
}

impl SessionCoordinator {
    pub fn new(policy: SessionPolicy) -> Self {
        Self {
            policy,
            state: Arc::new(Mutex::new(CoordinatorState {
                next_id: 1,
                active: BTreeSet::new(),
            })),
        }
    }

    /// Admit one stream only when both its identity and global capacity are free.
    pub fn acquire(&self, key: StreamKey) -> Result<SessionLease, SessionError> {
        if !(1..=16).contains(&key.channel_id) {
            return Err(SessionError::InvalidChannel);
        }

        let mut state = self
            .state
            .lock()
            .map_err(|_| SessionError::CoordinatorPoisoned)?;

        if state.active.iter().any(|(_, active)| *active == key) {
            return Err(SessionError::AlreadyActive);
        }
        if state.active.len() >= self.policy.max_sessions {
            return Err(SessionError::CapacityReached);
        }

        let id = state.next_id;
        state.next_id = state.next_id.checked_add(1).unwrap_or(1);
        state.active.insert((id, key));

        Ok(SessionLease {
            id,
            key,
            coordinator: Arc::clone(&self.state),
            state: SessionState::Active,
        })
    }

    pub fn active_sessions(&self) -> Result<usize, SessionError> {
        self.state
            .lock()
            .map(|state| state.active.len())
            .map_err(|_| SessionError::CoordinatorPoisoned)
    }

    pub fn policy(&self) -> SessionPolicy {
        self.policy
    }
}

/// RAII lease: dropping it releases the admission slot deterministically.
#[derive(Debug)]
pub struct SessionLease {
    id: u64,
    key: StreamKey,
    coordinator: Arc<Mutex<CoordinatorState>>,
    state: SessionState,
}

impl SessionLease {
    pub fn key(&self) -> StreamKey {
        self.key
    }

    pub fn state(&self) -> SessionState {
        self.state
    }

    /// Mark a session cancelled and release its slot immediately.
    ///
    /// A concrete backend must separately observe its cancellation token and
    /// stop I/O/decoding. This lease is only the resource-admission primitive.
    pub fn cancel(&mut self) -> Result<(), SessionError> {
        if self.state == SessionState::Active {
            self.release_slot()?;
            self.state = SessionState::Cancelled;
        }
        Ok(())
    }

    /// Release a completed or failed session slot.
    pub fn release(&mut self) -> Result<(), SessionError> {
        if self.state == SessionState::Active {
            self.release_slot()?;
        }
        self.state = SessionState::Released;
        Ok(())
    }

    fn release_slot(&self) -> Result<(), SessionError> {
        let mut state = self
            .coordinator
            .lock()
            .map_err(|_| SessionError::CoordinatorPoisoned)?;
        state.active.remove(&(self.id, self.key));
        Ok(())
    }
}

impl Drop for SessionLease {
    fn drop(&mut self) {
        if self.state == SessionState::Active {
            let _ = self.release_slot();
            self.state = SessionState::Released;
        }
    }
}
