"""
Object Dimension Detector
=========================
Detects: Height, Width, and Hole dimensions of objects in images.

Algorithm (fast, low-cost):
  1. Grayscale → Gaussian blur → Canny edge detection
  2. findContours with RETR_TREE to capture holes (inner contours)
  3. minAreaRect gives rotated bounding box → width & height in pixels
  4. Reference object (coin / credit card / ruler) converts px → mm

Usage:
  python detector.py --image path/to/image.jpg --ref-width 85.6   # credit card mm
  python detector.py --webcam                                       # live camera
  python detector.py --demo                                         # runs on synthetic test image
"""

import cv2
import numpy as np
import argparse
import sys
import os
import math


# ─── calibration helpers ──────────────────────────────────────────────────────

def midpoint(ptA, ptB):
    return ((ptA[0] + ptB[0]) * 0.5, (ptA[1] + ptB[1]) * 0.5)


def pixel_distance(p1, p2):
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


def order_box_points(box):
    """Sort 4 box points: top-left, top-right, bottom-right, bottom-left."""
    pts = sorted(box, key=lambda p: p[1])          # sort by y
    top = sorted(pts[:2], key=lambda p: p[0])
    bot = sorted(pts[2:], key=lambda p: p[0])
    return np.array([top[0], top[1], bot[1], bot[0]], dtype="float32")


# ─── preprocessing ────────────────────────────────────────────────────────────

def preprocess(image):
    gray  = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur  = cv2.GaussianBlur(gray, (7, 7), 0)
    # Adaptive threshold works well on both light and dark backgrounds
    thresh = cv2.adaptiveThreshold(
        blur, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 4
    )
    # Clean up noise
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN,  kernel, iterations=1)
    return thresh


