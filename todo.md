# Project execution tracker

**Project:** DAG Nano 4GB NVR AI  
**Working branch:** DAG-Nano-4gb-NVR-AI (only permitted development branch)  
**Current baseline:** 0.4.3 (F-003 software implementation and CI verified; hardware validation pending)  
**Active iteration:** F-004 discovery and transport-neutral session-policy foundation  
**Status legend:** [ ] pending · [~] in progress · [x] verified complete · [!] blocked  
**Rule:** A checkbox becomes [x] only after the stated evidence exists. Hardware-only checks remain pending until run on the Nano/NVR.

## Global completion criteria

- [ ] All application modules run as one configurable Rust modular monolith.
- [ ] All required features have tests mirroring the source tree.
- [ ] CI, release automation, security controls, operations and documentation meet AGENTS.md.
- [ ] Quick Start works from a clean JetPack 4.6.6 installation.
- [ ] Sustained operation and resource use are measured on the actual Jetson Nano 4GB.
- [ ] All feature TODOs and release blockers are closed.

## F-001 — Rust workspace and engineering foundation

**Status:** [~] CI quality suite and ARM64 cross-build passed; native Jetson validation pending.

- [x] Rust package, CLI, typed configuration and JSON-lines logging.
- [x] Health/version/config-validation commands.
- [x] Strict configuration validation and environment overrides.
- [x] CI formatting, Clippy, tests, optimized build and ARM64 cross-build.
- [ ] Native build and startup on Jetson Nano.

## F-002 — Hikvision ISAPI device discovery and event ingestion

**Status:** [~] CI quality suite and ARM64 cross-build passed; NVR hardware validation pending.

- [x] Digest-authenticated device-info probe using system curl.
- [x] Persistent alertStream reader and bounded XML framing/parsing.
- [x] Active motion-event normalization and reconnect backoff.
- [x] Credentials passed through stdin configuration, not process arguments.
- [x] DAR-003 and ADR-0002 document transport alternatives and security.
- [ ] Verify Digest compatibility and event delivery on the exact NVR firmware.
- [ ] Confirm actual channel IDs and event payload semantics.
- [ ] Add explicit signal-aware graceful shutdown and mock-server reconnect tests.

## F-003 — Camera channel inventory and candidate RTSP URI planning

**Type:** Atomic feature  
**Version:** 0.4.0  
**Status:** [x] Software implementation, CI quality suite and ARM64 cross-build verified; hardware validation pending.  
**Dependency:** F-002

- [x] Add strict optional CHANNEL_ID=LABEL mapping with generic fallback labels.
- [x] Validate channel bounds, duplicate mappings and safe labels.
- [x] Generate candidate main/substream paths for up to 16 channels.
- [x] Add list-streams CLI with configurable application and camera-map paths.
- [x] Ensure URI generation never accepts or prints credentials.
- [x] Add unit/integration tests for URI paths, profiles, labels, invalid input and CLI output.
- [x] Add Quick Start, configuration docs, ADR-0003 and DAR-004.
- [x] Pass CI formatting, Clippy, tests, optimized build and ARM64 cross-build (run 43603889113).
- [ ] Verify RTSP port, URI convention, channel numbering and stream suffixes on hardware.
- [ ] Verify authentication and transport behavior on the target NVR.
- [ ] Benchmark a single substream on Jetson before adding live session management.

## F-004 — Credential-safe RTSP session and bounded substream access

**Status:** [~] Session policy/lifecycle foundation being implemented; media backend selection and NVR compatibility remain open.  
**Dependency:** F-003 hardware URI validation before enabling any live NVR session.

- [ ] Evaluate JetPack 4.6.6-compatible GStreamer and FFmpeg integration; record versions, licensing and compatibility evidence in DAR-005.
- [ ] Confirm target RTSP URI convention, port, channel numbering and profile suffixes on the exact NVR firmware.
- [ ] Verify RTSP Digest authentication and TCP interleaved transport on the target NVR.
- [ ] Select a credential-safe authentication mechanism; never put secrets in URI or process arguments.
- [x] Define a transport-neutral bounded session policy (default maximum 1 active stream) and reject excess session requests (ADR-0004; CI execution pending).
- [x] Implement transport-neutral lease states, cancellation/release and deterministic slot cleanup; live backend cancellation remains pending (ADR-0004; CI execution pending).
- [ ] Enforce bounded frame buffers and read/decode deadlines in the selected backend.
- [x] Add mirrored unit tests for session admission, duplicate lease, cancellation, release, limits and failure paths (tests/nvr/rtsp_session.rs; CI execution pending).
- [ ] Add mock/failure tests for the selected media adapter.
- [ ] Add hardware-in-the-loop stream tests after URI/authentication validation.
- [ ] Measure RSS, CPU, GPU/decoder load, latency and thermal behavior on Jetson.
- [ ] Run fmt, Clippy, unit/integration tests, release build, dependency audit and ARM64 cross-build; record run evidence.

### F-004 iteration 1 — implementation plan

- [x] Record GStreamer/FFmpeg alternatives and evidence gaps; concrete backend selection deferred pending device evidence (DAR-005).
- [x] Add transport-neutral session policy without opening a network connection (src/nvr/rtsp_session.rs; ADR-0004).
- [x] Add focused tests for hard session limits, lease lifecycle, cancellation and safe error behavior (execution pending).
- [ ] Update configuration reference and Quick Start only for behavior actually shipped.
- [ ] Increment the patch version for this incomplete-feature foundation; increment the minor version only when F-004 is accepted as a complete atomic feature.
- [ ] Commit and push on this branch only after all locally executable checks pass.

## Subsequent feature roadmap

- [ ] F-005 — Event routing, deduplication, bounded priority queue and SQLite persistence.
- [ ] F-006 — Video frame acquisition and bounded pre/post-event evidence buffer.
- [ ] F-007 — TensorRT human/vehicle detection integration.
- [ ] F-008 — Object tracking and track lifecycle.
- [ ] F-009 — Configurable polygon intrusion and virtual-fence rules.
- [ ] F-010 — Telegram notifications and rate limiting.
- [ ] F-011 — Face-presence detection with privacy controls (not identity recognition by default).
- [ ] F-012 — Temporal event analysis for suspected accidents and object throwing; human review and measured confidence required.
- [ ] F-013 — Optional Mirage evaluation behind a replaceable inference interface.
- [ ] F-014 — systemd deployment, health monitoring, log rotation, backup/retention and recovery.
- [ ] F-015 — End-to-end, soak, performance, security and release qualification.

## NFR verification ledger

- [ ] Performance: measure event-to-processing latency, frame rate, decode load and inference latency on device.
- [ ] Memory: measure steady-state and peak RSS; enforce configured memory/queue limits.
- [ ] Reliability: run reconnect and soak tests; verify no unbounded growth.
- [ ] Security: secret redaction, least privilege, LAN-only access, dependency audit and secure defaults.
- [ ] Maintainability: module boundaries, docs, ADR/DAR traceability and mirrored tests.
- [ ] Operability: health status, structured logs, clear diagnostics and automated restart.
- [ ] Privacy: retention policy, access controls, configurable face-presence processing and notification redaction.
