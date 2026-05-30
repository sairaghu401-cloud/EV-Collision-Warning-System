# Project Structure Documentation

## Current Repository Layout

```text
EV-Collision-Warning-System/
├── README.md
├── index.html
├── firmware_esp32.py.py
├── Collision-Warning-System.pptx
├── EVT Project report .docx (1).pdf
├── assets/
│   └── diagrams/
│       ├── system-architecture.svg
│       └── processing-pipeline.svg
└── docs/
    ├── architecture-diagram.md
    ├── hardware-architecture.md
    ├── software-architecture.md
    ├── sensor-fusion.md
    ├── collision-risk-assessment.md
    ├── raspberry-pi5-processing-workflow.md
    ├── esp32-firmware.md
    ├── fft-relative-speed-estimation.md
    ├── random-forest-collision-classification.md
    ├── results.md
    ├── future-scope.md
    └── project-structure.md
```

## Directory Intent

- `assets/diagrams`: reusable SVG technical diagrams for README and docs.
- `docs`: deep-dive engineering documents for architecture and implementation details.
- root files: entry points for repository overview (`README.md`) and GitHub Pages landing (`index.html`).

## Recommended Evolution

As implementation code grows, consider introducing:

- `rpi/` for Raspberry Pi processing code.
- `esp32/` for firmware source and deployment instructions.
- `data/` for sample logs and model artifacts metadata.
- `tests/` for parser, feature, and model verification.
