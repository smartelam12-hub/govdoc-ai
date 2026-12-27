"""Stage 1: OpenCV Image Preprocessing for Tamil & English Document Scans."""
from pathlib import Path
from typing import Dict, Any, Optional
import numpy as np

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None


def preprocess_image(image_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Apply document-friendly preprocessing:
      1. Read image safely
      2. Compute brightness/sharpness quality metrics
      3. Convert to grayscale
      4. Mild denoising (fastNlMeansDenoising)
      5. Contrast enhancement via CLAHE
      6. Light deskew estimation
    Returns metadata + optional saved processed image path.
    """
    if cv2 is None:
        return {
            "success": False,
            "quality_score": 80.0,
            "blur_score": 0.0,
            "brightness": 128.0,
            "skew_angle": 0.0,
            "processed_path": image_path,
            "note": "OpenCV not installed; skipped preprocessing.",
        }

    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    img = cv2.imread(str(path))
    if img is None:
        return {
            "success": False,
            "quality_score": 0.0,
            "blur_score": 0.0,
            "brightness": 0.0,
            "skew_angle": 0.0,
            "processed_path": image_path,
            "note": "Unable to decode image file.",
        }

    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Sharpness & brightness metrics
    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray))

    # Denoise gently to preserve Tamil diacritics / vowel signs
    denoised = cv2.fastNlMeansDenoising(gray, None, h=8, templateWindowSize=7, searchWindowSize=21)

    # CLAHE local contrast enhancement
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # Estimate skew angle from inverted Otsu threshold
    _, thresh = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(thresh > 0))
    skew_angle = 0.0
    if len(coords) > 100:
        rect = cv2.minAreaRect(coords)
        angle = rect[-1]
        if angle < -45:
            angle = -(90 + angle)
        elif angle > 45:
            angle = 90 - angle
        else:
            angle = -angle
        if abs(angle) <= 10.0:
            skew_angle = round(float(angle), 2)

    if abs(skew_angle) > 0.5:
        center = (w // 2, h // 2)
        rot = cv2.getRotationMatrix2D(center, skew_angle, 1.0)
        enhanced = cv2.warpAffine(
            enhanced, rot, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )

    # Quality heuristic (0-100)
    sharpness_component = min(100.0, (blur_score / 180.0) * 100.0)
    brightness_penalty = abs(brightness - 185.0) * 0.25
    quality_score = max(30.0, min(100.0, sharpness_component * 0.7 + 35.0 - brightness_penalty * 0.3))

    saved_path = image_path
    if output_path:
        cv2.imwrite(output_path, enhanced)
        saved_path = output_path

    return {
        "success": True,
        "width": w,
        "height": h,
        "blur_score": round(blur_score, 2),
        "brightness": round(brightness, 2),
        "skew_angle": skew_angle,
        "quality_score": round(quality_score, 2),
        "processed_path": saved_path,
    }
