# Baitermin ID6 · V2 and Phase 2 validation

**Draft for review.** [Ten host captures](docs/ember/host/README.md) · [Local build and rollback](BAITERMIN_LOCAL_BUILD.md) · [Artwork SHA-256 receipt](source/baitermin_artwork.json) · [Original versus V2](docs/v2/README.md)

The ten standalone apps keep their M names, M stripes and original list order. The official bronze BAITERMIN wordmark sits beside the title. Save Diagnostics keeps the internal key SaveDiag. MGFlasher keeps its compatibility credit and disclaimer. The title now uses the M mark with GFlasher in place of the generic Live Control caption. The 1280 × 480 host renders show the actual Linux builds of dash_screen.c and mshift_screen.c with Screen test doubles and simulated data. No target load, timing or physical controls are inferred from those images.

## What changed in each app

Every row has a static title, launch image and hover card. The last column describes existing selected-colour support. A bronze mark or outline in a screenshot may simply be static artwork.

| Individual app | Additional resource treatment | Current MTools selection |
|---|---|---|
| MTools | Darker neutral backgrounds on main tiles. Existing colour picker retained | Active frames and knob rings |
| MBoost | Dark panel, bronze hero detail and segment artwork. Original 16 steps, red ranges, multicolour meaning and alerts retained | No gauge mapping |
| MShift | Bronze centre trim 55918 and 55919. RPM colours, shift lamps and gear logic untouched | No |
| MTemps | Divider and three bronze ticks on 58150 and 58151. Original temperature arcs and targets | No |
| MLaunch | Neutral backgrounds on mode tiles. Timing and signal states unchanged | Eight selected mode frames and focus ring |
| MCodes | Darker menu tiles with the existing fault text and controls | Selected frames, rings and three ZIP controls |
| MService | Dark menu tiles and static focus outlines, including service status | No |
| Save Diagnostics | Static bronze focus outline on the save button | No |
| MGFlasher | Static focus outlines with the original confirmation choices | No |
| MStrobe | Standalone packs for M240i and seven other vehicle pictures. No lamp, pattern or STOP changes | Knob ring across the eight variants |

M Apps, MHDLive, MHybrid, BM3 and Airplay have no custom edits. A complete staging check still requires the upstream 15-entry catalogue. The optional M Apps bundle has separate packs and will show its original theme. Do not regenerate the bundle from these customised standalone screens.

## Resource evidence

