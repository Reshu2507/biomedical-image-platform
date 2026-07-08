import pytest
import numpy as np
import cv2
from pathlib import Path
from app.services.cv_service import ComputerVisionService
from app.core.config import settings

@pytest.fixture
def mock_png_image():
    """
    Creates a temporary valid PNG image on disk for tests.
    """
    img_path = settings.STORAGE_DIR / "test_mri_slice.png"
    img = np.zeros((256, 256), dtype=np.uint8)
    cv2.circle(img, (128, 128), 50, 200, -1)
    cv2.imwrite(str(img_path), img)
    yield str(img_path)
    if img_path.exists():
        img_path.unlink()

def test_image_validation_valid(mock_png_image):
    is_valid, err_msg, dims = ComputerVisionService.validate_image(mock_png_image)
    assert is_valid is True
    assert err_msg is None
    assert dims == (256, 256)

def test_image_validation_invalid():
    is_valid, err_msg, dims = ComputerVisionService.validate_image("nonexistent_scan.dcm")
    assert is_valid is False
    assert "File does not exist" in err_msg

def test_metadata_extraction(mock_png_image):
    meta = ComputerVisionService.extract_metadata(mock_png_image)
    assert meta["width"] == 256
    assert meta["height"] == 256
    assert meta["extension"] == ".png"

def test_image_preprocessing():
    # Construct a test matrix
    img = np.ones((100, 100), dtype=np.uint8) * 100
    # Apply CLAHE and Denoise steps
    processed = ComputerVisionService.preprocess_image(img, ["clahe", "denoise"])
    assert processed.shape == (100, 100)
    assert processed.dtype == np.uint8
