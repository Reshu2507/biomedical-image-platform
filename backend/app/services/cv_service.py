import os
import numpy as np
import cv2
from PIL import Image as PILImage
import pydicom
import nibabel as nib
from typing import Dict, Any, Tuple, Optional
from pathlib import Path

class ComputerVisionService:
    @staticmethod
    def validate_image(file_path: str) -> Tuple[bool, Optional[str], Optional[Tuple[int, int]]]:
        """
        Validates whether file exists, verifies formatting, dimensions, and detects corruption.
        Returns (is_valid, error_message, (width, height)).
        """
        path = Path(file_path)
        if not path.exists():
            return False, "File does not exist", None

        ext = path.suffix.lower()
        if ext not in [".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".dcm", ".nii", ".nii.gz"]:
            return False, f"Unsupported file extension: {ext}", None

        # Check for medical images
        if ext == ".dcm":
            try:
                ds = pydicom.dcmread(file_path, stop_before_pixels=True)
                # Ensure it has rows and columns
                rows = getattr(ds, "Rows", 0)
                cols = getattr(ds, "Columns", 0)
                if rows <= 0 or cols <= 0:
                    return False, "DICOM file has invalid dimensions", None
                return True, None, (cols, rows)
            except Exception as e:
                return False, f"Corrupted DICOM file: {str(e)}", None

        elif ext in [".nii", ".gz"]:
            if ext == ".gz" and not file_path.endswith(".nii.gz"):
                return False, "Invalid compressed file format", None
            try:
                img = nib.load(file_path)
                shape = img.shape
                if len(shape) < 2:
                    return False, "NIfTI file has insufficient dimensions", None
                # NIfTI dimensions (x, y, z, ...)
                return True, None, (shape[0], shape[1])
            except Exception as e:
                return False, f"Corrupted NIfTI file: {str(e)}", None

        # Standard images
        else:
            try:
                with PILImage.open(file_path) as img:
                    img.verify() # Verify file integrity
                # Re-open to get dimensions since verify() closes file descriptor
                with PILImage.open(file_path) as img:
                    return True, None, img.size
            except Exception as e:
                return False, f"Corrupted or invalid image file: {str(e)}", None

    @staticmethod
    def extract_metadata(file_path: str) -> Dict[str, Any]:
        """
        Extracts medical imaging parameters (DICOM headers, NIfTI affines) or standard file parameters.
        """
        path = Path(file_path)
        ext = path.suffix.lower()
        metadata = {
            "file_size_bytes": path.stat().st_size,
            "extension": ext,
            "modality": "Microscopy" # Default
        }

        if ext == ".dcm":
            try:
                ds = pydicom.dcmread(file_path)
                metadata["modality"] = getattr(ds, "Modality", "Unknown")
                metadata["patient_id"] = str(getattr(ds, "PatientID", "ANON_PATIENT"))
                metadata["patient_sex"] = str(getattr(ds, "PatientSex", "U"))
                metadata["patient_age"] = str(getattr(ds, "PatientAge", "U"))
                metadata["study_description"] = str(getattr(ds, "StudyDescription", "Routine Study"))
                metadata["body_part_examined"] = str(getattr(ds, "BodyPartExamined", "Unknown"))
                metadata["pixel_spacing"] = [float(x) for x in getattr(ds, "PixelSpacing", [1.0, 1.0])]
                metadata["slice_thickness"] = float(getattr(ds, "SliceThickness", 1.0))
                metadata["rows"] = int(getattr(ds, "Rows", 0))
                metadata["columns"] = int(getattr(ds, "Columns", 0))
            except Exception as e:
                metadata["error"] = f"Failed to extract DICOM metadata: {str(e)}"
        
        elif ext in [".nii", ".gz"] or file_path.endswith(".nii.gz"):
            try:
                img = nib.load(file_path)
                hdr = img.header
                metadata["modality"] = "MRI/CT" # Typical NIfTI
                metadata["dimensions"] = list(img.shape)
                metadata["data_type"] = str(hdr.get_data_dtype())
                metadata["voxel_sizes"] = [float(x) for x in hdr.get_zooms()]
                # Extract first 4x4 matrix mapping coordinates to scanner physical space
                metadata["affine"] = img.affine.tolist()
            except Exception as e:
                metadata["error"] = f"Failed to extract NIfTI metadata: {str(e)}"
        
        else:
            # Standard formats
            try:
                with PILImage.open(file_path) as img:
                    metadata["width"] = img.width
                    metadata["height"] = img.height
                    metadata["color_mode"] = img.mode
                    # Try to guess modality based on parent folder or standard defaults
                    if "xray" in file_path.lower():
                        metadata["modality"] = "X-Ray"
                    elif "mri" in file_path.lower():
                        metadata["modality"] = "MRI"
                    elif "ct" in file_path.lower():
                        metadata["modality"] = "CT"
                    elif "pet" in file_path.lower():
                        metadata["modality"] = "PET"
            except Exception as e:
                metadata["error"] = f"Failed to extract standard metadata: {str(e)}"

        return metadata

    @classmethod
    def load_image_to_numpy(cls, file_path: str) -> np.ndarray:
        """
        Loads any supported image format (including 16-bit DICOM and 3D NIfTI slices) to a 2D float32 grayscale image.
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext == ".dcm":
            ds = pydicom.dcmread(file_path)
            arr = ds.pixel_array.astype(np.float32)
            # Normalize to 0-255 range
            arr = (arr - np.min(arr)) / (np.max(arr) - np.min(arr) + 1e-8) * 255.0
            return arr.astype(np.uint8)

        elif ext in [".nii", ".gz"] or file_path.endswith(".nii.gz"):
            img = nib.load(file_path)
            arr = img.get_fdata()
            # If 3D volume, slice out the middle plane along the Z-axis
            if len(arr.shape) == 3:
                mid = arr.shape[2] // 2
                arr = arr[:, :, mid]
            elif len(arr.shape) > 3:
                arr = arr[:, :, arr.shape[2] // 2, 0]
            arr = arr.astype(np.float32)
            arr = (arr - np.min(arr)) / (np.max(arr) - np.min(arr) + 1e-8) * 255.0
            # NIfTI is often transposed relative to standard array rows/cols
            return np.rot90(arr.astype(np.uint8))

        else:
            # Standard formats loaded in grayscale
            arr = cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)
            if arr is None:
                raise ValueError("Could not read image file via OpenCV")
            return arr

    @classmethod
    def preprocess_image(cls, image: np.ndarray, methods: list[str]) -> np.ndarray:
        """
        Pipeline processing applying OpenCV filters: CLAHE, Bilateral Denoise, Histogram Equalization,
        Gamma, Sharpening, Edge enhancement.
        """
        out = image.copy()
        for method in methods:
            m = method.lower()
            if m == "clahe":
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                out = clahe.apply(out)
            elif m == "equalize":
                out = cv2.equalizeHist(out)
            elif m == "denoise":
                # Bilateral filter preserves sharp anatomical edges
                out = cv2.bilateralFilter(out, d=9, sigmaColor=75, sigmaSpace=75)
            elif m == "sharpen":
                # High-pass convolution kernel
                kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
                out = cv2.filter2D(out, -1, kernel)
            elif m == "gamma":
                # Gamma correction (default gamma = 1.5 for contrast stretch in dark spaces)
                gamma = 1.5
                inv_gamma = 1.0 / gamma
                table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
                out = cv2.LUT(out, table)
            elif m == "edges":
                # Sobel edge highlighting blended back with original image
                sobelx = cv2.Sobel(out, cv2.CV_64F, 1, 0, ksize=3)
                sobely = cv2.Sobel(out, cv2.CV_64F, 0, 1, ksize=3)
                magnitude = np.sqrt(sobelx**2 + sobely**2)
                magnitude = (magnitude / (np.max(magnitude) + 1e-8) * 255.0).astype(np.uint8)
                out = cv2.addWeighted(out, 0.7, magnitude, 0.3, 0)
        return out
