import numpy as np
import cv2
from scipy.stats import skew, kurtosis
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern
from skimage.measure import label, regionprops
from typing import Dict, Any

class FeatureExtractor:
    @classmethod
    def extract_features(cls, image: np.ndarray, mask: np.ndarray = None) -> Dict[str, Any]:
        """
        Extracts multi-modal statistical, texture, shape, intensity, and Haralick features.
        """
        features = {}
        
        # 1. Statistical and Intensity Features
        intensity_vals = image[mask > 0] if mask is not None and np.sum(mask) > 0 else image.flatten()
        
        features["intensity"] = {
            "mean": float(np.mean(intensity_vals)),
            "std_dev": float(np.std(intensity_vals)),
            "min": float(np.min(intensity_vals)),
            "max": float(np.max(intensity_vals)),
            "median": float(np.median(intensity_vals)),
            "skewness": float(skew(intensity_vals)),
            "kurtosis": float(kurtosis(intensity_vals)),
            "entropy": float(-np.sum((np.histogram(intensity_vals, bins=256, density=True)[0] + 1e-8) * 
                                    np.log2(np.histogram(intensity_vals, bins=256, density=True)[0] + 1e-8)))
        }

        # 2. Shape and Morphological Features (only if mask is present and contains labels)
        features["morphology"] = {
            "area_pixels": 0.0,
            "perimeter_pixels": 0.0,
            "circularity": 0.0,
            "eccentricity": 0.0,
            "solidity": 0.0,
            "aspect_ratio": 0.0,
            "major_axis_length": 0.0,
            "minor_axis_length": 0.0
        }
        
        if mask is not None and np.sum(mask) > 0:
            labeled = label(mask > 127)
            props = regionprops(labeled)
            if len(props) > 0:
                # Get the largest connected component
                largest = max(props, key=lambda x: x.area)
                features["morphology"] = {
                    "area_pixels": float(largest.area),
                    "perimeter_pixels": float(largest.perimeter),
                    "circularity": float(4 * np.pi * largest.area / (largest.perimeter ** 2 + 1e-8)),
                    "eccentricity": float(largest.eccentricity),
                    "solidity": float(largest.solidity),
                    "aspect_ratio": float(largest.bbox[3] - largest.bbox[1]) / (largest.bbox[2] - largest.bbox[0] + 1e-8),
                    "major_axis_length": float(largest.major_axis_length),
                    "minor_axis_length": float(largest.minor_axis_length)
                }

        # 3. Haralick (GLCM) Texture Features
        # Compute GLCM over 4 directions [0, 45, 90, 135]
        glcm = graycomatrix(image, distances=[1], angles=[0, np.pi/4, np.pi/2, 3*np.pi/4], levels=256, symmetric=True, normed=True)
        
        features["texture_glcm"] = {
            "contrast": float(np.mean(graycoprops(glcm, "contrast"))),
            "correlation": float(np.mean(graycoprops(glcm, "correlation"))),
            "energy": float(np.mean(graycoprops(glcm, "energy"))),
            "homogeneity": float(np.mean(graycoprops(glcm, "homogeneity"))),
            "dissimilarity": float(np.mean(graycoprops(glcm, "dissimilarity"))),
            "ASM": float(np.mean(graycoprops(glcm, "ASM")))
        }

        # 4. Local Binary Patterns (LBP)
        # Parameters for LBP (uniform LBP descriptor)
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(image, n_points, radius, method="uniform")
        
        # Calculate histogram of LBP
        n_bins = int(lbp.max() + 1)
        hist, _ = np.histogram(lbp, bins=n_bins, range=(0, n_bins), density=True)
        
        features["texture_lbp"] = {
            "histogram": hist.tolist(),
            "uniformity": float(np.sum(hist ** 2))
        }

        return features
