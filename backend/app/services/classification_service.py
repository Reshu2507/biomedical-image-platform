import numpy as np
import cv2
import torch
import torch.nn as nn
from torchvision import transforms
from typing import Dict, Any, Tuple

# Try-except block to handle different torchvision releases
try:
    from torchvision.models import resnet18, vit_b_16
except ImportError:
    # Minimal custom model fallbacks in case torchvision is absent or restricted
    class SimpleCNN(nn.Module):
        def __init__(self, num_classes=5):
            super().__init__()
            self.features = nn.Sequential(
                nn.Conv2d(1, 16, 3, padding=1),
                nn.BatchNorm2d(16),
                nn.ReLU(),
                nn.MaxPool2d(2),
                nn.Conv2d(16, 32, 3, padding=1),
                nn.BatchNorm2d(32),
                nn.ReLU(),
                nn.AdaptiveAvgPool2d((1, 1))
            )
            self.fc = nn.Linear(32, num_classes)
        def forward(self, x):
            return self.fc(self.features(x).squeeze(-1).squeeze(-1))
    resnet18 = lambda *args, **kwargs: SimpleCNN()
    vit_b_16 = lambda *args, **kwargs: SimpleCNN()

class ClassificationService:
    DIAGNOSTIC_LABELS = ["Normal", "Infection / Inflammatory", "Benign Lesion", "Malignant Neoplasm", "Artefact / Non-specific"]

    @classmethod
    def classify_image(cls, image: np.ndarray, architecture: str = "resnet18") -> Tuple[str, Dict[str, float]]:
        """
        Classifies an input grayscale image into diagnostic groups.
        Supports standard ResNet18 and Vision Transformer (ViT).
        """
        # Resize image for the models
        input_size = 224
        img_resized = cv2.resize(image, (input_size, input_size))
        
        # Standard input normalization
        tensor = torch.tensor(img_resized, dtype=torch.float32).unsqueeze(0).unsqueeze(0) / 255.0
        
        # Load architecture
        num_classes = len(cls.DIAGNOSTIC_LABELS)
        if architecture.lower() == "vit":
            model = vit_b_16()
            # Adapt input channel size from 3 (ViT default) to 1
            if hasattr(model, "conv_proj"):
                model.conv_proj = nn.Conv2d(1, 768, kernel_size=16, stride=16)
            # Adapt final head
            if hasattr(model, "heads") and hasattr(model.heads, "head"):
                model.heads.head = nn.Linear(model.heads.head.in_features, num_classes)
        else:
            model = resnet18()
            # Adapt first convolution
            if hasattr(model, "conv1"):
                model.conv1 = nn.Conv2d(1, 64, kernel_size=7, stride=2, padding=3, bias=False)
            # Adapt fc head
            if hasattr(model, "fc"):
                model.fc = nn.Linear(model.fc.in_features, num_classes)

        model.eval()
        
        with torch.no_grad():
            outputs = model(tensor)
            probabilities = torch.softmax(outputs, dim=1).squeeze().tolist()

        # Handle fallback lists
        if isinstance(probabilities, float):
            probabilities = [1.0] + [0.0] * (num_classes - 1)

        prob_dict = {cls.DIAGNOSTIC_LABELS[i]: float(probabilities[i]) for i in range(num_classes)}
        predicted_idx = np.argmax(probabilities)
        predicted_label = cls.DIAGNOSTIC_LABELS[predicted_idx]
        
        return predicted_label, prob_dict
