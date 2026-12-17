# Baitermin ID6 — verified local test results

17 December 2026. Source tested: ember/design-system, 9251628556499be96023480e22b33f0cd6495a36, plus the local workflow added here. This report separates host tests from actual QNX results. See [setup](BAITERMIN_IDEMU_SETUP.md).

## Decision

**Native MTools discovery, loading and removal work. Its full-screen interface does not work in the current IDEmu.** The first-app acceptance gate therefore failed. The remaining nine applications were not installed, and native V2 implementation was not started. The lab was stopped and restored at the end. The user asked to wait before opening an unfinished emulator demonstration.

## Actual guest evidence

~~~text
QNX hu-omap 6.5.0 ... TI-OMAP5432-uEVM armle
ManagedPluginApp::init(): mDynamicLibrary.load(.../MTools/libMTools.so)
OK: MTools (247)
CHmiIntegrator::integratePluginApplication(... 'MTools' ...) ... bSuccessful: true
MTools screen fail step=libscreen rc=-2
DASH_RC=5
~~~

The original My Vehicle menu contains MTools with its unchanged name. Press enters a mostly empty original HMI page with a focus rectangle. Hover preview is blank. The BAITERMIN header, M stripes and screen-pack body cannot be verified in the target output. This is recorded as failure, not a loading-screen success.

The worker needs screen_create_window_type, window buffers with writable pointers and screen_post_window. The inspected IDEmu egl.c omits required APIs and does not allocate/post independent windows. /dev/screen is absent. Source screen_layer.h also requires meaningful LayerManager read/order/visibility/restore behavior. No success-returning substitutes were added.

OPTION opens the original HMI Options menu. BACK returns to My Vehicle. Three repeated open/close cycles completed; HMI and SSH remained responsive. These do not prove navigation between invisible MTools pages. Internal colour controls were not pressed blindly.

Removal followed by a cold boot left an empty custom plugin directory, no libMTools load record and no MTools menu entry. Reinstallation generated another successful native-load record. All four test images were subsequently restored to baseline. These are installation lifecycle tests, not settings-persistence tests.

The installed image's libMTools.so matches the verified input exactly: a6e711da3f357c613a0076069512b81aa26566f990af6e0eb0e9167189fe0005. An SSH cat read returned 171,165 bytes instead of 171,166 because the real CRLF at byte 128,136 was normalized. A successful SSH exit code is not binary transfer integrity.

## App matrix

“Host exact” means the locally rendered 1280 × 480 surface matched the committed Baitermin host preview pixel for pixel; the caption outside the surface is excluded. It uses real host C rendering with simulated models and Screen test doubles.

| Original app | Host result | QNX result |
|---|---|---|
| MTools / Baitermin Studio | Host exact | Native menu/load PASS; full screen FAIL; removal/reinstall PASS |
| MBoost / Baitermin Boost | Host exact; host controller lifecycle test PASS | Not installed: first-app gate failed |
| MShift / Baitermin Shift | Host exact | Not installed |
| MTemps / Baitermin Thermal | Host exact | Not installed |
| MLaunch / Baitermin Performance | Host exact | Not installed |
| MCodes / Baitermin Diagnostics | Host exact | Not installed |
| MService / Baitermin Service | Host exact | Not installed |
| SaveDiag / Baitermin Recorder | Host exact; native title remains Save Diagnostics | Not installed |
| MGFlasher / Baitermin Tuning | Host exact | Not installed; no tuning request sent |
| MStrobe / Baitermin Lights | Host exact for committed default preview; separate F20/M140i C host capture also rendered | Not installed; no lighting command sent |

BM3, MHDLive, MHybrid, Airplay and MApps were not installed or customised. They remain part of complete catalogue validation where required. Grip remains a simulation with no plugin registration.

## Build and regression ledger

