# Object Dimension Detector — Setup & Run Guide

## What it detects
- **Width** of each object (mm or px)
- **Height** of each object (mm or px)
- **Hole dimensions** — circular holes show diameter; rectangular holes show W×H

## Algorithm (fast, no paid API)
```
Image → Grayscale → GaussianBlur → AdaptiveThreshold → findContours(RETR_TREE)
       → minAreaRect (width/height) + minEnclosingCircle (holes) → annotate
```
Cost: **zero** — pure OpenCV, runs on CPU, no GPU needed.

---

## Step 1: Create Conda environment (one time)

Open **Anaconda Prompt** and run:
```
cd "C:\Users\divya\Python Bot\dimension_detector"
conda env create -f environment.yml
```
Or just double-click **`setup.bat`**.

---

## Step 2: Run the demo (no camera needed)

```
conda activate dim-detect
cd "C:\Users\divya\Python Bot\dimension_detector"
python test_headless.py
```

Or double-click **`run_demo.bat`**.

**What happens:**
1. `generate_test_image.py` draws a synthetic part (metal plate + L-bracket + holes)
2. `detector.py` detects all objects and holes
3. Annotated image saved as `result_demo.jpg`

---

## Step 3: Use your own image

```
conda activate dim-detect
python detector.py --image "C:\path\to\your_photo.jpg" --ref-width 85.6 --output result.jpg
```

**`--ref-width`** = real-world width (mm) of the **leftmost** object in your image (your calibration reference).
Common references:
| Object | Width (mm) |
|--------|-----------|
| Credit card | 85.6 |
| A4 paper (landscape) | 297 |
| 1 Euro coin | 23.25 |
| US quarter | 24.26 |

---

## Step 4: Use webcam (live capture)

Double-click **`run_webcam.bat`**, or:
```
conda activate dim-detect
python detector.py --webcam --ref-width 85.6
```
- Webcam opens → press **SPACE** to capture → results appear instantly.

---

## Tips for best accuracy
1. **Flat, even lighting** — avoid harsh shadows.
2. **High contrast background** — white/grey mat under dark objects works best.
3. **Camera perpendicular** — shoot straight down (top view) to avoid perspective distortion.
4. **Reference object same plane** — place the reference flat next to the object, not tilted.

---

## Output example

```
Processing: demo_input.png  (1200x800 px)
Reference object width: 50.0 mm

  Object 1: W=100.2mm  H=60.1mm  Holes=3
  Object 2: W=35.4mm   H=60.0mm  Holes=2

Result saved → result_demo.jpg
```
