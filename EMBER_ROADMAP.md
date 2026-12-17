# Baitermin ID6 · roadmap

> Phase 1 record. See [V2 comparison](docs/v2/README.md), [current validation](BAITERMIN_VALIDATION.md) and [local instructions](BAITERMIN_LOCAL_BUILD.md). The latest design keeps M titles and uses the supplied BAITERMIN wordmark.

## Review and validation before release

1. Review the [simulated gallery](EMBER_DESIGN_SYSTEM.md) and check the new static icons at list scale. Confirm which proposed layouts merit further work.
2. On an authorised build host, regenerate resources from a clean checkout. Compare model and image IDs, connector slots, archive sizes, M Apps and vehicle variants. Rebuild indexes and accent maps. Require passing staging, signed-pack and recovery tests. Resolve the baseline failures in [the test record](EMBER_CHANGELOG.md) separately.
3. Check Windows WebView2 dark and light themes, localisation, keyboard focus, scaling and confirmation text. Test controller focus, clipping, state changes and interrupted startup in IDEmu. Confirm NBT-AAD and Agent coexistence separately.
4. Any future physical validation needs explicit authorisation and an independent compatibility review. No installation or firmware changes are part of this branch.

## Deferred features

| Proposal | First question for future work |
|---|---|
| Native G-force meter | Which validated signals, axes, units and unavailable states are available? |
| Custom startup animations | Can the supported startup path preserve boot time and factory recovery? |
| Car image installation over ENET without USB | How can image validation, backup, interruption recovery and user confirmation be preserved? |
| Additional visual effects | What is the frame-time and memory budget with Android Auto active? |
| Extended colours | Which further controls can join the hash-checked map without touching warnings or changing restore behaviour? |
| Verified MG Flasher integration | Can the provider and an authorised test environment establish exact DME and Custom Code support? A Stage 2 label is insufficient. |
| KOMBI and HUD | What supported interfaces, priority rules and safety restrictions apply? |

These are research tasks only. No new vehicle commands, data collection, animation, ENET image transfer or cluster integration are included.

## Keeping up with CalgonDD

Start on a clean review branch based on the latest Baitermin changes. Inspect the upstream default branch and commits before integrating. The example uses upstream main. Add the remote only once, checking its URL first.

```sh
git remote -v
git remote add upstream https://github.com/CalgonDD/Custom-ID6-Apps.git
git fetch upstream
git switch -c ember/upstream-review ember/design-system
git log --oneline HEAD..upstream/main
git merge --no-ff --no-commit upstream/main
```

Review upstream safety, protocol, installer, licence and identifier changes first. Review the ten keys in ember.py and the WebView map. Keep upstream XML titles. Regenerate derived resources from the reconciled sources. Never resolve a pack conflict by guessing which binary is newer. Repeat host, archive, hash, staging and target checks. Commit the reviewed result on the integration branch and request review into the Baitermin branch. Leave main untouched.