| Check | Result |
|---|---|
| Ed25519, provenance, SHA-256, 170 release members | PASS |
| Reused unmodified ARM inputs | 35 verified |
| Resource regeneration and independent recheck | PASS, no unexpected tracked artwork changes |
| XML/models, runtime images, manifest/connector integrity, 34 MSP1 indexes, archives and accent-map hashes | Existing verification workflow PASS |
| Full staging/recheck | All 15 app payloads and ARM helper PASS |
| Python tools | 18 tests PASS |
| Go race suite with ID6_VERIFY_BAITERMIN=1 | PASS |
| Go vet | PASS |
| Windows amd64 cross-build | PASS; unstamped executable kept privately, not run or released |
| Windows Node syntax / three existing JS suites | PASS |
| Native host dash and shift builds | PASS |
| Native make test-hmi | PASS; private BMW fault-title page check explicitly skipped |
| Native dash fit and MBoost full-screen controller host test | PASS |
| Ten host captures versus committed previews | All ten exact |
| Header-mask RAM-only C experiment | 10 apps × 9 colours PASS; no experimental map deployed |
| Original factory accent assets | All 14 required files SHA-256 match local firmware |
| Host accent app backup/reapply/restore/probation/version tests | 44 PASS, 0 FAIL, private disposable filesystem |
| New lab safety tests | 7 PASS |
| PowerShell syntax | Six files PASS |
| PowerShell execution | BLOCKED: unsigned UNC scripts under RemoteSigned; policy preserved |
| Original/Phase 2A preservation | 11 + 16 checksums PASS |
| Target native Screen | FAIL: worker exit 5, libscreen rc=-2 |
| General target persistence / factory restoration | NOT VERIFIED |
| Physical firmware / Agent / Android Auto coexistence | NOT TESTED |

The complete native make test suite was not claimed as passing. Selected tests and all failures below are retained independently.

### Failures retained

- Transport: 15/16 passed; test_timeout_is_bounded measured 2.60166 seconds against less than 2 seconds. This matches the documented cloud baseline behavior. No timeout or production communication change.
- Trace sink: one pass, one error. The directory at the log path was replaced with a file; rmdir raised ENOTDIR. Same documented baseline issue. No file-handling suppression.
- Public accent-art budget: unchanged MHDLive ZIP expands from 991,646 bytes to 1,124,825 / 1,124,852 / 1,124,774 for the three checked colours. This app is outside the ten-app scope and remains excluded from deployment.
- Accent-page pixel references: 6/8 passed. MLaunch mean difference 1.64087 exceeded 1.0; MTools main page mean 3.51030 exceeded 3.0. Licensed Windows Arial was supplied; the exact cause of the residual reference differences is not established. No thresholds, reference images or fonts were substituted to pass.
- Initial host capture caption failed without the font override. Repeating with existing authorised Windows Arial produced all ten captures; their actual 1280 × 480 surfaces matched committed previews exactly.
- The diagnostic script intentionally reports missing Screen support as failure. Zero FPS on a static screen was observed and is not an error.

Reviewed installed/reinstalled renderer logs did not show a new shader compile/link failure or HmiMain crash/exit marker. The pre-existing Phonenumber.call linking-processor warning remains; it is not a GLSL link error. This limited review is not exhaustive memory/leak/performance certification.

## Screenshots and comparison

All actual emulator screenshots and raw logs stay in the external LAB/results directory. They contain locally rendered BMW material and are not uploaded. The report's image references below are filenames in that private directory.

| Evidence | Meaning |
|---|---|
| baseline-home.png | Actual HMI before plugin installation |
| my-vehicle.png | Native My Vehicle entry with MTools present |
| mtools-hover.png | Selected entry; blank preview, recorded failure |
| mtools-open.png | Native opened page; missing full-screen content |
| mtools-option.png | Original Options menu responds |
| mtools-back.png / repeated-return.png | Return after lifecycle checks |
| removed-menu.png | Actual menu after removal, no MTools |
| host/APP.png | Ten local C host-rendered previews, labelled simulated data |
| host-M140i/MStrobe.png | Target F20/M140i variant, real C host renderer, simulated Off state |
| qnx-first-load.txt | QNX version, network isolation and exact worker failure |
| installed-final-renderer.log / reinstalled-renderer.log | Separate native loading runs |
| preservation.json / redeploy-after-restore.json | Hash preservation and reproducible recovery evidence |

The [existing original/native/V2 comparison](docs/v2/README.md) remains useful. Original MTools has the same six tiles; Baitermin adds the wordmark and neutral panels. Native MBoost retains eight small gauges plus its tall boost tile, whereas V2 proposes six history cards and a left navigation rail. The original controller/model contracts were retained in native resources.

The standalone HTML was opened locally in Chrome and Studio/Boost inspected. Its graphs and navigation are design simulation only. It is not served as the emulator UI and was not substituted for the failed QNX screen.

## Verified colour boundary

Bronze, red, blue, purple, green, white, amber, orange and a custom RGB sample passed the temporary in-memory header experiment. The production 53-picture map and 108,821 explicit mask pixels retain their existing scope. Forty-four host tests verify relevant app backup, ownership, restoration and version handling on a normal host filesystem with matching factory inputs.

Those results do not prove native theme synchronization, guest settings persistence, exact RGB of every shaded pixel, QNX filesystem recovery, or a functioning physical head unit. Factory Orange remains a restore operation. Warning indicators, shift lights, STOP controls and critical temperature colours were not changed.
