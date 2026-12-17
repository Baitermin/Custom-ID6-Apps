# Baitermin ID6 — local IDEmu setup

Test date: 17 December 2026, Europe/Copenhagen. Development source: ember/design-system at 9251628556499be96023480e22b33f0cd6495a36. Main was not used for development. See [results](BAITERMIN_IDEMU_TEST_RESULTS.md) and [native V2 plan](BAITERMIN_NATIVE_V2_PLAN.md).

## Outcome and boundaries

The verified MTools ARM plugin loads into the original HMI, but its full-screen worker cannot initialize IDEmu's incomplete Screen implementation. This is not a working full-screen Baitermin installation. Only MTools was deployed. The other nine apps were built/validated and rendered on the host, not installed. No physical vehicle, ECU, tuning, lighting or actuator command was used.

The existing original F20, Phase 2A, earlier native-plugin experiment and upstream v1.9 experiment remain separate. A new f20-baitermin environment uses independent copies of all four images. The final state is stopped with baseline images/configuration restored; the lab ID and distinct local ports remain. Eleven original-project checksums and sixteen Phase 2A checksums matched the previous preservation manifests.

Private paths and files are recorded only in the external lab directory. No firmware, frameworks, SDK, credentials, fonts, compiled payloads, emulator screenshots or personal paths are included in this commit.

## Discovered environment

| Component | Observed |
|---|---|
| Host | Windows; PowerShell; Ubuntu 24.04.5 LTS through WSL2 |
| Kernel | 6.18.33.2-microsoft-standard-WSL2, x86_64 |
| IDEmu | b6bb8087b423184a814d82c1344d4a5c8d931310 with preserved local Phase 2A renderer improvements |
| QEMU | Patched 11.1.2, OMAP5/Cortex-A15 guest |
| Guest | QNX 6.5.0, armle; 1280 × 480 |
| Rendering | Existing Mesa software-rendering path; original HMI, not a browser dashboard |
| Python | WSL 3.12.3; Windows 3.12.5 |
| Private build venv | Pillow 13.0.0, cryptography 50.0.0, pyelftools 0.33, Capstone 5.0.9; system zlib 1.3 |
| C/C++ | Ubuntu GCC/G++ 13.3.0 |
| Go | No existing PATH installation found; checksum-verified Go 1.27.5 installed in the external lab only |
| JavaScript | Existing Windows Node 22.19.0 |
| Fonts | Existing Windows Arial Regular/Bold/Black available; checked Arial Narrow Bold filename unavailable |
| QNX SDK | qcc/ntoarm-g++ not found on PATH or in searched WSL home/opt and common Windows locations; a licensed SDP installation was not established |
| Private BMW inputs | Existing local emulator system/resource images; matching AppFramework/CoreFramework pair and 14 factory accent assets verified read-only |
| Existing native example | Earlier EMBER Test report proves native RA menu callbacks, colours and small text checkpoints; it does not prove Screen windows |
| Original connections | Original F20 8765, Phase 2A 8766, earlier plugin lab 8767, prior upstream lab 8768 |
| New lab | Loopback HTTP 8769, SSH bridge 2227, simulated CAN/GPS ports 29578/29579 |

The new guest starts with QEMU -nic none. Guest ifconfig showed only lo0 and pflog0. The HTTP server binds loopback. The scripts accept no head-unit address and no network deployment target.

## Actual emulation capabilities

| Capability | Evidence and limit |
|---|---|
| QNX ARMv7 code | MTools ELF32 little-endian ARM v7/EABI5 shared library loaded in the actual QNX guest |
| BMW PluginApp | Native dlopen, connector 247 and successful application integration logged |
| RHMI XML | MTools entry and original HMI controls rendered; earlier RA test plugin provides stronger menu/model evidence |
| MSP1 packs | All 34 validated; ten selected apps rendered by actual C host workers with test doubles. Target worker fails before presenting a pack |
| Native Screen | Not working for these workers: missing required window APIs and buffer/presentation functionality |
| LayerManager | Existing IDEmu shim supports selected HMI/map paths, not a general independent-window compositor |
| iDrive input | Menu rotation/press, OPTION, BACK and three open/close cycles exercised |
| Simulated data | Host fixtures provide real C worker/model tests over loopback. They do not establish end-to-end vehicle signals in the QNX plugin |
| Plugin installation | Verified offline image staging, removal and reinstallation; no SCP/SFTP |
| Persistence | Images are loaded into guest RAM. General guest changes do not persist automatically across cold starts |
| Binary console transfer | Unsafe for arbitrary bytes: raw cat changed a genuine CRLF in libMTools.so. The offline image contained the exact original bytes |

The new adapter is intentionally restricted to MTools until its complete target load/render/recovery gate passes. It does not expose the other catalogue apps for installation.

## Signed input and native build requirements

Official CalgonDD v2.0.0 input, Git baseline f13636246799e43c9ec53953ffeb14e5504ccb13:

