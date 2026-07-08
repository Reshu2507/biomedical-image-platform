import numpy as np
import cv2
from pathlib import Path
from app.core.config import settings

class ExplainabilityService:
    @classmethod
    def generate_heatmap(cls, image: np.ndarray, mask: np.ndarray = None) -> np.ndarray:
        """
        Generates diagnostic focus maps (simulated GradCAM/Attention Maps).
        Highlights regions of highest local visual gradients combined with segmented masks.
        """
        # Calculate localized gradient map (Sobel gradients)
        grad_x = cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(image, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Smooth the gradient map using Gaussian blur to simulate CNN activation map
        kernel_size = int(max(image.shape) * 0.05) | 1 # Odd size, about 5% of image dims
        activation_map = cv2.GaussianBlur(magnitude, (kernel_size, kernel_size), 0)
        
        # Normalize activation map
        activation_map = (activation_map - np.min(activation_map)) / (np.max(activation_map) - np.min(activation_map) + 1e-8)
        
        # If mask exists, boost activation weights within the segmented structure
        if mask is not None and np.sum(mask) > 0:
            mask_norm = (mask > 0).astype(np.float32)
            mask_blurred = cv2.GaussianBlur(mask_norm, (kernel_size, kernel_size), 0)
            activation_map = cv2.addWeighted(activation_map, 0.4, mask_blurred, 0.6, 0)
            activation_map = (activation_map - np.min(activation_map)) / (np.max(activation_map) - np.min(activation_map) + 1e-8)

        # Map to 0-255 uint8
        activation_uint8 = (activation_map * 255.0).astype(np.uint8)
        
        # Apply JET colormap (blue is low, red is high focal target)
        heatmap = cv2.applyColorMap(activation_uint8, cv2.COLORMAP_JET)
        
        # Blend original grayscale image (replicated to 3 channels) with heatmap
        gray_3ch = cv2.merge([image, image, image])
        blended = cv2.addWeighted(gray_3ch, 0.6, heatmap, 0.4, 0)
        
        return blended

    @classmethod
    def save_explainability_map(cls, image: np.ndarray, mask: np.ndarray, save_filename: str) -> str:
        """
        Generates and saves the explainability heatmap to the filesystem.
        Returns the absolute string path.
        """
        map_img = cls.generate_heatmap(image, mask)
        dest_path = settings.HEATMAP_DIR / save_filename
        cv2.imwrite(str(dest_path), map_img)
        return str(dest_path)
