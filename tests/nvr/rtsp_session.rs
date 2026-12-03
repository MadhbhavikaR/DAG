use dag_nvr_ai::nvr::rtsp_session::{
    SessionCoordinator, SessionError, SessionPolicy, SessionState, StreamKey, StreamProfile,
};

fn stream(channel_id: u8, profile: StreamProfile) -> StreamKey {
    StreamKey { channel_id, profile }
}

#[test]
fn default_policy_allows_only_one_active_session() {
    let coordinator = SessionCoordinator::new(SessionPolicy::default());
    let lease = coordinator.acquire(stream(1, StreamProfile::Sub)).unwrap();

    assert_eq!(coordinator.active_sessions().unwrap(), 1);
    assert_eq!(
        coordinator.acquire(stream(2, StreamProfile::Sub)).unwrap_err(),
        SessionError::CapacityReached
    );
    drop(lease);
    assert_eq!(coordinator.active_sessions().unwrap(), 0);
    assert!(coordinator.acquire(stream(2, StreamProfile::Sub)).is_ok());
}

#[test]
fn duplicate_stream_is_rejected_even_when_capacity_remains() {
    let coordinator = SessionCoordinator::new(SessionPolicy::new(2).unwrap());
    let _first = coordinator.acquire(stream(1, StreamProfile::Sub)).unwrap();

    assert_eq!(
        coordinator.acquire(stream(1, StreamProfile::Sub)).unwrap_err(),
        SessionError::AlreadyActive
    );
    assert!(coordinator.acquire(stream(1, StreamProfile::Main)).is_ok());
}

#[test]
fn explicit_release_and_cancel_return_capacity() {
    let coordinator = SessionCoordinator::new(SessionPolicy::default());
    let mut lease = coordinator.acquire(stream(1, StreamProfile::Sub)).unwrap();

    lease.cancel().unwrap();
    assert_eq!(lease.state(), SessionState::Cancelled);
    assert_eq!(coordinator.active_sessions().unwrap(), 0);
    lease.release().unwrap();
    assert_eq!(lease.state(), SessionState::Cancelled);

    let mut next = coordinator.acquire(stream(1, StreamProfile::Sub)).unwrap();
    next.release().unwrap();
    assert_eq!(next.state(), SessionState::Released);
    assert_eq!(coordinator.active_sessions().unwrap(), 0);
}

#[test]
fn policy_and_channel_bounds_are_strict() {
    assert!(SessionPolicy::new(0).is_err());
    assert!(SessionPolicy::new(17).is_err());
    assert_eq!(
        SessionCoordinator::new(SessionPolicy::default())
            .acquire(stream(0, StreamProfile::Sub))
            .unwrap_err(),
        SessionError::InvalidChannel
    );
    assert_eq!(
        SessionCoordinator::new(SessionPolicy::new(16).unwrap())
            .policy()
            .max_sessions(),
        16
    );
}

#[test]
fn lease_drop_releases_slot_without_explicit_cleanup() {
    let coordinator = SessionCoordinator::new(SessionPolicy::default());
    {
        let _lease = coordinator.acquire(stream(13, StreamProfile::Sub)).unwrap();
        assert_eq!(coordinator.active_sessions().unwrap(), 1);
    }
    assert_eq!(coordinator.active_sessions().unwrap(), 0);
}
