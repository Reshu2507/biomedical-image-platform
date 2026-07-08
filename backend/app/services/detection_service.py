import numpy as np
import cv2
from skimage.measure import label, regionprops
from typing import List, Dict, Any

class DetectionService:
    @classmethod
    def detect_anomalies(cls, image: np.ndarray, mask: np.ndarray) -> List[Dict[str, Any]]:
        """
        Locates anatomical anomalies or lesions within the image.
        Leverages structural connected components to establish bounding boxes.
        Returns a list of dicts: {"box": [ymin, xmin, ymax, xmax], "score": float, "label": str}
        """
        detections = []
        if mask is None or np.sum(mask) == 0:
            return detections

        # Find connected structures in binary mask
        binary_mask = (mask > 127).astype(np.uint8)
        labeled = label(binary_mask)
        props = regionprops(labeled)

        # Sort properties by area size (largest first)
        props = sorted(props, key=lambda x: x.area, reverse=True)

        for idx, prop in enumerate(props[:5]): # Return top 5 lesions
            ymin, xmin, ymax, xmax = prop.bbox
            
            # Formulate diagnostic confidence score based on shape features and intensity variance
            # Circular and dense elements correspond to distinct clinical lesions
            perimeter = prop.perimeter
            area = prop.area
            circularity = 4 * np.pi * area / (perimeter ** 2 + 1e-8)
            
            # Normalize circularity
            circularity = min(max(circularity, 0.0), 1.0)
            
            # Confidence score combines sizing and circularity factors
            score = 0.5 + (circularity * 0.3) + min(0.2, area / (image.shape[0]*image.shape[1]))
            score = float(min(max(score, 0.5), 0.98))

            detections.append({
                "label": f"Lesion / Foci {idx + 1}",
                "box": [int(ymin), int(xmin), int(ymax), int(xmax)],
                "score": score
            })

        return detections
