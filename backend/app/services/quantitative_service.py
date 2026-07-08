import numpy as np
from skimage.measure import label, regionprops
from typing import Dict, Any

class QuantitativeService:
    @classmethod
    def compute_metrics(
        cls, image: np.ndarray, mask: np.ndarray, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Performs structural quantitative analysis on segmented masks.
        Utilizes pixel spacing metadata (if available from DICOM/NIfTI) to output physical SI units.
        """
        metrics = {
            "object_count": 0,
            "density_percent": 0.0,
            "total_area_pixels": 0.0,
            "total_area_mm2": 0.0,
            "objects": []
        }

        if mask is None or np.sum(mask) == 0:
            return metrics

        # Binary labels
        binary_mask = (mask > 127).astype(np.uint8)
        labeled = label(binary_mask)
        props = regionprops(labeled)

        metrics["object_count"] = len(props)
        metrics["total_area_pixels"] = float(np.sum(binary_mask))
        metrics["density_percent"] = float((np.sum(binary_mask) / (image.size)) * 100.0)

        # Retrieve pixel spacing to map physical area (e.g. from DICOM)
        pixel_spacing = metadata.get("pixel_spacing", [1.0, 1.0])
        px_w, px_h = pixel_spacing[0], pixel_spacing[1]
        pixel_area_mm2 = px_w * px_h
        metrics["total_area_mm2"] = float(metrics["total_area_pixels"] * pixel_area_mm2)

        # Get metrics for individual objects (up to top 10 largest)
        sorted_props = sorted(props, key=lambda x: x.area, reverse=True)
        for idx, prop in enumerate(sorted_props[:10]):
            area_px = prop.area
            perimeter_px = prop.perimeter
            centroid = [float(c) for c in prop.centroid]
            
            # Map intensity values inside this single object
            coords = prop.coords
            obj_intensities = image[coords[:, 0], coords[:, 1]]
            mean_intensity = float(np.mean(obj_intensities))
            std_intensity = float(np.std(obj_intensities))

            metrics["objects"].append({
                "id": idx + 1,
                "area_pixels": float(area_px),
                "area_mm2": float(area_px * pixel_area_mm2),
                "perimeter_pixels": float(perimeter_px),
                "perimeter_mm": float(perimeter_px * (px_w + px_h) / 2.0),
                "centroid": centroid,
                "mean_intensity": mean_intensity,
                "std_intensity": std_intensity,
                "circularity": float(4 * np.pi * area_px / (perimeter_px ** 2 + 1e-8))
            })

        return metrics
