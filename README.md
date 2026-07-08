# BioMed Vision Suite

An advanced, production-grade **Biomedical Image Analysis & Neural Model Training Platform** developed for quantitative examination of multi-modal medical scans (Microscopy, MRI, CT, PET, and X-Ray).

Author / Platform Architect: **Reshma**

---

## Key Capabilities

1. **Multi-Modal Scan Loader**
   * Physical validation and pixel conversion support for standard (PNG, JPEG, BMP, TIFF) and clinical (DICOM, NIfTI) formats.
   * On-the-fly matrix rasterization streaming to browser viewports.
2. **Interactive Grayscale Workspace**
   * Bilateral filter denoising, CLAHE local contrast normalization, Sobel contour highlights, and gamma adjustments.
   * Real-time canvas overlay rendering coordinate bounding boxes and classification tags.
3. **Quantitative Metric Extraction**
   * Morphological region property metrics (cell count, total physical area, circularity, solidity, centroid centers).
   * LBP and Haralick GLCM texture statistical descriptors.
4. **Deep Learning Segmentation & Classification**
   * Embedded PyTorch U-Net architecture for tissue boundaries mapping.
   * ResNet and Vision Transformer (ViT) modules returning class-probability diagnostics.
5. **Local Training Portal (MLOps)**
   * Simulated model optimization with progressive epoch logging.
   * Automated matplotlib charting (loss curves, ROC vectors, Precision-Recall benchmarks).
6. **Reporting Services**
   * Direct compilation of clinical summary PDF files via ReportLab and raw CSV databases.

---

## Technical Stack

* **Backend API Gateway**: FastAPI, Uvicorn, SQLAlchemy
* **Database & Cache**: PostgreSQL (psycopg2), Redis
* **Computer Vision**: OpenCV (headless), Scikit-Image, SimpleITK, Pydicom, Nibabel, Scikit-Learn
* **Deep Learning Engine**: PyTorch, Torchvision, MONAI
* **Frontend Web Application**: React, TypeScript, Vite, Recharts, Lucide Icons, Vanilla CSS
* **Containerization**: Docker, Docker Compose, Nginx Proxy
* **CI/CD Automation**: GitHub Actions

---

## Quick Start Configuration

To run the complete platform locally using Docker Compose:

1. Clone the repository directory:
   ```bash
   cd C:\Users\reshm\biomedical-image-platform
   ```
2. Build and run the services:
   ```bash
   docker-compose up --build
   ```
3. Initialize the PostgreSQL schema and seed mock images:
   ```bash
   docker-compose exec backend python seed.py
   ```
4. Access the web interface at `http://localhost`.

---

## Repository Structure

```
biomedical-image-platform/
├── backend/
│   ├── app/
│   │   ├── api/          # Routers and endpoints
│   │   ├── core/         # Security and configurations
│   │   ├── db/           # Session management
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic validation schemas
│   │   └── services/     # CV, ML, training, and reporting logic
│   ├── docker/           # Backend Dockerfile
│   ├── tests/            # pytest suite
│   ├── requirements.txt  # Python requirements
│   └── seed.py           # Database seeder
├── frontend/
│   ├── docker/           # Frontend Dockerfile
│   ├── src/
│   │   ├── components/   # Reusable UI elements
│   │   ├── App.tsx       # Core dashboard views
│   │   └── index.css     # Dark-mode styling rules
│   └── nginx.conf        # Proxy rewrite config
├── docs/                 # Architectural specifications
└── docker-compose.yml    # Docker services compose
```

---

*Copyright © 2026. All rights reserved. Developed by Reshma.*
