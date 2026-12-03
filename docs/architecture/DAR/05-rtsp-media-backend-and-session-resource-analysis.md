# DAR-005: RTSP media backend and session resource strategy

**Status:** Initial review; backend decision deferred pending device evidence  
**Date:** 2026-12-03  
**Scope:** F-004 session admission and Jetson Nano media backend selection

## Decision statement

How should live RTSP sessions be managed on Jetson Nano 4GB while preserving JetPack 4.6.6 compatibility, credential safety and bounded decoder/memory use?

## Constraints and criteria

- Target is Jetson Nano 4GB with JetPack 4.6.6 / L4T 32.7.6 / Ubuntu 18.04.
- Preserve compatibility with the platform's installed GStreamer, NVIDIA plugins, FFmpeg and system libraries; do not assume newer JetPack APIs.
- Never expose credentials in RTSP user-info, command-line arguments, logs or tracked files.
- Default to one active stream until measured evidence supports a higher concurrency.
- Must support on-demand acquisition, cancellation, deadlines and bounded frame buffers.
- Do not claim decoder acceleration without measuring the selected pipeline on target hardware.

## Options

| Option | Potential benefits | Open risks / costs |
|---|---|---|
| GStreamer with the JetPack-provided plugins | Native pipeline model; potential integration with NVIDIA accelerated elements | Exact plugin availability and RTSP authentication behavior must be checked on the target rootfs; pipeline lifecycle and secret handling need design |
| FFmpeg libraries / command-line tools | Broad protocol/codec support and familiar diagnostics | Installed version/build options and hardware acceleration support may differ; spawning commands can expose secrets and complicate cancellation |
| Transport-neutral admission policy first | No external runtime dependency; deterministic concurrency control and unit testing | Does not receive or decode media; needs a concrete backend later |

## Evidence and assumptions

**Known from repository:** F-003 builds candidate Hikvision-style paths using the \`/Streaming/Channels/\` convention, explicitly unverified against the target device. Config defaults currently specify RTSP port 554 as an assumption. The project pins Rust 1.100.0 and targets an older Ubuntu/JetPack userspace.

**Not verified:** Actual target NVR URI paths, RTSP port, Digest authentication support, interleaved TCP behavior, codecs, profile availability, GStreamer plugins, FFmpeg build flags, GPU decoder availability and concurrent stream capacity.

No target-device measurements or vendor firmware evidence were available during this review. The references below are research entry points, not proof of compatibility with this specific Jetson/NVR combination.

## Comparative analysis

GStreamer is a strong candidate because JetPack commonly supplies platform-integrated multimedia components, but the specific JetPack 4.6.6/L4T 32.7.6 installation must be inspected before depending on any element or API. FFmpeg remains a viable alternative if the target build has the required RTSP/authentication and decode capabilities. A subprocess wrapper must keep secrets out of argv and must have an explicit cancellation and process-reaping strategy.

The initial implementation therefore isolates admission policy from I/O and defers backend selection. A single active session is the conservative default, not a measured hardware maximum.

## Recommendation

Accept a transport-neutral, bounded session coordinator as the first software slice. Before implementing a media adapter, capture on the device:

- \`gst-inspect-1.0\` output for relevant RTSP, depay, parser and NVIDIA decoder elements.
- \`ffmpeg -version\` and \`ffmpeg -protocols\` / \`ffmpeg -decoders\` output if FFmpeg is installed.
- Installed JetPack/L4T version and relevant package versions.
- NVR firmware, RTSP port/path, authentication and TCP transport test results.

Then compare one substream through the available backends and record RSS, CPU, decode load, frame latency and temperature under controlled conditions.

## Risks and mitigations

- **Unsupported runtime APIs:** inspect actual target packages and headers; avoid assuming modern platform APIs.
- **Credential disclosure:** do not pass secret material in URI or argv; choose a backend integration with protected secret handoff and redacted diagnostics.
- **Resource exhaustion:** retain the global hard limit, bound frame queues, and measure before increasing concurrency.
- **Stuck shutdown:** require cancellation propagation, bounded timeouts, child/pipeline teardown and deterministic resource release.
- **False performance claims:** attach target commands, configuration and raw measurements to the feature review.

## Review checklist

- [x] Define transport-neutral session admission policy.
- [ ] Verify JetPack 4.6.6 media component availability on target Nano.
- [ ] Verify NVR URI/authentication/TCP transport on target firmware.
- [ ] Select and document a concrete backend with compatibility evidence.
- [ ] Implement bounded I/O, decode, frame buffers and cancellation in adapter.
- [ ] Measure single-stream resource use and thermal behavior on target.

## Revisit triggers

Revisit after hardware discovery provides exact package inventory and the target NVR accepts a verified RTSP endpoint. Reconsider the default concurrency only after sustained target measurements demonstrate safe headroom.

## References

- NVIDIA Jetson Linux Developer Guide: https://docs.nvidia.com/jetson/archives/r32.7.6/DeveloperGuide/
- GStreamer documentation: https://gstreamer.freedesktop.org/documentation/
- FFmpeg documentation: https://ffmpeg.org/documentation.html
