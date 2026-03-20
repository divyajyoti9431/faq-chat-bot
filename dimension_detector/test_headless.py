"""
Headless test — runs full pipeline and prints results.
No window opened. Output saved to result_demo.jpg.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from generate_test_image import make_demo_image
from detector import detect_dimensions
import cv2

def run():
    img_path = "demo_input.png"
    make_demo_image(img_path, scale=5)

    image = cv2.imread(img_path)
    assert image is not None, "Failed to load demo image"

    print("\n=== Running dimension detection (ref = 50 mm) ===")
    result, objects = detect_dimensions(image, ref_width_mm=50.0)

    cv2.imwrite("result_demo.jpg", result)
    print(f"\nAnnotated result saved → result_demo.jpg")
    print(f"Objects detected: {len(objects)}")

    for i, obj in enumerate(objects):
        print(f"\n  Object {i+1}:")
        print(f"    Width  = {obj['width_mm']:.1f} mm" if obj['width_mm'] else f"    Width  = {obj['width_px']:.0f} px")
        print(f"    Height = {obj['height_mm']:.1f} mm" if obj['height_mm'] else f"    Height = {obj['height_px']:.0f} px")
        print(f"    Holes  = {obj['holes']}")

    print("\n[PASS] Test completed successfully.")

if __name__ == "__main__":
    run()