- Baseline [CalgonDD v2.0.0](https://github.com/CalgonDD/Custom-ID6-Apps/releases/tag/v2.0.0) at Git object `f13636246799e43c9ec53953ffeb14e5504ccb13`. The loader checks the detached Ed25519 signature with the existing public key, pins the manifest SHA-256 to `3234894f34433e5a5b4ed87fe66305bec1824461aa5f726e735e33f45beaee2d`, checks catalogue identity, ZIP length, digest, member list and all 170 member hashes. A modified payload does not inherit that signature.
- Full-screen sources use the public Git packs. The release includes different MGFlasher and MHDLive artwork. No private logo input was extracted into the repository. The resource workflow uses original signed image archives in local scratch space, existing drawing, encoding and index helpers, and the checked-in header and hover rasters. It does not need to guess missing glyph metrics.
- 34 MSP1 packs checked. 17 customised, including the seven MStrobe variants. The other 17 match Git byte for byte. Index reconstruction covers stream offsets and lengths, footer, IDs and displayed defaults. Regression tests compare component/model words, unchanged pictures and trailing style tables against Git. Explicit exceptions are non-screen defaults such as MShift hover and MHD glyph metrics.
- 22 image ZIPs checked including variants. 17 themed archives preserve image numbers, modes and dimensions and stay within the 950 KiB generator limit. Untouched signed archives are checked against the upstream XML test's strict 1,000,000-byte limit. All 15 text archives match signed member contents. XML action/model references, connector IDs, manifests, list weights, required runtime pictures, CRCs and staged file equality were checked. No XML or text table change remains against main.
- The staging tool verified all 15 payloads and the ARM file helper with 35 distinct unmodified allowlisted release inputs in ignored output. ELF type and architecture checks and unchanged model bindings support resource reuse. They cannot establish firmware compatibility. No downloaded QNX executable was run. No executable, private framework, installer package or generated image ZIP is contributed.
- A clean rebuild uses the frozen inputs and compares the receipt before writing. A deliberate artwork refresh is separate. Unknown versions, missing inputs, unexpected packs, private staging overrides and differing existing native outputs stop the corresponding step.

## Shared colour investigation

The shipped map still has the same 53 picture definitions and 108,821 explicitly masked pixels, plus whole-ring rules. Its 14 file records cover the four named apps above and the pre-existing MHDLive entries. Twelve SHA-256 rows change. All picture and span rows are identical to the baseline. The production catalogue, colour algorithm, factory references, probation, rollback and reapplication code are unchanged.

The existing C engine moves orange-family pixels inside explicit spans (g) and blue-family pixels in designated ring pictures (r). The temporary host-only experiment uses just the decorative bronze line and the supplied wordmark in picture 55997 of each of the ten packs. It excludes the M stripes. The C engine checks the original hash, changes bytes in memory, recognises the result as its own and rejects a deliberately altered unrelated word. All ten files passed in each of nine RAM-only runs using E5A365, FF525C, 48ADFF, AE89FF, 43D397, EDF5FF, FFBE3F, FF5500 and 27C8BB. The orange exercise is a colour sample. It cannot verify the separate native factory restoration procedure. No experimental map or recoloured file is installed. Relative colour mapping does not guarantee a literal target RGB for every shade.

**Next steps by implementation layer**

1. Resource-only candidates include masked title details, isolated decorative gauge trim, selected button twins, dedicated ring pictures and accessible RGBA icons. Use per-picture spans and explicit allowed colours. Keep the red M stripe, warning levels, RPM and temperature bands, STOP and enabled-state information outside every mask. RGB hover/launch cards require a compatible encoding or separate art and ZIP budget review. Rings already painted bronze cannot use the existing blue rule as-is.
2. A verified expansion also needs catalogue and installer integration. Only entries flagged accent in apps.json participate in install.go reapplyAccent and stale-original cleanup. Updating a map alone leaves six of these apps out of that path. Test each variant, mixed version, downgrade, missing original, failed copy and restore with authorised fixtures before changing the flags. Never edit signed catalogue data in place.
3. New colour rules, unsupported image encodings in the recolourer, a new preset or persisted state, live theme updates without the existing restart, dynamic text colours drawn in code, controller behaviour, new model bindings, additional gauges or moving readings with new semantics require the corresponding native tool, plugin or renderer change and QNX validation. Existing image placement and pack styles can be redesigned offline within the existing component contract. The proposed round Boost layout and expanded Studio navigation remain concepts.
4. The added public C budget check reports an upstream issue outside the ten apps. The unchanged signed MHDLive image ZIP starts at 991,646 bytes. In-memory recolour produced 1,124,825, 1,124,852 and 1,124,774 bytes respectively for bronze, blue and green. Ownership and integrity checks succeeded, but each exceeds both archive budgets. The test deliberately returns failure. Leave this unmodified app out of any proposed validation install. Resolve upstream compression and rerun recovery checks before considering release.

## Installer provenance and future updates

The built-in WebView distinguishes a matched Baitermin set, the matched stock v2 artwork, unknown/mixed artwork, a signed CalgonDD download and no package. It hashes 35 scoped files once (17 screens, 17 image ZIPs and the map). Only a matched custom set receives V2 marks beside the ten install choices. Original translated labels, compatibility notes and identifiers remain intact. The status identifies the selected source, not what is already installed. No claim is made about signatures on locally assembled executables.

An explicit confirmation before switching from the custom set, version choices and the download banner warn that selecting upstream artwork changes future installs. The display refreshes on startup, package selection and the existing failed-download fallback. Existing pinned/newer cache precedence is unchanged. No download is automatically rebranded. An unstamped desktop test binary keeps upstream downloads disabled. The fork should keep a separate review build and clean profile for each version.

For an upstream update, fetch the exact tag in a clean review branch, inspect commits, notices, public keys, firmware gates, ABI, XML, catalogues, image IDs, native constants, masks and signed release contents. Review any key rotation independently. Update the baseline and manifest pin only after review. Reapply just the ten design sources, rebuild and compare changed layers, receipt, captures, indexes and budgets. Repeat staging, host, emulator and recovery checks. Preserve the upstream original and the prior reviewed build independently. Never auto-merge generated packs, overwrite a signed download, repoint trust roots or distribute upstream signatures with modified files.

## Three baseline failures

Reproduced separately against the unmodified baseline on Linux with syscall tracing.

| Test | Evidence and disposition |
|---|---|
| MService CBS test_no_car_still_ends | A simulator thread already blocked in accept could answer after the test closed its listener. Valid service rows arrived where the test expected an error and DONE. The separate host-fixture commit reserves a bound loopback socket that never listens. The original assertions and timeout remain. |
| Transport test_timeout_is_bounded | 2.619 s on baseline against a strict limit below 2 s. The collector spends up to 1,800 ms polling during gateway discovery before the explicit host fallback. The mock timeout path sleeps 0.8 s and the test joins it. The measured wall time includes both. No transport change or threshold relaxation. |
| Trace sink test_unwritable_output_does_not_stop_receiver | The test creates a directory at the log path. Its 4,096-byte stat size exceeds the 1,024-byte test cap. The size check in hmi_trace_sink.h rotates it without first checking for a regular file. A file replaces it and rmdir returns ENOTDIR. A production file-type guard requires separate upstream review. |

The same isolated fixture commit fixes a Linux C++ build issue by including the signal declarations before the mock kill macro. No changes were made to vehicle communication, tuning, diagnostics, actuation or native runtime sources.

## Cloud test ledger

**Final V2 checks**

- Owner ZIP member preserved. Pixel comparison of the alpha-composited master at 108 × 36 passed on each of ten generated headers. All 18 Python tool tests passed, including index tamper rejection and comparison of unchanged layers. A separate negative check rejected modified copies of the manifest, signature and release ZIP.
- Resource rebuild, XML, public accent-map check, staging and staging recheck passed. All ten current host screenshots and paired baseline screenshots were rendered. The C header experiment passed 90 combinations. The separate shared-map size test remains red for untouched MHDLive as detailed above.
- Go race tests with the embedded receipt enabled, go vet and vendored Windows amd64 cross-link passed. The Windows icon resource was rebuilt with go-winres v0.3.3. The extracted Windows assembly manifest matched the old one byte for byte. No installer was published or run on Windows.
- JavaScript syntax, installer source selection, preserved catalogue labels, confirmation gating, Android shim and Trust retry tests passed. Chromium ran both the single-file simulator and source version. Eleven screens fit 1280 × 480, with eight swatches, custom colour, reload persistence, Boost reassignment, rolling readings, Grip movement and reset. The installer used simulated bootstrap data. Its CSS mask, three accent inputs, persistence, switch cancellation, stock origin and ten custom markers passed.
- Final native host rerun passed make test-hmi, four dash fit, smoothness and lifecycle tests, MShift teardown and the absent-server CBS regression. The earlier full pass used the same native runtime code. Those results are separate from final asset verification.

**Broader Phase 2 Linux suite**

- Executed the native test recipe with failures collected, running the lengthy lighting suite separately. Two suites initially competed for the diagnostics lease. All 18 BM3 cases passed on serial rerun. MStrobe passed 91 of 92 on the first pass and the affected LED case passed separately. No assertions, timing limits or production lease rules were altered.
- Other completed groups included MGFlasher, MHybrid, service worker, all 22 CBS cases, service MOST, M Apps and options, MHD transport, drive apps, MCodes and MOST, Boost MOST and warm worker. Transport still failed one of 16 at 2.605 s. Trace still errored on one of two. Both match the baseline analysis.
- MTools host checks passed for hero path, picture guard, PNG handling, effects, child reaping with a Linux subreaper and the accent plugin. Android's nine isolated JVM tests passed with Kotlin and JUnit. The full Gradle/Android build was blocked by the wrapper download and missing Android SDK.

**Blocked or pending**

- Two MShift picture comparisons need Arial Narrow Bold. Three dash comparisons and the MHD classic, MHD V2 and MTools colour-page references need licensed Arial faces. The real host render captures are independent of these reference comparisons. No substitute fonts were presented as passing those tests.
- Full MTools factory, Test G and rollback suites require the authorised widgetasset files, blue emulator results and optional stock tree listed in the [local guide](BAITERMIN_LOCAL_BUILD.md). The public app tests cannot validate factory recovery.
- QNX SDK, licence, private framework/runtime inputs, authorised IDEmu image and Windows WebView2 runtime testing were unavailable. Real firmware, native colour persistence, Agent and Android Auto coexistence, target memory, vehicle inputs and hardware remain unverified. No connection to a vehicle or personal computer, release, merge or firmware gate change occurred.
