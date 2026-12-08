# VidCutter development roadmap

## Non-negotiable behavior

- Ordinary cuts and joins use FFmpeg stream copy by default, retaining the original codec, container, quality, resolution, frame rate and compatible streams. Never silently re-encode or drop streams. Keyframe constraints must be communicated; frame-accurate SmartCut remains explicit opt-in.
- Never alter source media. Preserve the original interface and familiar editing/navigation workflows.
- Cropping is optional: distinguish compatible metadata-only crop from physical pixel crop, which requires explicit consent to video re-encoding.

## Milestone 1: Ubuntu 26.04 baseline

- Build and import the existing Qt5/Python/libmpv application with Ubuntu 26.04 native packages.
- Identify generated C/Cython and modern Python compatibility issues before changing behavior.
- Verify startup and OpenGL rendering under a virtual display; validate actual desktop playback on the user's Ubuntu machine.
- Package a test build only after successful validation (DEB preferred; evaluate AppImage).
- Keep upstream master unchanged; use reviewable pull requests.

## Milestone 2: Multi-clip exports

User reports exports fail when more than five clips are selected. Reproduce with SmartCut off/on and record source codecs, container, clip ranges and logs. No explicit cap is apparent in the export loop. Inspect join failure handling, stream mapping, SmartCut concurrency, and temporary-file collisions/cleanup. Check output validity before reporting success. Add fixtures for 5, 6, 10, 25, 50, 100 and 250 clips, including audio/video stream preservation, special characters, failure handling and source safety. Do not claim a root cause before reproducing.

## Milestone 3: Preview sizing

Use available editing-window space, including maximized windows; preserve source aspect ratio and keep editing controls accessible. Preview scaling must never affect export resolution. Verify smaller, larger, portrait and landscape video.

## Milestone 4: Keyboard controls

Inventory all existing bindings, including focus-dependent controls, before adding shortcuts. Preserve Space, arrows (frame steps and seeks), Shift+Up/Down, Home/End, Enter (mark in/out), F/Escape and Ctrl+Q/W. Add missing editing actions without conflicts; evaluate customization and an updated shortcut reference.

## Milestone 5: Crop

Visual adjustable crop rectangle, original/16:9/9:16/4:3/1:1/4:5/custom presets; optional explicit high-quality export when physical cropping is needed. Preserve audio via stream copy where possible. No effect on ordinary editing.

## Release gates

Automated tests, reproducible builds, actual desktop testing, stream and container checks, source integrity, clear export failures and user review. Keep GPL notices and attribution.

## Ubuntu device feedback: export responsiveness and navigation (December 8, 2026)

User reports baseline runs well, but Ubuntu repeatedly offers Force Quit or Wait during short and long exports; timeline progress can remain at 50% while FFmpeg is working. Source audit confirms VideoService.cmdExec uses QProcess.waitForFinished(-1) on the GUI thread, and VideoSlider increments progress only by stages rather than measured work.

### Priority: responsive export and meaningful progress (not implemented)
- Move export orchestration to a worker or asynchronous QProcess state machine; keep the main Qt event loop responsive. Snapshot clip selections and settings; pass progress/results through queued signals. Do not simply suppress OS warnings or introduce nested event-loop reentrancy.
- Keep conflicting editing controls disabled while exporting; show elapsed time, current operation/clip, FFmpeg machine-readable progress where the expected duration is known, and an indeterminate animated indicator when it is not. Do not fabricate an ETA or percentage.
- Provide safe cancellation, temporary cleanup, and accurate success/failure results. Preserve source media, selected streams, original container and stream-copy default. Audit existing fallback mappings and output overwrite hazards separately.
- Regression tests: short and long clips, 5/6/10/25/50/100/250 clips, long and multi-stage operations, failure/cancel, GUI heartbeat and progress signal ordering, source hashes and output stream validation. Test SmartCut independently. Avoid releasing export changes until tested.

### Keyboard update (implemented, awaiting CI and device tests)
- Existing Left/Right frame stepping, Up/Down configurable level 1 (default 2 seconds), Shift+Up/Down level 2 (default 5 seconds), Space, Home/End and Enter remain.
- Ctrl+Up/Down seek 30 seconds; Ctrl+Shift+Up/Down seek 60 seconds. Ctrl+1/2/3/4 sets playback speed to 1x/2x/3x/4x, including after fullscreen recreation; preview only.
- Keyboard shortcut button beside Settings/Menu and F1 show a text reference reflecting configured seek intervals.
- Verify navigation with focus on timeline, preview, clip list and counters, fullscreen recreation, shortcut conflict behavior, and default playback speed. Confirm speed does not alter export duration or codecs.

Repository issue tracking was disabled when attempting to file this feedback, so the export task is recorded here instead.
