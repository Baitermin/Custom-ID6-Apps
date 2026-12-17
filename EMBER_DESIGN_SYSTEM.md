# Baitermin ID6 · Baitermin CLIQUE

> Phase 1 record. See [V2 comparison](docs/v2/README.md), [current validation](BAITERMIN_VALIDATION.md) and [local instructions](BAITERMIN_LOCAL_BUILD.md). The latest design keeps M titles and uses the supplied BAITERMIN wordmark.

Design for one quick glance and one obvious controller selection. Keep the primary reading still as values change. Use the same visual identity at launch, in the list and on the installer.

[Simulated screens](#simulated-screens) · [Resource inventory](docs/ember/resources.tsv) · [Build boundaries](EMBER_AUDIT.md)

## Canvas and type

At 1280 × 480 reserve the existing 44 px native header band. Keep additional status text separate from the wordmark. The concepts use 32 px outer margins, 12–16 px gutters, 24 px internal padding and a 4 px baseline grid. Their extra footer and vehicle caption identify the study only. Retain the application's production coordinates and controller order.

Use Arial Bold with Liberation Sans Bold for Linux Baitermin rendering. Use 28 px in the header, 23–26 px for selections, 18–22 px for secondary labels and 42–100 px for driving readings. Reserve 138 px for the central gear in the Shift concept. Keep units adjacent and align numeric columns. Use fixed-width cells for live digits and an explicit unavailable state for missing data. Never present missing data as zero.

## Palette

| Token | Value | Purpose |
|---|---|---|
| Ink | `#060709` | Main background |
| Raised | `#101114` | Installer and menu chrome |
| Charcoal | `#18191D` | Card base, gentle vertical shading |
| Divider | `#37393C` | Inactive separators |
| Primary | `#F5F5F4` | Readings and titles |
| Secondary | `#ABB1BB` | Units and metadata |
| Bronze | `#E5A365` | Wordmark, focus and selected values |
| Amber | `#FFBE3F` | Attention with a text explanation |
| Danger | `#E5584F` | Existing installer danger controls with dark text |

The palette in [ember.py](source/native/tools/ember.py) supplies preview swatches. Studio's native choices remain unchanged.

| Design choice | Reference | Design choice | Reference |
|---|---|---|---|
| Baitermin Bronze | #E5A365 | Motorsport Red | #FF525C |
| Electric Blue | #48ADFF | Deep Purple | #AE89FF |
| Emerald Green | #43D397 | Ice White | #EDF5FF |
| Golden Amber | #FFBE3F | Factory Orange | #FF5500 |
| Custom Colour | Existing hue and strength controls | | |

Keep warning red independent of any preset. Use text and shape to communicate focus, active state and severity even with red or white accents. A factory swatch is illustrative. Restoration must always use the existing restore path.

## Components

- **Mark** — Use the supplied BAITERMIN alpha mask beside the original M title. Never recolour third-party logos. Retain MG Flasher compatibility attribution.
- **Icons** — Simple line drawings on a 32-unit grid, supersampled into a 128 px symbol. The iDrive list uses a static 549 × 484 image. No vehicle values, animation or data acquisition on hover.
- **Focus** — Use one bright 3 px outline, a left bar and warm inset shading in concepts. Keep the existing iDrive ring and active badge models. Turning moves focus, pressing selects and BACK returns through the existing hierarchy. Do not rely on touch, colour alone or small gestures.
- **Buttons** — A 76 px concept row has a left label and a right-aligned value. A selected item remains distinct from an enabled function. Keep unavailable actions dim with a reason. Do not remove any confirmation, tune question or restart warning.
- **Gauges** — Use high-contrast segmented arcs, longer quarter marks and restrained highlights. Existing Boost artwork retains 16 segments and its native palette, alert strip, units and scale. The broad round gauge is a study only. Shift uses the existing light art. Do not infer new thresholds from simulated telemetry.
- **Failures** — Retain error copy, state, acknowledgement and recovery actions. Pair a warning colour with a readable message. Never use an accent to obscure warning layers or give a simulated success impression in production.

## Simulated screens

These PNGs are design proposals, including proposed layouts, swatches and sample rows. They share the real header generator and selected art helpers. They do not establish native behaviour. Lights uses the repository's M140i illustration as an explicitly labelled F20 reference. Tuning shows unverified compatibility.

### Baitermin Studio

![Baitermin Studio simulated data](docs/ember/previews/MTools.png)

### Baitermin Boost

![Baitermin Boost simulated data](docs/ember/previews/MBoost.png)

### Baitermin Shift

![Baitermin Shift simulated data](docs/ember/previews/MShift.png)

### Baitermin Thermal

![Baitermin Thermal simulated data](docs/ember/previews/MTemps.png)

### Baitermin Performance

![Baitermin Performance simulated data](docs/ember/previews/MLaunch.png)

### Baitermin Diagnostics

![Baitermin Diagnostics simulated data](docs/ember/previews/MCodes.png)

### Baitermin Service

![Baitermin Service simulated data](docs/ember/previews/MService.png)

### Baitermin Recorder

![Baitermin Recorder simulated data](docs/ember/previews/SaveDiag.png)

### Baitermin Tuning

![Baitermin Tuning simulated data](docs/ember/previews/MGFlasher.png)

### Baitermin Lights

![Baitermin Lights simulated data](docs/ember/previews/MStrobe.png)

## Reproduce the artwork

Run with Python 3.12 and Pillow from the repository root. The first command regenerates the concept PNGs. The second refreshes static launch artwork and the two MTools package PNGs. Neither command builds a screen pack.

```sh
python source/native/tools/preview_ember.py
python source/native/tools/make_ember_hover.py
python source/native/tools/set_list_order.py --check
cd source
python -m unittest discover -s tools
```

Check rendered labels after changing fonts. Full pack regeneration uses additional upstream font and asset dependencies described in [the audit](EMBER_AUDIT.md).
