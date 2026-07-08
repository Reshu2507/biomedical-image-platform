import sys
from pathlib import Path
import numpy as np
import cv2

# Add backend directory to Python path
sys.path.append(str(Path(__file__).resolve().parent))

from app.db.session import SessionLocal
from app.db.base_class import Base
from app.db.session import engine
from app.crud.crud_user import crud_user
from app.crud.crud_project import crud_project
from app.crud.crud_image import crud_image
from app.models.project import Project
from app.models.image import Image
from app.schemas.user import UserCreate
from app.schemas.project import ProjectCreate
from app.schemas.image import ImageCreate
from app.core.config import settings

def generate_mock_medical_image(filename: str, pattern_type: str) -> str:
    """
    Generates a mock 2D grayscale medical image slice and writes it to disk.
    Types: 'brain_mri', 'xray', 'cell'
    """
    img = np.zeros((512, 512), dtype=np.uint8)
    
    if pattern_type == "brain_mri":
        # Draw head ellipse contour
        cv2.ellipse(img, (256, 256), (180, 220), 0, 0, 360, 80, -1)
        # Draw brain ventricle cavities
        cv2.ellipse(img, (220, 240), (20, 50), 10, 0, 360, 20, -1)
        cv2.ellipse(img, (292, 240), (20, 50), -10, 0, 360, 20, -1)
        # Draw a simulated lesion tumor (bright spot)
        cv2.circle(img, (200, 180), 30, 210, -1)
        # Add slight Gaussian noise to simulate MRI spacing
        noise = np.random.normal(0, 5, img.shape).astype(np.uint8)
        img = cv2.add(img, noise)
        
    elif pattern_type == "xray":
        # Draw dark background lung lobes (two columns)
        cv2.ellipse(img, (170, 256), (60, 180), 0, 0, 360, 120, -1)
        cv2.ellipse(img, (342, 256), (60, 180), 0, 0, 360, 120, -1)
        # Draw bright mediastinum spine center column
        cv2.rectangle(img, (240, 50), (272, 460), 180, -1)
        # Draw faint ribs lines
        for y in range(100, 400, 30):
            cv2.line(img, (100, y), (200, y + 10), 200, 4)
            cv2.line(img, (412, y), (312, y + 10), 200, 4)
            
    elif pattern_type == "cell":
        # Draw multiple circle objects representing cells
        np.random.seed(42)
        for _ in range(15):
            cx = np.random.randint(50, 460)
            cy = np.random.randint(50, 460)
            r = np.random.randint(15, 35)
            cv2.circle(img, (cx, cy), r, np.random.randint(100, 230), -1)
            # Draw cell nucleus inside
            cv2.circle(img, (cx, cy), r // 3, np.random.randint(40, 90), -1)
            
    else:
        # Default gradient grid pattern
        for y in range(512):
            img[y, :] = int(y / 512 * 255)

    dest_path = settings.UPLOAD_DIR / filename
    cv2.imwrite(str(dest_path), img)
    return str(dest_path)

def seed_db():
    print("Initializing Database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 1. Create administrator user Reshma
        admin_email = "admin@example.com"
        admin = crud_user.get_by_email(db, email=admin_email)
        if not admin:
            print("Creating administrator profile (Reshma)...")
            user_in = UserCreate(
                email=admin_email,
                password="Password123",
                full_name="Reshma",
                role="admin",
                is_active=True
            )
            admin = crud_user.create(db, obj_in=user_in)
        else:
            print("Administrator profile already exists.")

        # 2. Create researcher profile
        researcher_email = "researcher@example.com"
        researcher = crud_user.get_by_email(db, email=researcher_email)
        if not researcher:
            print("Creating researcher profile...")
            user_in = UserCreate(
                email=researcher_email,
                password="Password123",
                full_name="Dr. Sarah Jenkins",
                role="researcher",
                is_active=True
            )
            researcher = crud_user.create(db, obj_in=user_in)

        project_name_1 = "Brain Glioblastoma MRI Scans"
        project_1 = db.query(Project).filter_by(name=project_name_1).first()
        if not project_1:
            print(f"Creating project: {project_name_1}...")
            proj_in = ProjectCreate(
                name=project_name_1,
                description="Clinical MRI T2 scan series mapping glioblastoma targets."
            )
            project_1 = crud_project.create_with_owner(db, obj_in=proj_in, owner_id=admin.id)

        project_name_2 = "Cytological Microscopy Counts"
        project_2 = db.query(Project).filter_by(name=project_name_2).first()
        if not project_2:
            print(f"Creating project: {project_name_2}...")
            proj_in = ProjectCreate(
                name=project_name_2,
                description="In vitro optical microscopy assay monitoring cellular density."
            )
            project_2 = crud_project.create_with_owner(db, obj_in=proj_in, owner_id=admin.id)

        # 4. Generate and seed physical mock images
        print("Generating mock medical image files on disk...")
        mri_filename = "mock_brain_mri.png"
        xray_filename = "mock_chest_xray.png"
        cell_filename = "mock_cell_microscopy.png"
        
        mri_path = generate_mock_medical_image(mri_filename, "brain_mri")
        xray_path = generate_mock_medical_image(xray_filename, "xray")
        cell_path = generate_mock_medical_image(cell_filename, "cell")

        # Check and index them in DB
        img_check_1 = db.query(Image).filter_by(filename=mri_filename).first()
        if not img_check_1:
            print(f"Indexing {mri_filename}...")
            img_in = ImageCreate(
                filename=mri_filename,
                original_filename="T2_Glioblastoma_01.png",
                filepath=mri_path,
                format="PNG",
                modality="MRI",
                width=512,
                height=512,
                metadata_json=ComputerVisionService.extract_metadata(mri_path),
                project_id=project_1.id,
                uploaded_by_id=admin.id
            )
            crud_image.create(db, obj_in=img_in)

        img_check_2 = db.query(Image).filter_by(filename=xray_filename).first()
        if not img_check_2:
            print(f"Indexing {xray_filename}...")
            img_in = ImageCreate(
                filename=xray_filename,
                original_filename="AP_Chest_Xray_02.png",
                filepath=xray_path,
                format="PNG",
                modality="X-Ray",
                width=512,
                height=512,
                metadata_json=ComputerVisionService.extract_metadata(xray_path),
                project_id=project_1.id,
                uploaded_by_id=admin.id
            )
            crud_image.create(db, obj_in=img_in)

        img_check_3 = db.query(Image).filter_by(filename=cell_filename).first()
        if not img_check_3:
            print(f"Indexing {cell_filename}...")
            img_in = ImageCreate(
                filename=cell_filename,
                original_filename="Assay_Plate_W05_C3.png",
                filepath=cell_path,
                format="PNG",
                modality="Microscopy",
                width=512,
                height=512,
                metadata_json=ComputerVisionService.extract_metadata(cell_path),
                project_id=project_2.id,
                uploaded_by_id=admin.id
            )
            crud_image.create(db, obj_in=img_in)

        print("Database successfully seeded.")
        print("-" * 50)
        print("Credentials for verification:")
        print(f"Admin User Email: {admin_email} / Password: Password123")
        print(f"Researcher Email: {researcher_email} / Password: Password123")
        print("-" * 50)

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {str(e)}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
