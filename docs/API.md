# REST API Reference Index

Authentication headers require Bearer tokens: `Authorization: Bearer <JWT_TOKEN>`.

Author: **Reshma**

---

## 1. Authentication (`/api/v1/auth`)

### Register Investigator Profile
* **Endpoint**: `POST /register`
* **Payload**:
  ```json
  {
    "email": "researcher@example.com",
    "password": "Password123",
    "full_name": "Dr. Sarah Jenkins",
    "role": "researcher",
    "is_active": true
  }
  ```
* **Response**:
  ```json
  {
    "email": "researcher@example.com",
    "full_name": "Dr. Sarah Jenkins",
    "role": "researcher",
    "is_active": true,
    "id": 2,
    "created_at": "2026-07-08T19:00:00.000000",
    "updated_at": "2026-07-08T19:00:00.000000"
  }
  ```

### Generate Session Access Token
* **Endpoint**: `POST /login` (OAuth2 Form Encoded)
* **Payload**:
  * `username`: `researcher@example.com`
  * `password`: `Password123`
* **Response**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer"
  }
  ```

---

## 2. Projects Folder Management (`/api/v1/projects`)

### List Cohort Projects
* **Endpoint**: `GET /`
* **Response**:
  ```json
  [
    {
      "name": "Brain Glioblastoma MRI Scans",
      "description": "Clinical MRI T2 scan series mapping glioblastoma targets.",
      "id": 1,
      "owner_id": 1,
      "created_at": "2026-07-08T19:05:00.000000",
      "updated_at": "2026-07-08T19:05:00.000000"
    }
  ]
  ```

### Create Project
* **Endpoint**: `POST /`
* **Payload**:
  ```json
  {
    "name": "Breast Calcification Mammograms",
    "description": "Retrospective study monitoring density indexes."
  }
  ```
* **Response (201)**:
  ```json
  {
    "name": "Breast Calcification Mammograms",
    "description": "Retrospective study monitoring density indexes.",
    "id": 3,
    "owner_id": 1,
    "created_at": "2026-07-08T19:40:00.000000",
    "updated_at": "2026-07-08T19:40:00.000000"
  }
  ```

---

## 3. Images Management (`/api/v1/images`)

### Upload Scan File
* **Endpoint**: `POST /upload` (Multipart Form Data)
* **Payload**:
  * `project_id`: `1`
  * `modality`: `MRI`
  * `file`: `<Binary_File_Data>`
* **Response**:
  ```json
  {
    "id": 4,
    "filename": "f62b1b3691ac411cbbd424b9148d56b0.png",
    "original_filename": "patient_scan_T2.png",
    "format": "PNG",
    "modality": "MRI",
    "width": 512,
    "height": 512,
    "metadata_json": {
      "file_size_bytes": 105822,
      "extension": ".png",
      "modality": "MRI",
      "width": 512,
      "height": 512,
      "color_mode": "L"
    },
    "project_id": 1,
    "uploaded_by_id": 1,
    "created_at": "2026-07-08T19:42:00.000000"
  }
  ```

### Render Browser Scan PNG
* **Endpoint**: `GET /{image_id}/stream`
* **Response**: Binary raw PNG data stream (`image/png` media type), ready for display in HTML standard viewports.

---

## 4. Diagnostic Pipeline Execution (`/api/v1/analysis`)

### Trigger Quantitative Analysis
* **Endpoint**: `POST /{image_id}/analyze`
* **Payload**:
  ```json
  {
    "preprocess_methods": ["clahe", "denoise"],
    "segment_method": "watershed",
    "classify_model": "resnet18",
    "detect_objects": true,
    "generate_explainability": true
  }
  ```
* **Response**:
  ```json
  {
    "id": 1,
    "image_id": 4,
    "status": "completed",
    "preprocessed_filepath": "C:\\Users\\reshm\\biomedical-image-platform\\backend\\data\\preprocessed\\prep_f62b1b3691ac411cbbd424b9148d56b0.png",
    "segmentation_filepath": "C:\\Users\\reshm\\biomedical-image-platform\\backend\\data\\segmented\\seg_f62b1b3691ac411cbbd424b9148d56b0.png",
    "explainability_filepath": "C:\\Users\\reshm\\biomedical-image-platform\\backend\\data\\heatmaps\\exp_f62b1b3691ac411cbbd424b9148d56b0.png",
    "classifications_json": {
      "Normal": 0.05,
      "Infection / Inflammatory": 0.12,
      "Benign Lesion": 0.68,
      "Malignant Neoplasm": 0.10,
      "Artefact / Non-specific": 0.05
    },
    "detections_json": [
      {
        "label": "Lesion / Foci 1",
        "box": [150, 140, 280, 290],
        "score": 0.885
      }
    ],
    "metrics_json": {
      "object_count": 1,
      "total_area_pixels": 15420.0,
      "total_area_mm2": 15420.0,
      "density_percent": 5.882,
      "objects": [
        {
          "id": 1,
          "area_pixels": 15420.0,
          "area_mm2": 15420.0,
          "perimeter_pixels": 512.4,
          "perimeter_mm": 512.4,
          "centroid": [215.0, 215.0],
          "mean_intensity": 185.4,
          "std_intensity": 25.1,
          "circularity": 0.742
        }
      ],
      "texture_descriptors": {
        "intensity": {
          "mean": 185.4,
          "std_dev": 25.1,
          "skewness": 0.12,
          "entropy": 4.12
        },
        "texture_glcm": {
          "contrast": 15.2,
          "correlation": 0.88,
          "energy": 0.35,
          "homogeneity": 0.78
        }
      }
    },
    "error_message": null,
    "created_at": "2026-07-08T19:45:00.000000",
    "updated_at": "2026-07-08T19:45:05.000000"
  }
  ```

---

## 5. Local Optimization Portal (`/api/v1/training`)

### Dispatch Model Training Job
* **Endpoint**: `POST /`
* **Payload**:
  ```json
  {
    "dataset_name": "Brain MRI",
    "architecture": "resnet18",
    "epochs": 10
  }
  ```
* **Response**: Starts background thread, returns immediately.
  ```json
  {
    "id": 1,
    "dataset_name": "Brain MRI",
    "architecture": "resnet18",
    "epochs": 10,
    "status": "pending",
    "metrics_log": [],
    "confusion_matrix": {},
    "roc_curve": {},
    "precision_recall_curve": {},
    "model_filepath": null,
    "created_at": "2026-07-08T19:48:00.000000",
    "updated_at": "2026-07-08T19:48:00.000000"
  }
  ```

---

## 6. Reports Generation (`/api/v1/reports`)

### Compile Report Document
* **Endpoint**: `POST /image/{image_id}/generate`
* **Parameters**: `report_type` = `PDF` or `CSV`
* **Response**:
  ```json
  {
    "id": 1,
    "name": "Analysis Report (PDF) - patient_scan_T2.png",
    "type": "PDF",
    "filepath": "C:\\Users\\reshm\\biomedical-image-platform\\backend\\data\\reports\\report_f62b1b3691ac411cbbd424b9148d56b0_1.pdf",
    "project_id": 1,
    "generated_by_id": 1,
    "created_at": "2026-07-08T19:50:00.000000"
  }
  ```

### Download Document File
* **Endpoint**: `GET /{report_id}/download`
* **Response**: Binary file attachment download (`application/octet-stream` media type).
