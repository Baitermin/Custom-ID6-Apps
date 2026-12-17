# Baitermin ID6 · review changes

> Phase 1 record. See [V2 comparison](docs/v2/README.md), [current validation](BAITERMIN_VALIDATION.md) and [local instructions](BAITERMIN_LOCAL_BUILD.md). The latest design keeps M titles and uses the supplied BAITERMIN wordmark.

Branch `ember/design-system` · base `f136362` · source and artwork only

## Delivered

- Personalised ten application list entries and exact title matches in RHMI pages, generator layouts and the Studio package. Stable identifiers, action IDs, models, weights, ports, worker names and installation locations are unchanged.
- Added a shared B mark, header generator, ten static list icons, Studio loading artwork and text archive, Boost tile shading, segment highlights and major tick styling.
- Updated the WebView dark palette, focus indication, logo, catalogue display labels and Windows title. Original catalogue keys, compatibility details and warning text remain available. No change to signed downloads or release identity.
- Added the [audit](EMBER_AUDIT.md), [design system and 10 simulated previews](EMBER_DESIGN_SYSTEM.md), [resource index](docs/ember/resources.tsv), [roadmap](EMBER_ROADMAP.md) and presentation tests.

**Review boundary** — The PNGs are design studies. The custom Studio swatches, round Boost layout and sample menu arrangements are illustrative. The existing screen packs have not been rebuilt. Native UI coverage is limited to the changed source, static resources and generator output. There is no installable Baitermin release.

## Host verification

Linux checks through `9eef554`. After the Baitermin rename, the gallery and icons were regenerated, then the Python, Node, XML label comparison, Go vet and filtered race checks were repeated. The native simulator tests exercised unchanged C/C++ and existing pack inputs. Commands run under `source/` unless noted. The full suite is not green.

| Check | Result |
|---|---|
| Python 3.12 · `python -m unittest discover -s tools` | 9 passed including branding, slot consistency, static preview models, image sizes, colour bar geometry, release tooling and trace analysis. |
| Node · `node --check web/app.js`, `node tools/test_trust_flow.js`, `node tools/test_android_shim.js`, `node tools/test_ember_labels.js` | Passed. Ten aliases preserve catalogue IDs, needs flags and English compatibility notes. |
| Go 1.27.5 · `go vet ./...` | Passed. |
| Go · `go test -race -timeout 40m ./...` | Four failures from absent staged payload files. A separate race run excluding only the four named below passed for both packages. |
| Android host tests | Gradle wrapper download refused the connection. Standalone Kotlin 2.0.21 and JUnit 4.13.2 ran both unchanged test files against Events.kt and the extracted platform-independent CarLink and pickCarLink definitions from EnetNetwork.kt. All 9 passed. No APK or Android platform build. |
| Native host · `make -C native test` | GCC encountered a Linux C/C++ linkage conflict in test_warm_launch.cpp. Retried with `CXX='g++ -include signal.h'` for host compilation only. HMI, worker and page checks progressed to the CBS failure. Ran all remaining Makefile test commands separately so one failure could not mask the rest. |
| Standalone MTools | Accent plugin host double, hero path without private resources, picture guard, PNG and weather passed. Reap initially failed because PID 1 left a zombie. The unchanged executable passed with a Linux child subreaper. Accent core compiled but needs private factory and reference fixtures, also required for the accent tool and app integration scripts. |
| Resource checks | List order and labels passed. Reversing the alias strings reproduced every changed XML byte for byte against main. All 34 tracked packs matched index regeneration in memory. Native XML and manifests parsed, text archives passed CRC and all concept PNGs decoded. Reviewed the gallery visually. |
| Full asset and staging checks | `native/tests/test_plugin_xml.py` reached the missing image ZIP check for all 15 apps after reference checks. `ID6_PUBLIC=1 python native/tools/make_accent_maps.py --check` needs MCodes_ALL_Images.zip. `python tools/stage_payload.py --check` needs payload/MBoost/MBoost.manifest and the remaining staged output. No substitute files were fabricated. |

The four excluded Go cases were `TestTheBuiltInAppsAreACompletePack`, `TestMHDLiveV2FilesAreStagedAndDiffer`, `TestMHDLiveV2HasNoOptionMenu` and `TestEveryMStrobeCarHasItsFilesAndTheyDiffer`.

### Native host outcomes

The continuation from the CBS suite through the final trace check ran 34 commands. 27 succeeded and seven reported failures or missing resources. Passing suites included 92 lighting simulator cases, five Boost MOST cases, four warm-worker cases, 23 diagnostics cases and seven diagnostics MOST cases. These counts describe host simulations only.

### Native host exceptions

- The service CBS test `test_no_car_still_ends` observed DONE without the expected error record. Transport `test_timeout_is_bounded` measured 2.61 seconds against a 2 second limit. Both failures reproduced with newly compiled workers from unchanged `f136362` in a separate directory. No thresholds or transport logic were changed.
- One of two trace sink tests failed. In `test_unwritable_output_does_not_stop_receiver`, the path created as a directory had become a regular file before the test called rmdir. This also reproduced in a clean baseline build at `f136362`.
- MShift screen references require Arial Narrow Bold. The dash screen tests require absent Boost and Thermal image ZIPs and Arial Bold. Both MHD screen suites and the separate MTools accent page comparison require Arial. Baitermin uses Liberation Sans for its own Linux renders. It does not substitute a different typeface for those upstream comparisons.

## Target status

No QNX compilation, IDEmu, Windows executable test, physical vehicle connection, installation or ECU / transmission changes. No proprietary inputs were obtained. Native artwork must be regenerated, checked against the exact authorised build and tested separately. The existing factory restore, probation, warning and confirmation mechanisms are unchanged.
