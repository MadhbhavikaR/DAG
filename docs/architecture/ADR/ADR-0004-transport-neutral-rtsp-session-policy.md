# ADR-0004: Transport-neutral RTSP session admission policy

**Status:** Accepted for the policy layer; live media transport remains deferred  
**Date:** 2026-12-03  
**Decision owners:** Project maintainers

## Context

F-004 requires on-demand RTSP access without exhausting the Jetson Nano 4GB. F-003 currently generates candidate URIs only; the target NVR URI convention, RTSP authentication behavior, TCP transport behavior and media backend compatibility have not been verified on the actual device. Therefore, a media client or decoder must not be started as part of this iteration.

## Decision drivers

- Keep resource admission independent from media transport and decoder implementations.
- Enforce a hard global session limit and prevent duplicate active sessions for a stream.
- Release capacity deterministically on completion, explicit cancellation or lease drop.
- Add no network activity, external process, credentials or frame buffers to the policy layer.
- Keep the default concurrency conservative for the 4GB target.

## Options considered

1. Integrate GStreamer or FFmpeg immediately — deferred because the exact JetPack 4.6.6 libraries, ABI/runtime compatibility, authentication path and URI semantics have not been checked on the target device.
2. Add a transport-neutral session admission controller first — accepted; it can be unit-tested independently and establishes a strict resource boundary without asserting that a stream is usable.
3. Continue without a session policy — rejected because later callers could open unbounded streams or duplicate decoder sessions.

## Decision

Add a thread-safe session coordinator with a validated limit of 1–16 sessions (default one), unique active stream keys, explicit cancel/release operations, and an RAII lease that returns capacity when dropped. This module is an admission policy only: it does not create sockets, run GStreamer/FFmpeg, carry credentials, decode frames or implement media cancellation tokens. A future media adapter must bind its own I/O/decode shutdown to the cancellation lifecycle before claiming end-to-end cancellation.

## Consequences

### Positive
- A global hard concurrency limit is enforced centrally.
- Duplicate main/substream requests for the same channel/profile are rejected.
- Admission is deterministic and independent of the selected media backend.
- The layer introduces no third-party dependencies or persistent background work.

### Negative and neutral
- The session coordinator does not prove that RTSP endpoints work.
- It does not yet provide a decoder, frame queue, network deadline or backend-specific cancellation.
- Poisoned mutex state fails closed with an explicit error.

## Security and NFR implications

- No secrets or URLs are handled by this module.
- No network connection or subprocess is started.
- The active set is bounded by a maximum of 16 entries.
- The default policy admits one session to reduce pressure on the Jetson Nano.
- Backend buffers, socket deadlines, transport security and credential delivery remain acceptance requirements for the media adapter.

## Validation and revisit triggers

- Mirrored unit tests cover strict limits, duplicate stream rejection, admission capacity, explicit release, cancellation and drop cleanup.
- Run formatting, Clippy, tests, release build, dependency audit and ARM64 cross-build before merge.
- Revisit when target NVR URI/authentication behavior is verified and GStreamer/FFmpeg compatibility is measured on JetPack 4.6.6.

## References

- Jetson Linux Developer Guide: https://docs.nvidia.com/jetson/archives/r32.7.6/DeveloperGuide/
- GStreamer documentation: https://gstreamer.freedesktop.org/documentation/
- FFmpeg documentation: https://ffmpeg.org/documentation.html
- Project hardware and runtime constraints: \`AGENTS.md\` and DAR-004.