def canny_preprocess(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    # Auto Canny thresholds using Otsu
    _, otsu = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    low  = 0.5 * otsu.mean()
    high = 1.5 * otsu.mean()
    edges = cv2.Canny(blur, low, high)
    # dilate slightly to close gaps
    edges = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
    return edges


# ─── contour analysis ─────────────────────────────────────────────────────────

def find_objects_and_holes(binary_image, min_area=500):
    """
    Returns:
      objects : list of (contour, [child_contours])   -- outer objects + their holes
    Uses RETR_TREE so we know parent-child hierarchy (holes are children of objects).
    """
    cnts, hierarchy = cv2.findContours(
        binary_image, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
    )

    if hierarchy is None:
        return []

    # hierarchy shape: (1, N, 4)  → [next, prev, first_child, parent]
    hier = hierarchy[0]

    objects = []
    visited = set()

    for i, cnt in enumerate(cnts):
        if cv2.contourArea(cnt) < min_area:
            continue
        parent_idx = hier[i][3]
        # Top-level contours have parent == -1
        if parent_idx == -1:
            visited.add(i)
            # Gather direct children (holes)
            holes = []
            child_idx = hier[i][2]           # first child
            while child_idx != -1:
                child_cnt = cnts[child_idx]
                if cv2.contourArea(child_cnt) > min_area // 4:
                    holes.append(child_cnt)
                child_idx = hier[child_idx][0]  # next sibling
            objects.append((cnt, holes))

    return objects


def bounding_dims(contour):
    """Return (width_px, height_px, box_points) using minimum area rectangle."""
    rect  = cv2.minAreaRect(contour)
    box   = cv2.boxPoints(rect)
    box   = np.intp(box)
    w, h  = rect[1]
    if w < h:
        w, h = h, w          # ensure width >= height convention
    return w, h, box


def circle_dims(contour):
    """For roughly circular contours, return diameter."""
    (x, y), radius = cv2.minEnclosingCircle(contour)
    area  = cv2.contourArea(contour)
    circle_area = math.pi * radius ** 2
    circularity = area / circle_area if circle_area > 0 else 0
    return radius * 2, circularity   # diameter, circularity_ratio


# ─── calibration ──────────────────────────────────────────────────────────────

def compute_pixels_per_mm(ref_contour, ref_width_mm):
    """
    Given a reference object contour and its known real-world width,
    return pixels_per_mm.
    """
    w_px, h_px, _ = bounding_dims(ref_contour)
    longer_side_px = max(w_px, h_px)
    return longer_side_px / ref_width_mm


# ─── drawing helpers ──────────────────────────────────────────────────────────

COLORS = {
    "object": (0, 200, 0),
    "hole":   (0, 100, 255),
    "ref":    (255, 180, 0),
    "text":   (255, 255, 255),
    "bg":     (30, 30, 30),
}


def draw_dim_label(image, center, text, color=COLORS["text"], bg=COLORS["bg"]):
    cx, cy = int(center[0]), int(center[1])
    font   = cv2.FONT_HERSHEY_SIMPLEX
    scale  = 0.55
    thick  = 1
    (tw, th), _ = cv2.getTextSize(text, font, scale, thick)
    cv2.rectangle(image, (cx - 2, cy - th - 4), (cx + tw + 2, cy + 4), bg, -1)
    cv2.putText(image, text, (cx, cy), font, scale, color, thick, cv2.LINE_AA)


def draw_object(image, contour, holes, ppm, obj_idx):
    w_px, h_px, box = bounding_dims(contour)
    cv2.drawContours(image, [box], -1, COLORS["object"], 2)

    pts = order_box_points(box)
    tl, tr, br, bl = pts

    # width line (top edge)
    mid_top = midpoint(tl, tr)
    mid_bot = midpoint(bl, br)
    cv2.line(image, (int(tl[0]), int(tl[1])), (int(tr[0]), int(tr[1])), COLORS["object"], 1, cv2.LINE_AA)
    # height line (left edge)
    cv2.line(image, (int(tl[0]), int(tl[1])), (int(bl[0]), int(bl[1])), COLORS["object"], 1, cv2.LINE_AA)

    w_mm = w_px / ppm if ppm else None
    h_mm = h_px / ppm if ppm else None

    if w_mm:
        label = f"W:{w_mm:.1f}mm"
    else:
        label = f"W:{w_px:.0f}px"
    draw_dim_label(image, mid_top, label, COLORS["object"])

    if h_mm:
        label = f"H:{h_mm:.1f}mm"
    else:
        label = f"H:{h_px:.0f}px"

    mid_left = midpoint(tl, bl)
    draw_dim_label(image, mid_left, label, COLORS["object"])

    # ── holes ──
    for hi, hole_cnt in enumerate(holes):
        diam_px, circ = circle_dims(hole_cnt)
        if circ > 0.7:          # roughly circular → show as circle
            (hx, hy), r = cv2.minEnclosingCircle(hole_cnt)
            cv2.circle(image, (int(hx), int(hy)), int(r), COLORS["hole"], 2)
            diam_mm = (diam_px / ppm) if ppm else None
            label = f"Hole⌀:{diam_mm:.1f}mm" if diam_mm else f"Hole⌀:{diam_px:.0f}px"
            draw_dim_label(image, (hx + r + 5, hy), label, COLORS["hole"])
        else:                   # non-circular hole → bounding rect
            hw_px, hh_px, hbox = bounding_dims(hole_cnt)
            cv2.drawContours(image, [hbox], -1, COLORS["hole"], 2)
            M = cv2.moments(hole_cnt)
            if M["m00"] != 0:
                hcx = M["m10"] / M["m00"]
                hcy = M["m01"] / M["m00"]
            else:
                hcx, hcy = 0, 0
            if ppm:
                label = f"Hole {hw_px/ppm:.1f}x{hh_px/ppm:.1f}mm"
            else:
                label = f"Hole {hw_px:.0f}x{hh_px:.0f}px"
            draw_dim_label(image, (hcx, hcy), label, COLORS["hole"])

    return {"width_px": w_px, "height_px": h_px,
            "width_mm": w_mm, "height_mm": h_mm,
            "holes": len(holes)}


# ─── main pipeline ────────────────────────────────────────────────────────────

def detect_dimensions(image, ref_width_mm=None, ref_contour_idx=0):
    """
    image        : BGR numpy array
    ref_width_mm : real-world width of the LEFTMOST / smallest contour used as reference.
                   If None, dimensions are reported in pixels.
    """
    output = image.copy()

    # Try adaptive threshold first; fall back to Canny edges
    binary = preprocess(image)
    objects = find_objects_and_holes(binary, min_area=300)

    if len(objects) < 1:
        binary = canny_preprocess(image)
        objects = find_objects_and_holes(binary, min_area=300)

    if not objects:
        print("[WARN] No objects found. Try adjusting lighting or background contrast.")
        return output, []

    # Sort left-to-right (reference object usually placed on left)
    objects = sorted(objects, key=lambda o: cv2.boundingRect(o[0])[0])

    # Calibration
    ppm = None
    if ref_width_mm and len(objects) >= 1:
        ref_cnt = objects[ref_contour_idx][0]
        ppm = compute_pixels_per_mm(ref_cnt, ref_width_mm)
        # Mark reference object
        rw, rh, rbox = bounding_dims(ref_cnt)
        cv2.drawContours(output, [rbox], -1, COLORS["ref"], 2)
        draw_dim_label(output, (rbox[0][0], rbox[0][1] - 10),
                       f"REF {ref_width_mm}mm", COLORS["ref"])

    results = []
    for idx, (obj_cnt, holes) in enumerate(objects):
        if ref_width_mm and idx == ref_contour_idx:
            continue      # skip reference itself
        info = draw_object(output, obj_cnt, holes, ppm, idx)
        results.append(info)
        print(f"  Object {idx}: W={info['width_mm'] or info['width_px']:.1f}"
              f"{'mm' if info['width_mm'] else 'px'}  "
              f"H={info['height_mm'] or info['height_px']:.1f}"
              f"{'mm' if info['height_mm'] else 'px'}  "
              f"Holes={info['holes']}")

    # Legend
    h, w = output.shape[:2]
    legend_y = h - 60
    cv2.rectangle(output, (10, legend_y), (240, h - 10), COLORS["bg"], -1)
    cv2.putText(output, "GREEN = Object boundary", (15, legend_y + 18),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS["object"], 1)
    cv2.putText(output, "BLUE  = Hole", (15, legend_y + 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS["hole"], 1)
    if ref_width_mm:
        cv2.putText(output, "GOLD  = Reference", (15, legend_y + 54),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, COLORS["ref"], 1)

    return output, results


# ─── image capture ────────────────────────────────────────────────────────────

def capture_from_webcam(save_path="captured.jpg"):
    """Open webcam, press SPACE to capture, ESC to quit."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[ERROR] Cannot open webcam.")
        return None

    print("Webcam open — press SPACE to capture, ESC to cancel.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imshow("Webcam — SPACE to capture | ESC to quit", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == 32:            # SPACE
            cv2.imwrite(save_path, frame)
            print(f"  Captured → {save_path}")
            break
        elif key == 27:          # ESC
            frame = None
            break

    cap.release()
    cv2.destroyAllWindows()
    return save_path if os.path.exists(save_path) else None


# ─── entry point ──────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description="Object Dimension Detector")
    ap.add_argument("--image",     help="Path to input image")
    ap.add_argument("--webcam",    action="store_true", help="Capture from webcam")
    ap.add_argument("--demo",      action="store_true", help="Run on built-in demo image")
    ap.add_argument("--ref-width", type=float, default=None,
                    help="Real width (mm) of reference object (leftmost in image)")
    ap.add_argument("--output",    default="result.jpg", help="Output image path")
    ap.add_argument("--show",      action="store_true", default=True,
                    help="Show result window")
    args = ap.parse_args()

    img_path = None

    if args.demo:
        from generate_test_image import make_demo_image
        img_path = "demo_input.png"
        make_demo_image(img_path)
        args.ref_width = args.ref_width or 50.0   # demo reference is 50 mm wide
        print(f"[DEMO] Generated test image: {img_path}")

    elif args.webcam:
        img_path = capture_from_webcam("captured.jpg")
        if not img_path:
            print("No image captured.")
            sys.exit(1)

    elif args.image:
        img_path = args.image
    else:
        print("Specify --image <path>, --webcam, or --demo")
        ap.print_help()
        sys.exit(1)

    image = cv2.imread(img_path)
    if image is None:
        print(f"[ERROR] Cannot read image: {img_path}")
        sys.exit(1)

    # Resize large images for speed (keep aspect ratio)
    max_dim = 1200
    h, w = image.shape[:2]
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        image = cv2.resize(image, (int(w * scale), int(h * scale)))

    print(f"\nProcessing: {img_path}  ({image.shape[1]}x{image.shape[0]} px)")
    if args.ref_width:
        print(f"Reference object width: {args.ref_width} mm")
    else:
        print("No reference width given — reporting in pixels.")

    result, data = detect_dimensions(image, ref_width_mm=args.ref_width)

    cv2.imwrite(args.output, result)
    print(f"\nResult saved → {args.output}")

    if args.show:
        cv2.imshow("Dimension Detector — press any key to close", result)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
