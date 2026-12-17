# Baitermin native V2 — implementation requirements

17 December 2026. This is the plan following actual local tests, not a claim that the HTML has been ported. [Current results](BAITERMIN_IDEMU_TEST_RESULTS.md) show native MTools registration works but full-screen presentation fails. No production C/C++, ECU polling, protocol, tuning, transmission or actuator behavior was changed.

## First prerequisite: a functioning native graphics path

The first-app gate prevents proceeding directly to MBoost V2. Resolve and independently test:

1. Genuine Screen window creation, buffer allocation, mapped writable pointers, presentation and destruction in IDEmu. Required entry points include screen_create_window_type and screen_post_window.
2. Meaningful LayerManager layer/surface properties, render order, visibility, region and restoration. Preserve all existing surfaces when inserting/removing a custom window.
3. Process/context ownership and synchronization in the graphics bridge. The current primary-HMI shim/global object handling is not a general multiprocess compositor.
4. Transparent hide/restore before reverse/PDC/other HMI priority, worker crash/restart and rapid repeated open/close tests. A function returning success without its required effect is not an implementation.
5. Native MTools pack output, hover/loading art, header and controller focus verified against the host surface at 1280 × 480 before admitting another app.

Relevant sources: IDEmu src/shim/egl.c, ilm.c, bridge.c, host renderer; application source/native/src/screen_layer.h, dash_screen.c, dash_ctl.h, screen_control.h and mtools/src/mtools_plugin.cpp. The current worker's libscreen failure occurs before successful window rendering. LayerManager behavior remains a subsequent prerequisite, not a proven second runtime failure in this run.

If a complete Screen path is impractical, investigate a properly licensed compatible emulator/runtime with demonstrated independent Screen windows. Bimmulator is a research alternative, not a verified drop-in replacement for this firmware. Do not replace native output with browser simulation or dummy services.

## Second prerequisite: safe writable state and resources

The earlier QNX4 accent experiment has a concrete 48-byte filename limit incompatible with some unchanged upstream backup/temp names. Images are RAM-loaded, so guest writes disappear at cold boot. Raw console cat is not binary-safe.

Use a separate development filesystem with genuine long filenames, atomic rename, fsync and verified free-space behavior, such as a correctly integrated QNX6 image. Design persistent storage/checkpointing around read-consistent snapshots and byte verification. Do not overlap QEMU's MMIO/graphics address regions or allocate a disk on memory still owned by the guest allocator.

Keep factory bytes, per-version originals, probation markers and recovery generations together. Test interrupted apply, full storage, mismatched originals, unknown versions, downgrade, reinstall, cold restart and restoration. The existing 44 host tests are useful but cannot certify QNX persistence. Do not rename backup files or relax hashes to accommodate QNX4.

## Reuse versus native engineering

| Desired improvement | Resource-only scope | Native requirement |
|---|---|---|
| Official wordmark / M styling | Current rasters and IDs already validated | Cross-app runtime theme propagation remains unverified |
| Black/charcoal/bronze presentation | Static panel art within existing geometry/models | Live text/graph colours need reviewed renderer/model changes |
| Left navigation | Static rail illustration possible | Real focus, actions, page state and BACK/OPTION mapping need native implementation |
| Large numerical readings | Static labels/glyph assets within existing boxes | New dynamic positions/layout bindings require updated models/pack contracts |
| Rolling Boost history | None beyond background/grid artwork | Bounded timestamped sample buffers and draw logic using existing received signals |
| Configurable gauges | Preserve current assignments/settings | New layout choices and persistence must be versioned and tested |
| RPM/shift progression | Preserve current semantic colour bands | New layout must retain original thresholds, warnings and priority behavior |
| Smooth transitions | Static states can be supplied | Measured draw scheduling, hidden-state suspension and bounded allocations |
| Grip | Simulation remains unchanged | Separate verified signal/axis/time/dropout research; no plugin registration now |

Start native V2 work with MBoost only after MTools satisfies its complete acceptance gate. The source branch's current native layout differs materially from the six-card V2 HTML concept; resource generation alone cannot implement graphs or controller page logic.

Use the existing plugin/worker lifecycle and signals. A six-graph buffer of 61 samples, each float plus 32-bit timestamp, is 2,928 bytes. One 1280 × 480 RGBA buffer is 2,457,600 bytes; double buffering is approximately 4.69 MiB. These are design budgets, not measured target performance. Allocate once, bound sample counts, mark missing/stale readings, coalesce updates and stop drawing when hidden. Add no ECU polling.

## Dynamic colour expansion

The reviewed production map covers selected existing controls, not every BAITERMIN header, icon or gauge. The 90 temporary header experiments demonstrate a host recolouring possibility; no experimental map was installed.

Before expanding it, define per-picture masks with exact accepted hashes; exclude M stripes, third-party marks, warnings, red temperature/shift states and STOP. Include archive budgets after recolour, runtime-selected images, supported encodings, installer accent flags and reapplication/version behavior. Test each MStrobe variant and use the F20/M140i artwork for the target profile.

Existing byte provenance, factory restoration, original-file backup, ownership recognition, probation and rollback must remain. Native logo synchronization needs real apply/restart/restore and cold-boot tests. Never treat a selected swatch or a static bronze logo as that evidence.

## Compatibility and coexistence

Local Y24073J AppFramework/CoreFramework hashes match the approved profile exactly; MTools successfully loaded against them. Physical Y21432J is listed but its actual libraries/resources were not read or tested. The firmware label and Stage 2/xHP labels cannot establish ABI or MG Flasher Custom Code compatibility.

The passing Go coexistence tests check the declared iDriveDeck connector set and other known IDs. The earlier EMBER Test uses 247, the same as MTools; it remains in a separate environment and was not co-installed. MApps must remain separate from its standalone replacements.

NBT-AAD/Native Android Auto and NBTApps Agent were not present in this isolated test, so runtime coexistence is unverified. Future local tests need actual authorised versions and checks for surface/port/IPC ownership, controller focus, audio continuity, startup/shutdown, reverse/PDC priority and restore after a failed worker. Existing protocols and IDs remain unchanged.

Native rebuilding requires an established licensed SDP 6.5/GCC 4.4.2 ARMv7 environment and matching private frameworks/runtime libraries. No such complete toolchain was found. Reuse verified release binaries for unchanged native behavior; never mix a changed ABI/model header with an old binary merely to avoid compilation.

## Ordered acceptance roadmap

1. Preserve the current source/resource baseline and resolve the native Screen/LayerManager integration in a separate IDEmu development change.
2. Retest MTools header, hover, loading, complete pages, controller rotation/press/BACK/OPTION, visibility and crash recovery.
3. Establish QNX storage and genuine accent apply/restore/persistence, without bypassing upstream safeguards.
4. Admit MBoost alone, then the remaining eight selected apps individually. Use simulated data and no vehicle commands.
5. Implement MBoost V2 with the licensed toolchain: first static layout/focus, then bounded history from existing signals, then measured transitions.
6. Verify all app variants, colours, restoration, memory budgets and coexistence before considering any physical evaluation.

Known transport/trace baseline failures, image-reference mismatches and the excluded MHDLive archive-budget issue remain visible. Fixing those separately must not weaken assertions. No release, merge, physical deployment or claim of production readiness follows from this work.
