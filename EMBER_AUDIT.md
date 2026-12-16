# Baitermin ID6 · repository audit

Audited Baitermin/Custom-ID6-Apps at `f136362`, based on [CalgonDD/Custom-ID6-Apps](https://github.com/CalgonDD/Custom-ID6-Apps). This branch is a presentation review for an October 2017 BMW 120i F20 LCI M Sport, B48 Gen 1, NBT EVO ID6, NBTevo_Y21432J, 1280 × 480, NBT-AAD and NBTApps Agent. Firmware and vehicle details come from the owner. No compatibility determination was made. The reported Stage 2 calibration, estimated 340 hp / 500 Nm and xHP Stage 3 establish neither the installed Custom Code version nor a safe operating range.

## App inventory

Paths below are relative to `source/`. Stable IDs come from `apps.json` and `native/plugin/<ID>.manifest`. The table links to concept renders with simulated data. The generator column points into `native/tools/`.

| Original name · ID | Slot | Display name and preview | Principal artwork / layout generators |
|---|---:|---|---|
| MTools | 247 | [Baitermin Studio](docs/ember/previews/MTools.png) | make_mtools_fullscreen, mtools_accent_pages |
| MBoost | 224 | [Baitermin Boost](docs/ember/previews/MBoost.png) | make_bars, make_mboost_art, make_dash_pack |
| MShift | 226 | [Baitermin Shift](docs/ember/previews/MShift.png) | make_drive_apps, make_mshift_art, make_screen_pack |
| MTemps | 227 | [Baitermin Thermal](docs/ember/previews/MTemps.png) | make_mtemps_art, make_dash_pack |
| MLaunch | 228 | [Baitermin Performance](docs/ember/previews/MLaunch.png) | make_mlaunch_art, make_mlaunch_fullscreen |
| MCodes | 105 | [Baitermin Diagnostics](docs/ember/previews/MCodes.png) | make_drive_apps, make_mcodes_fullscreen |
| MService | 250 | [Baitermin Service](docs/ember/previews/MService.png) | make_mservice |
| Save Diagnostics · SaveDiag | 246 | [Baitermin Recorder](docs/ember/previews/SaveDiag.png) | make_savediag, tune_app |
| MGFlasher | 252 | [Baitermin Tuning](docs/ember/previews/MGFlasher.png) | make_mgflasher, tune_app, tune_page |
| MStrobe | 243 | [Baitermin Lights](docs/ember/previews/MStrobe.png) | make_mstrobe_fullscreen, make_mstrobe_cars |

Other catalogue entries keep their upstream names and slots (MHDLive 225, Airplay 248, BM3 251, MHybrid 244 and M Apps / MApps 249). M Apps combines five dashboards and can inherit their regenerated artwork. Its own title, replacement rules and controller routes stay intact. Original names remain in compatibility messages, logs, settings, file names and some embedded page artwork.

## Resource ownership

[Resource index](docs/ember/resources.tsv) enumerates tracked graphics, packs, text archives, manifests and XML, including historical documentation images. Pixel sizes are read from files. Palette and type rows give candidate source line numbers from a text scan of native generators, rendering sources, WebView and Windows resources. They include numeric false positives. Compiled pixels, runtime expressions and absent private resources cannot be exhaustively classified by literal search.

| Location | Role and change boundary |
|---|---|
| native/art | Original hover art in previews, MHD headings and v2 graphics, brand marks and seven vehicle WebPs. The new ember folder holds ten static 549 × 484 icons. No BMW firmware artwork was imported. |
| native/tools/layouts, native/plugin | Seven detailed design XMLs feed full-screen generators. Installed XML retains the entry, focus, option, preview and action models. Plain loading art is commonly 55998 and full-screen header 55997. IDs vary for the preview itself. Preserve each application's own mapping. |
| native/mtools/package | MTools has a separate XML and text model 1. Its source text, locale archive and package images must agree. Keep the legacy list pages for reference. |
| native/tools | preview, add_still_previews, plain_page, fs_header, fs_tiles, fs_pack, tune_page, shift_art and app-specific scripts draw captions, tiles, bars, warning layers and focus rings. make_screen_pack, pack_index and png_small encode and constrain the results. |
| native/plugin | 34 checked-in screen packs include M Apps, MHD v2 and vehicle variants. Image ZIPs are ignored build products. Text ZIPs often carry placeholders. MTools is a real text database. The current packs retain upstream pixels until regenerated. |
| native/src, native/mtools/src | C/C++ models and generated headers, controllers, host fakes, screen and worker code. Check embedded colours, palettes and text in the app sources and dash_models headers before moving any labels or changing dimensions. |
| web, main.go, winres, android | WebView HTML, app.css tokens, app.js catalogue labels, i18n and inline SVG. Windows title comes from main.go. Original executable icons, syso and Android launcher resources remain. Shared web changes may also appear on Android. |
| docs, ../docs/screenshots | Historical reference designs, car layers and real upstream screenshots. None represents Baitermin running in a car. |

Arial regular, Bold, Narrow Bold and Black are host dependencies across legacy generators. Some scripts use DejaVu Sans or Windows-specific Arial Black paths. Existing fonts are not redistributed. Baitermin uses Arial Bold or installed Liberation Sans Bold on Linux. Changing metrics can clip labels, especially translations, so verify narrow and long names separately.

## Build and installation boundaries

- Display-only XML strings, text databases, static PNGs and matching pack pixels can change without QNX compilation when IDs, ABI, geometry and model contracts remain fixed. Regenerate the archives and pack indexes together. A generator that updates C headers requires a diff review before reusing a binary.
- Native model changes, live theme propagation beyond the existing map, text embedded in C/C++, additional actions, gauges with new data bindings and renderer changes require a licensed native build. No native sources or generated C headers were edited.
- The installer embeds the web UI and local payload. The Go catalogue also supports signed app updates. A downloaded upstream pack may show upstream artwork even when the installer uses Baitermin labels. Keep signature validation, release provenance and version checks. Never treat a label as evidence of installed content.
- See [build instructions](source/docs/BUILD.md), `tools/build_native.py`, `native/build.sh` and the separate MTools build scripts. Native prerequisites include licensed QNX SDP 6.5 ARMv7 little-endian GCC 4.4.2, matching authorised private libAppFramework.A.so and libCoreFramework.A.so, plus the required runtime link inputs. QNX_HOST, QNX_TARGET, QNX_CONFIGURATION, NBTEVO_FRAMEWORKS_DIR and NBTEVO_RUNTIME_DIR select local inputs. Keep these private. Some upstream instructions describe earlier app counts. Use the actual catalogue and staging checks.
- After resource generation run `python native/tools/set_list_order.py` and its `--check` mode. This final pass restores upstream weights and Baitermin titles. Rebuild dependent M Apps and vehicle variants, index final packs and regenerate the applicable accent map with `native/tools/make_accent_maps.py` before its `--check` pass. Use ID6_PUBLIC=1 for public inputs. Verify XML, every referenced image, archive size and all map hashes, then stage authorised outputs with `tools/stage_payload.py` and run its `--check` mode. The repository enforces image archives under 1,000,000 bytes in its XML test.
- Windows x64 requires Go per go.mod, vendored modules and WebView2. The release builder checks staging, builds the installer, writes archives and checksums and supports signed packs. Review `install.go`, `profiles.go`, `display.go`, `appfiles.go` and rollback tests before release. Firmware matching, conflict checks, confirmations, backup, transactional recovery and removal were left untouched. No release was built.

## Coexistence and colour

Upstream [issue 35](https://github.com/CalgonDD/Custom-ID6-Apps/issues/35) is relevant prior experience only. NBT-AAD and these apps share screen composition and compete for focus. Check Android Auto transitions, reverse and PDC priority, knob ownership, audio continuity, return from BACK, cold start and recovery after an interrupted screen in an authorised test environment. Check Agent version, slot and port conflicts, firmware-specific libraries and free resources. The current branch preserves assignments and does not change subscription or transport behaviour.

Studio already has factory orange, 22 other named colours and a 36 × 5 custom grid. The existing map covers selected Studio, Diagnostics, Lights and Performance controls and MHDLive. It identifies specific rings or active frames by image ID, pixel family and file hash. It excludes general gauge art. Other Baitermin apps have no blanket runtime recolouring. A new pack hash requires a new map. Preserve the existing blue and orange mask reference colours when preparing map inputs.

The accent tool recognises 14 core and 15 optional iDrive resources, checks known hashes and brand, keeps originals, verifies writes and provides factory restoration and startup probation. Factory Orange is a restore operation. A matching RGB value alone cannot replace it. The proposed palette remains a design reference. No new resource targets, colour writes or automatic restarts were added.

## Licensing

Keep [LICENSE](LICENSE), [source/LICENSE](source/LICENSE) and [third-party notices](source/third-party) with all contributions and distributions. The project is MIT with CalgonDD, ID6 Apps contributors, cauliflowermossgrape and translation credits. iDriveDeck and idrive7-apps contributions are MIT. NBT-AAD by nanaisu has a required notice and PolyForm Noncommercial 1.0.0 terms. Review these separately before redistribution or commercial use. MG Flasher and bootmod3 are independent trademarks without endorsement. See BM3-MGFlasher-NOTICE.

The tree also carries Go and x/crypto and x/sys notices, go-webview2 MIT, go-winloader ISC, UxPlay GPL-3.0 source and licence, libplist LGPL-2.1, llhttp MIT and OpenSSL 1.1.1w terms. Keep applicable source obligations and notices. No permission to distribute proprietary BMW frameworks, firmware, private logos or host fonts is implied.

See [test results](EMBER_CHANGELOG.md) and [upstream maintenance](EMBER_ROADMAP.md).
