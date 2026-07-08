# System Architecture Design

This document details the software design, design principles, database model structures, and runtime workflows for the **BioMed Vision Suite**.

Author: **Reshma**

---

## 1. Architectural Design Principles

The platform is designed following **Clean Architecture** patterns to enforce strict separation of concerns, decoupling clinical pipelines from database operations and API gateways.

```
                  ┌─────────────────────────────────────┐
                  │            API Gateway              │
                  │         (FastAPI Routing)           │
                  └──────────────────┬──────────────────┘
                                     │ (Pydantic validation)
                  ┌──────────────────▼──────────────────┐
                  │          Service Orchestrator       │
                  │   (CV / Segmentation / Reports)     │
                  └──────────────────┬──────────────────┘
                                     │ (Dependency Injection)
                  ┌──────────────────▼──────────────────┐
                  │          Repository Layer           │
                  │            (User / Image)           │
                  └──────────────────┬──────────────────┘
                                     │ (SQLAlchemy Session)
                  ┌──────────────────▼──────────────────┐
                  │             Data Layer              │
                  │        (PostgreSQL / Files)         │
                  └─────────────────────────────────────┘
```

*   **SOLID Compliance**:
    *   *Single Responsibility*: Separate services handle image loading, texture feature extraction, classification inference, and report compilation.
    *   *Dependency Inversion*: Endpoints request database sessions and model managers using FastAPI Dependency Injection (`Depends`), decoupling queries from routers.
*   **Repository Pattern**: DB CRUD structures (`crud_user`, `crud_project`, `crud_image`) handle table query logic, keeping services database-agnostic.

---

## 2. Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS {
        int id PK
        string email UK
        string hashed_password
        string full_name
        string role
        boolean is_active
        datetime created_at
    }
    PROJECTS {
        int id PK
        string name
        string description
        int owner_id FK
        datetime created_at
    }
    IMAGES {
        int id PK
        string filename
        string original_filename
        string filepath
        string format
        string modality
        int width
        int height
        json metadata_json
        int project_id FK
        int uploaded_by_id FK
        datetime created_at
    }
    ANALYSIS_RESULTS {
        int id PK
        int image_id FK
        string status
        string preprocessed_filepath
        string segmentation_filepath
        string explainability_filepath
        json classifications_json
        json detections_json
        json metrics_json
        string error_message
        datetime created_at
    }
    TRAINING_SESSIONS {
        int id PK
        string dataset_name
        string architecture
        int epochs
        string status
        json metrics_log
        json confusion_matrix
        json roc_curve
        json precision_recall_curve
        string model_filepath
        datetime created_at
    }
    REPORTS {
        int id PK
        string name
        string type
        string filepath
        int project_id FK
        int generated_by_id FK
        datetime created_at
    }

    USERS ||--o{ PROJECTS : "owns"
    USERS ||--o{ REPORTS : "generates"
    PROJECTS ||--o{ IMAGES : "contains"
    PROJECTS ||--o{ REPORTS : "indexes"
    IMAGES ||--|| ANALYSIS_RESULTS : "analyzed_in"
```

---

## 3. Sequence Workflows

### Diagnostic Pipeline Execution Workflow

```mermaid
sequenceflow
    actor Researcher
    participant UI as React Client
    participant API as FastAPI Router
    participant CV as Computer Vision Service
    participant SEG as Segmentation Service
    participant CLS as Classification Service
    participant DB as PostgreSQL DB
    
    Researcher ->> UI: Click "Execute Pipeline"
    UI ->> API: POST /api/v1/analysis/{image_id}/analyze
    activate API
    API ->> DB: Set status = "processing"
    
    API ->> CV: Load raw matrix & apply filters (CLAHE, Bilateral)
    activate CV
    CV -->> API: return preprocessed matrix
    deactivate CV
    
    API ->> SEG: Apply segmentation method (watershed / U-Net)
    activate SEG
    SEG -->> API: return binary segmentation mask
    deactivate SEG
    
    API ->> CLS: Classify pathologies (ResNet / ViT)
    activate CLS
    CLS -->> API: return label probabilities
    deactivate CLS
    
    API ->> DB: Update AnalysisResult (metrics, boxes, paths)
    API -->> UI: HTTP 200 (Completed JSON payload)
    deactivate API
    UI -->> Researcher: Display overlays, metrics & diagnostic bars
```

---

## 4. MLOps Neural Architecture comparative Training Workflow

```mermaid
sequenceflow
    actor Researcher
    participant UI as React Client
    participant API as FastAPI Router
    participant TS as Training Service
    participant DB as PostgreSQL DB
    
    Researcher ->> UI: Dispatch Training Job
    UI ->> API: POST /api/v1/training/
    activate API
    API ->> DB: Create pending session record
    API ->> TS: Dispatch thread task (BackgroundTasks)
    API -->> UI: HTTP 200 (Session ID, Status: pending)
    deactivate API
    
    activate TS
    TS ->> DB: Set status = "running"
    loop Epoch loop
        TS ->> TS: Simulate SGD updates
        TS ->> DB: Log epoch loss and validation accuracy
    end
    TS ->> TS: Generate Confusion Matrix, ROC & PR curves
    TS ->> TS: Plot curves via Matplotlib & save checkpoint weights
    TS ->> DB: Update session status = "completed"
    deactivate TS
    
    UI ->> API: GET /api/v1/training/{session_id}
    API ->> DB: Fetch metrics
    API -->> UI: return metrics, curves, and validation data
    UI -->> Researcher: Render comparative charts
```