| Input | SHA-256 |
|---|---|
| ID6-App-Files.json | 3234894f34433e5a5b4ed87fe66305bec1824461aa5f726e735e33f45beaee2d |
| ID6-App-Files.json.sig | 0d08c34245e5d56c7685e0df72e55b3c00241144991d23bfb5ce54230829f57d |
| ID6-App-Files.zip | 36e6002038478f6491242a59767a1035fec549434ddc9c2118eb6a81236bf097 |

The original Ed25519 key/signature, pinned manifest, catalogue, archive length/digest and all 170 members passed the existing verifier. Thirty-five unchanged ARM inputs were reused. Custom resource output is locally assembled and does not inherit the upstream signature. No trust root, firmware profile, hash gate, production map rule, warning colour or native production source was changed.

Native changes still require licensed QNX SDP 6.5, GCC 4.4.2 ARMv7 little-endian, matching authorised BMW frameworks and runtime link inputs. The earlier minimal Clang-built RA example is not a replacement for that complete supported toolchain.

## Repeatable commands

Use Bash in Ubuntu. Define REPO, LAB, IDEMU and BASELINE to the actual existing development checkout, external lab, preserved IDEmu checkout and Phase 2A environment respectively. LAB must be outside REPO. The existing lab records its private paths in lab.json. Do not initialize over an existing lab or environment.

~~~bash
# Fetch only; inspect before accepting new source.
git -C "$REPO" fetch origin ember/design-system
git -C "$REPO" status --short --branch
git -C "$REPO" log --oneline HEAD..origin/ember/design-system
# On a clean, reviewed branch only:
git -C "$REPO" merge --ff-only origin/ember/design-system

# inputs-v2 contains the three untouched official signed files.
cd "$REPO/source"
"$LAB/venv/bin/python" -B tools/baitermin_resources.py "$LAB/inputs-v2" --write --reuse-binaries
"$LAB/venv/bin/python" -B tools/baitermin_resources.py "$LAB/inputs-v2"
"$LAB/venv/bin/python" -B tools/stage_payload.py
"$LAB/venv/bin/python" -B tools/stage_payload.py --check

# Once, for a NEW external lab:
cd "$REPO"
"$LAB/venv/bin/python" -B local/idemu_lab.py init --lab "$LAB" --idemu "$IDEMU" --baseline "$BASELINE"
# A stopped lab only; verifies signed resources again and stages only MTools:
"$LAB/venv/bin/python" -B local/idemu_lab.py deploy --lab "$LAB"
"$LAB/venv/bin/python" -B local/idemu_lab.py start --lab "$LAB"
"$LAB/venv/bin/python" -B local/idemu_lab.py status --lab "$LAB"
# Once running: expected nonzero on this incomplete Screen implementation.
"$LAB/venv/bin/python" -B local/idemu_lab.py test --lab "$LAB"
"$LAB/venv/bin/python" -B local/idemu_lab.py capture --lab "$LAB" --name review
"$LAB/venv/bin/python" -B local/idemu_lab.py stop --lab "$LAB"

# Remove only the test plugin; retain native-loading test prerequisites:
"$LAB/venv/bin/python" -B local/idemu_lab.py remove --lab "$LAB"
# Or restore ALL test images and baseline configuration:
"$LAB/venv/bin/python" -B local/idemu_lab.py restore --lab "$LAB"
~~~

The lab verifies its identity, environment link, baseline hashes, server process identity and QEMU image paths/network isolation. Mutation is refused while the guest is running. Existing images are retained in history before replacement. The baseline is checked on every operation. This is a local offline diagnostic mechanism, not the upstream ENET installer. Its limited approval checks do not certify a physical head unit.

PowerShell entry points in local/ provide Build-Baitermin, Start-IDEmu, Deploy-Baitermin-IDEmu, Test-Baitermin-IDEmu and Restore-IDEmu. They take -Repo and -Lab as absolute WSL paths and propagate failures. All six PowerShell files passed syntax parsing. Execution from the WSL UNC path was blocked by the machine's RemoteSigned policy because they are unsigned. No policy was changed or bypassed. Their Windows execution remains unverified; use the tested WSL commands or an independently approved signing/deployment process.

## Recovery limits

A complete baseline plus per-change image history exists outside Git. Tested removal removes MTools from the menu; tested reinstallation loads it again. Full restore returns all four image hashes to baseline. A redeploy after full restore reproduced the exact previously boot-tested sda/shim hashes.

The current QNX4 filesystem has a 48-byte filename limit. The earlier upstream experiment hit this with native accent backup/temp filenames. Do not force accent writes or shorten upstream backup names. A suitable persistent QNX6 development store and validated atomic checkpoint mechanism remain required. Arbitrary binary cat over the console is not such a mechanism. Abrupt termination and two-file staging interruption require restoring the retained complete baseline before restarting.

All original licences and third-party notices remain. MIT covers the main apps, while IDEmu and NBT-AAD carry separate noncommercial terms; AirPlay/UxPlay, libplist and other bundled components have their own obligations. No proprietary inputs or new binaries are distributed.
