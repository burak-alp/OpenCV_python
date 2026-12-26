# Computer vision with Python and OpenCV

**Featured experiment · [Anonymous doorway counter](doorway-counter/)**

A single object pauses on a boundary. The baseline logs five entries and four exits. A second rule waits for the track to settle on the other side and counts one entry.

[![Comparison of two crossing rules on synthetic clips](doorway-counter/results.svg)](doorway-counter/)

[Run the benchmark](doorway-counter/README.md) · [Inspect the results](doorway-counter/benchmark.csv) · [Read the counter](doorway-counter/counter.py)

## Earlier experiments

| Topic | Starting point |
| --- | --- |
| Foreground segmentation | [Traffic video and contour counting](Code/Tesseract_read/AracSayma.py) |
| Hand gestures | [Skin segmentation and contour geometry](Code/ElHareketlerini_Algilama/El_Ha_Algilama.py) |
| Feature detection | [Haar cascade examples](Code/detection/) |
| OCR | [Plate localization and text extraction prototype](Code/Tesseract_read/Arac_plakaOkuma.py) |

The older scripts use local media paths and some require a camera or a separate Tesseract installation. Adapt paths and inputs before use. The doorway benchmark is self-contained and generates temporary clips locally.
