## Vision Engine

Real‑time macOS overlay that watches a browser‑based card game, detects the cards in your hand using a YOLO model, and renders a clean 52‑card HUD strip with designed artwork on top of the screen.

### Features

- **Real‑time overlay**: Transparent, click‑through PyQt window that sits on top of any game window on macOS.
- **Card detection**: YOLO model (`models/playingCards.pt`) runs on a cropped region of the screen.
- **Stable HUD hand**: Detected cards are smoothed over time and displayed as a centered strip using a full 52‑card SVG deck.
- **Optional turn OCR**: Optional region where on‑screen text like “your turn” is read via OCR to show a “YOUR TURN!” banner.
- **Debug mode**: Confidence boxes and labels can be toggled from the launcher.

### Project structure

- `app_launcher.py` – Small PyQt launcher window (`Start`, `Redraw Hand`, `Redraw OCR`, `Show Confidence`, `Quit`).
- `vision_engine.py` – Loads the YOLO model, captures the macOS screen, and runs card detection (including tiling + NMS).
- `overlay_window.py` – Full‑screen transparent overlay window, region selection, background inference threads, OCR loop, and painting.
- `hand_hud.py` – Smoothes card presence over time and paints the HUD card strip.
- `card_assets.py` – Maps detected labels (e.g. `3S`) to SVG assets and renders them into pixmaps.
- `config.py` – Tunable detection / post‑processing / rendering / OCR parameters and asset paths.
- `turn_ocr.py` – Lightweight OCR helper used to decide when it is “your turn”.

### Setup

1. **Requirements**
   - macOS (uses Quartz APIs and Cocoa window flags).
   - Python 3.10+.
   - A GPU is not required but speeds up YOLO.

2. **Install dependencies**

```bash
cd "/Users/macos/Desktop/Projects/vision_engine 2"
pip install -r requirements.txt
```

3. **Model and card assets**

- This repository does **not** include the YOLO weights file due to size/licensing.
- Download `playingCards.pt` from [Google Drive](https://drive.google.com/file/d/1legDICApW9fu81j77ItmglCI1xQ88QWD/view?usp=sharing).
- Place the downloaded file at `models/playingCards.pt` (path can be changed in `config.py` via `CARD_MODEL_PATH`).
- The 52‑card artwork is configured via `CARDS_DIR` in `config.py`.  
  This repo is set up to use a project‑local folder: `assets/` (SVG files from an open‑source 52‑card deck).

### Running the app

```bash
cd "/Users/macos/Desktop/Projects/vision_engine 2"
python3 app_launcher.py
```

Workflow:

1. A small window titled **Vision Engine** appears.
2. Click **Start** and draw a rectangle around your in‑game hand when prompted.
3. The transparent overlay appears, and the detected cards show as a HUD strip.
4. (Optional) Click **Redraw OCR** to select a text region such as “Your turn” – a banner appears whenever OCR detects those phrases.
5. Toggle **Show Confidence** to see raw detections and scores for debugging.

### Configuration notes

- All tunable parameters (thresholds, tiling, consensus window, card asset path, OCR frequency, etc.) live in `config.py`.
- For different games or resolutions, you typically adjust:
  - `CONFIDENCE_THRESHOLD`, `IOU_NMS_THRESHOLD`
  - `MIN_BOX_*` and `MAX_BOX_*` fractions
  - `CONSENSUS_WINDOW`, `CONSENSUS_MIN_HITS`
  - `CARDS_DIR` if you want to plug in another 52‑card asset set.

### Accuracy and limitations

Detection quality depends on how similar the game visuals are to the training data of `models/playingCards.pt`.  
For best results, fine‑tune the model on screenshots of the specific site or game where this overlay will be used.
