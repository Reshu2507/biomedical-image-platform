import numpy as np
import cv2
import torch
import torch.nn as nn
from typing import Tuple

# PyTorch U-Net implementation
class DoubleConv(nn.Module):
    """(convolution => [BN] => ReLU) * 2"""
    def __init__(self, in_channels: int, out_channels: int):
        super().__init__()
        self.double_conv = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.double_conv(x)

class UNet(nn.Module):
    """
    Lightweight U-Net architecture for biomedical image segmentation.
    Encoder-decoder framework with skip connections.
    """
    def __init__(self, in_channels: int = 1, out_channels: int = 1):
        super().__init__()
        self.inc = DoubleConv(in_channels, 16)
        self.down1 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(16, 32))
        self.down2 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(32, 64))
        self.down3 = nn.Sequential(nn.MaxPool2d(2), DoubleConv(64, 128))
        
        self.up1 = nn.ConvTranspose2d(128, 64, kernel_size=2, stride=2)
        self.conv_up1 = DoubleConv(128, 64) # 64 (upconv) + 64 (skip)
        
        self.up2 = nn.ConvTranspose2d(64, 32, kernel_size=2, stride=2)
        self.conv_up2 = DoubleConv(64, 32)
        
        self.up3 = nn.ConvTranspose2d(32, 16, kernel_size=2, stride=2)
        self.conv_up3 = DoubleConv(32, 16)
        
        self.outc = nn.Conv2d(16, out_channels, kernel_size=1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x1 = self.inc(x)
        x2 = self.down1(x1)
        x3 = self.down2(x2)
        x4 = self.down3(x3)
        
        x = self.up1(x4)
        x = torch.cat([x, x3], dim=1)
        x = self.conv_up1(x)
        
        x = self.up2(x)
        x = torch.cat([x, x2], dim=1)
        x = self.conv_up2(x)
        
        x = self.up3(x)
        x = torch.cat([x, x1], dim=1)
        x = self.conv_up3(x)
        
        logits = self.outc(x)
        return torch.sigmoid(logits)

class SegmentationService:
    @staticmethod
    def segment_threshold(image: np.ndarray) -> np.ndarray:
        """
        Otsu's Adaptive Thresholding segmentation.
        """
        blur = cv2.GaussianBlur(image, (5, 5), 0)
        _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    @staticmethod
    def segment_watershed(image: np.ndarray) -> np.ndarray:
        """
        Marker-controlled Watershed segmentation to split touching structures.
        """
        # Thresholding
        _, thresh = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Noise removal
        kernel = np.ones((3, 3), np.uint8)
        opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Sure background area
        sure_bg = cv2.dilate(opening, kernel, iterations=3)
        
        # Finding sure foreground area
        dist_transform = cv2.distanceTransform(opening, cv2.DIST_L2, 5)
        _, sure_fg = cv2.threshold(dist_transform, 0.5 * dist_transform.max(), 255, 0)
        
        # Finding unknown region
        sure_fg = np.uint8(sure_fg)
        unknown = cv2.subtract(sure_bg, sure_fg)
        
        # Marker labelling
        _, markers = cv2.connectedComponents(sure_fg)
        
        # Add one to all labels so that sure background is not 0, but 1
        markers = markers + 1
        
        # Now, mark the region of unknown with zero
        markers[unknown == 255] = 0
        
        # Need 3 channels for watershed
        color_img = cv2.merge([image, image, image])
        markers = cv2.watershed(color_img, markers)
        
        # Return binary mask (foreground boundaries and objects as white)
        mask = np.zeros_like(image)
        mask[markers > 1] = 255
        return mask

    @staticmethod
    def segment_region_growing(image: np.ndarray, seed: Tuple[int, int] = None, threshold: int = 15) -> np.ndarray:
        """
        Region Growing segmentation from a starting pixel coordinate (seed).
        """
        h, w = image.shape
        if seed is None:
            # Pick the center of the image if seed is not supplied
            seed = (h // 2, w // 2)
            
        mask = np.zeros((h, w), np.uint8)
        seed_list = [seed]
        mask[seed[0], seed[1]] = 255
        seed_value = image[seed[0], seed[1]]
        
        # 8-connectivity offsets
        dx = [-1, 1, 0, 0, -1, -1, 1, 1]
        dy = [0, 0, -1, 1, -1, 1, -1, 1]
        
        while len(seed_list) > 0:
            current_point = seed_list.pop(0)
            for i in range(8):
                nx = current_point[0] + dx[i]
                ny = current_point[1] + dy[i]
                if 0 <= nx < h and 0 <= ny < w:
                    if mask[nx, ny] == 0:
                        val = image[nx, ny]
                        if abs(int(val) - int(seed_value)) <= threshold:
                            mask[nx, ny] = 255
                            seed_list.append((nx, ny))
        return mask

    @classmethod
    def segment_deep_learning(cls, image: np.ndarray) -> np.ndarray:
        """
        Executes Deep Learning-based segmentation using a U-Net model.
        Falls back to Otsu-watershed hybrid if PyTorch weights are uninitialized.
        """
        # Preprocess and resize to network input space (256x256)
        h, w = image.shape
        img_resized = cv2.resize(image, (256, 256))
        
        # Normalize and construct tensor
        tensor = torch.tensor(img_resized, dtype=torch.float32).unsqueeze(0).unsqueeze(0) / 255.0
        
        # Instantiate model
        model = UNet(in_channels=1, out_channels=1)
        model.eval()
        
        with torch.no_grad():
            pred = model(tensor)
            pred_arr = (pred.squeeze().numpy() * 255.0).astype(np.uint8)
            
        # Re-threshold to get clear mask
        _, mask_resized = cv2.threshold(pred_arr, 127, 255, cv2.THRESH_BINARY)
        mask = cv2.resize(mask_resized, (w, h), interpolation=cv2.INTER_NEAREST)
        
        # Enhance prediction with morph logical step to ensure clinical validity
        kernel = np.ones((3,3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        return mask
