# Reference material and hardware assets

## Included sources

| Asset | Attribution recorded in the repository | Role |
|---|---|---|
| [paper.pdf](paper.pdf) | Patorkar, Gangisetty and Jawahar, *MOTOR: A Multimodal Dataset for Two-Wheeler Rider Behavior Understanding*; repository citation: arXiv:2605.2550 (2026), https://varuniith.github.io/MOTOR-Dataset/ | Motivation for retaining synchronised video and raw sensor telemetry |
| [paper2.pdf](paper2.pdf) | Jain, Palla and Gangadharan, *Efficient Time Series Transformer Architecture for Generalised Two-Wheeler Driving Event Recognition*; uploaded manuscript | Reference for time-series event-recognition experiments |
| [3DPrint Case](3DPrint%20Case/) | Ankit Jangid, [GRABCAD Raspberry Pi 4 case](https://grabcad.com/library/raspberry-pi-4-case-4) | Imported case assets |
| [3DPrint CM](3DPrint%20CM/) | FreyCraft, [Printables Camera Module 3 case](https://www.printables.com/model/557381-case-for-raspberry-pi-camera-module-3) | Imported camera-case asset |

Bibliographic entries above reproduce repository attribution; they are not an independent verification of publication status. Consult the included manuscripts for their exact methods and findings. Check upstream licensing before redistributing or adapting third-party models or designs; this directory does not grant additional rights.

## Relationship to implementation

The project retains IMU samples, GPS sentence timing, camera PTS and run metadata for later synchronisation. The selected classifier is LightGBM with sensor and optical-flow features. Transformer and DINOv2 experiments are alternatives, so paper motivation should not be presented as evidence that the selected model implements an entire published architecture or reproduces paper results.

See [ML documentation](../Code/ML/README.md), [hardware setup](../Code/DataCollector/setup.md) and [CAD](../CAD/README.md). Saved project metrics are in `ml_outputs/07_test/`, separately from the reference papers.

## AI assistance disclosure

The repository records Codex, Claude and Gemini assistance with the collection workflow. Codex also assisted with reviewing repository documentation against source and saved artifacts. No public prompt/conversation archive is included; do not invent conversation URLs. Hardware measurements, model evaluation and attribution checks must be assessed through their own evidence rather than inferred from AI-generated prose.
