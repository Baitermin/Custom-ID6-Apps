# Baitermin ID6 V2

[**Download the offline simulation**](Baitermin-ID6-V2.html) · [Native validation](../../BAITERMIN_VALIDATION.md) · [Build guide](../../BAITERMIN_LOCAL_BUILD.md) · [Official artwork](../../branding/README.md)

Save the HTML file using GitHub's download button and open it locally in a modern browser. It contains the graphics, CSS and JavaScript. No server, login, telemetry or vehicle connection is required. Use left and right for apps, up and down for focus and Enter to select. The nav shows a seven-item window. Click the cycle button on a Boost card to change its example signal. Choose a swatch or a custom RGB colour in Studio. Grip moves its G-ball using generated values. Reset clears the simulated session. Motion pauses on hidden tabs and honours reduced motion. Controls marked as illustrations send no commands.

![V2 Boost dashboard](Boost.png)

## Original, native and simulated

The first two columns are the same inputs sent to Linux host builds of the original C renderers. The bottom captions sit outside the 1280 × 480 surface. The third column is a design study with simulated data. Select an image for full size. The native screens keep their M names, menu models and controller paths. The browser layouts are a design target.

| Original public pack | Native artwork on this branch | V2 simulation |
|---|---|---|
| MTools ![MTools](original/MTools.png) | MTools ![MTools with wordmark](../ember/host/MTools.png) | Studio ![Simulated Studio](Studio.png) |
| MBoost ![MBoost](original/MBoost.png) | MBoost ![MBoost with wordmark](../ember/host/MBoost.png) | Boost ![Simulated Boost](Boost.png) |
| MShift ![MShift](original/MShift.png) | MShift ![MShift with wordmark](../ember/host/MShift.png) | Shift ![Simulated Shift](Shift.png) |
| MTemps ![MTemps](original/MTemps.png) | MTemps ![MTemps with wordmark](../ember/host/MTemps.png) | Thermal ![Simulated Thermal](Thermal.png) |
| MLaunch ![MLaunch](original/MLaunch.png) | MLaunch ![MLaunch with wordmark](../ember/host/MLaunch.png) | Performance ![Simulated Performance](Performance.png) |
| MCodes ![MCodes](original/MCodes.png) | MCodes ![MCodes with wordmark](../ember/host/MCodes.png) | Diagnostics ![Simulated Diagnostics](Diagnostics.png) |
| MService ![MService](original/MService.png) | MService ![MService with wordmark](../ember/host/MService.png) | Service ![Simulated Service](Service.png) |
| Save Diagnostics ![Save Diagnostics](original/SaveDiag.png) | Save Diagnostics ![Save Diagnostics with wordmark](../ember/host/SaveDiag.png) | Recorder ![Simulated Recorder](Recorder.png) |
| MGFlasher ![MGFlasher](original/MGFlasher.png) | MGFlasher ![MGFlasher with wordmark](../ember/host/MGFlasher.png) | Tuning ![Simulated Tuning](Tuning.png) |
| MStrobe ![MStrobe](original/MStrobe.png) | MStrobe ![MStrobe with wordmark](../ember/host/MStrobe.png) | Lights ![Simulated Lights](Lights.png) |

## Motion and colours

| Electric Blue | Bronze |
|---|---|
| ![Boost blue](Boost-blue.png) | ![Studio bronze](Studio.png) |
| ![Grip blue](Grip-blue.png) | ![Grip bronze](Grip.png) |

Grip is a simulation only. The circular plot has 0.5 and 1 g guides. The resultant is the magnitude of the lateral and longitudinal components. The trail is bounded at 28 samples. An actual implementation requires authorised compatible signals, verified axis orientation, units, timestamps and dropout handling. No plugin identifier, worker, vehicle reader or install option was added.

## Windows installer

![Windows WebView with simulated bootstrap](Installer.png)

Captured in Chromium with the real web assets and a local bootstrap stub. The top-right colour control is local to the installer. It cannot change a car or read Studio settings. Only matched custom artwork receives V2 markers. An original CalgonDD download keeps original catalogue labels.

## Design choices

The [BoostMyHeadunit public site](https://boostmyheadunit.com/) shows a compact navigation rail, numeric readings above moving traces, prominent timing results, a race display and a circular grip view. The public monitoring video shows traces moving while card geometry stays fixed. The V2 study uses independently built cards, restrained single-colour fills, a numbered seven-item rail, monochrome wordmark and a persistent simulation label. No reference-site images, code or logos are bundled. The Lights view uses the existing [M140i illustration](../../source/native/art/mstrobe_cars/M140i.webp).

The design target is an October 2017 BMW 120i F20 LCI M Sport, B48 Gen 1, MG Flasher Custom Stage 2, xHP Stage 3, NBT Evo ID6 NBTevo_Y21432J and 1280 × 480. This profile confers no firmware approval. Native Android Auto, NBT-AAD and NBTApps Agent coexistence still need an isolated target test. Screen ownership, ports, IPC, focus and shutdown logic remain unchanged.

## Implementation boundary

| View | Existing resources and behaviour retained | Work needed to reach the concept |
|---|---|---|
| Studio | Effects, car picture, custom grid and restoration | New preview states, persistence and verified cross-app reapplication |
| Boost | Gauge assignments, signals and original units | Rolling sample buffer and controller-driven tile layouts. Metric defaults apply only to the demo |
| Shift | Gear, speed and progressive lights | Additional live bindings and a wide RPM layout with verified shift thresholds |
| Thermal | Three temperatures, thresholds and warnings | Timestamped history, target progress and missing-reading states |
| Performance | Timing logic and existing results | Additional split layouts and result navigation |
| Diagnostics | Existing actions and confirmations | Verify voltage source and status mappings before adding widgets |
| Service | Verification, history and recovery | Timeline layout and row focus mapping |
| Recorder | Existing snapshot collection and retention | Verified storage totals and report navigation |
| Tuning | Compatibility checks and confirmations | Verified active-state presentation only. The mock profile is not a detection result |
| Lights | Original STOP, warnings and controls | Derive front and rear status from verified existing state. Off-road use only |

**Performance estimate.** At 10 Hz, six graphs with 61 samples each need 2,928 bytes for one float and one 32-bit timestamp per sample. A 28-point two-float trail adds 224 bytes. One RGBA 1280 × 480 surface uses 2,457,600 bytes. Double buffering costs 4.69 MiB. Full redraw at 10 Hz writes at least 23.44 MiB/s before blending and scaling. These are arithmetic estimates. For QNX, reuse the existing surface and fixed-size buffers, coalesce updates, draw dirty regions and stop drawing when hidden. Measure CPU, allocation, frame latency, controller response and restoration under load in IDEmu before enabling motion. No new polling or worker traffic is justified by these concepts.
