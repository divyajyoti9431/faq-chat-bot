"""
Generates a synthetic test image that mimics a real manufacturing part photo:
  - White background
  - A reference square (50×50 mm at 5 px/mm = 250×250 px)
  - A rectangular metal plate with 3 drilled holes
  - An L-shaped bracket with 2 holes
All drawn with slight noise/shading to simulate a real photo.
"""

import cv2
import numpy as np


def make_demo_image(output_path="demo_input.png", scale=5):
    """
    scale = pixels per mm. Default 5 → 1 mm = 5 px.
    Canvas represents ~240 mm × 160 mm workspace.
    """
    W, H = int(240 * scale), int(160 * scale)   # 1200 × 800
    img = np.ones((H, W, 3), dtype=np.uint8) * 245   # near-white background

    rng = np.random.default_rng(42)

    def noise(base, sigma=8):
        """Add Gaussian noise to a colour tuple."""
        n = rng.normal(0, sigma, 3).astype(int)
        return tuple(int(np.clip(base[i] + n[i], 0, 255)) for i in range(3))

    def mm(v):
        return int(v * scale)

    # ── 1. Reference square  (50 mm × 50 mm, leftmost) ───────────────────────
    ref_x, ref_y = mm(10), mm(55)
    ref_w, ref_h = mm(50), mm(50)
    cv2.rectangle(img,
                  (ref_x, ref_y), (ref_x + ref_w, ref_y + ref_h),
                  noise((160, 160, 160)), -1)
    cv2.rectangle(img,
                  (ref_x, ref_y), (ref_x + ref_w, ref_y + ref_h),
                  (80, 80, 80), 2)
    cv2.putText(img, "REF 50mm", (ref_x + 5, ref_y + ref_h // 2),
                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (60, 60, 60), 1)

    # ── 2. Rectangular metal plate  (100 mm × 60 mm) ─────────────────────────
    p_x, p_y = mm(80), mm(50)
    p_w, p_h = mm(100), mm(60)
    # plate body
    pts_plate = np.array([[p_x, p_y], [p_x + p_w, p_y],
                           [p_x + p_w, p_y + p_h], [p_x, p_y + p_h]], np.int32)
    cv2.fillPoly(img, [pts_plate], noise((100, 130, 180), 6))
    cv2.polylines(img, [pts_plate], True, (50, 70, 110), 2)

    # 3 circular holes on the plate
    hole_radius = mm(7)
    hole_y      = p_y + p_h // 2
    for hx in [p_x + mm(15), p_x + mm(50), p_x + mm(85)]:
        cv2.circle(img, (hx, hole_y), hole_radius, (230, 230, 230), -1)
        cv2.circle(img, (hx, hole_y), hole_radius, (80, 80, 80), 2)

    # ── 3. L-shaped bracket  (rough polygon) ─────────────────────────────────
    bx, by = mm(195), mm(40)
    # L = outer rect minus top-right quad
    l_pts = np.array([
        [bx,          by],
        [bx + mm(35), by],
        [bx + mm(35), by + mm(20)],
        [bx + mm(20), by + mm(20)],
        [bx + mm(20), by + mm(60)],
        [bx,          by + mm(60)],
    ], np.int32)
    cv2.fillPoly(img, [l_pts], noise((80, 160, 100), 6))
    cv2.polylines(img, [l_pts], True, (30, 90, 50), 2)

    # 2 rectangular holes in the L-bracket
    for (hx, hy, hw, hh) in [
        (bx + mm(5),  by + mm(35), mm(10), mm(15)),
        (bx + mm(5),  by + mm(8),  mm(8),  mm(8)),
    ]:
        cv2.rectangle(img, (hx, hy), (hx + hw, hy + hh), (230, 230, 230), -1)
        cv2.rectangle(img, (hx, hy), (hx + hw, hy + hh), (30, 90, 50), 1)

    # ── slight overall blur to simulate camera focus ──────────────────────────
    img = cv2.GaussianBlur(img, (3, 3), 0)

    cv2.imwrite(output_path, img)
    print(f"Demo image saved → {output_path}  ({W}×{H} px | scale {scale} px/mm)")
    return output_path


if __name__ == "__main__":
    make_demo_image("demo_input.png")
