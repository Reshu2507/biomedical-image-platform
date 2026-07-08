import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base_class import Base
from app.crud.crud_user import crud_user
from app.crud.crud_project import crud_project
from app.crud.crud_image import crud_image
from app.schemas.user import UserCreate
from app.schemas.project import ProjectCreate
from app.schemas.image import ImageCreate
from app.models.user import User
from app.models.project import Project
from app.models.image import Image

# Setup isolated in-memory SQLite database engine for unit testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_temp.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module")
def db_session():
    # Create the tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        # Cleanup temp file
        import os
        if os.path.exists("test_temp.db"):
            os.remove("test_temp.db")

def test_crud_user_lifecycle(db_session):
    # Test creation
    email = "test_investigator@example.com"
    user_in = UserCreate(
        email=email,
        password="SecurePassword123",
        full_name="Dr. Taylor",
        role="researcher",
        is_active=True
    )
    user = crud_user.create(db_session, obj_in=user_in)
    assert user.email == email
    assert user.role == "researcher"

    # Test authentication
    auth_user = crud_user.authenticate(db_session, email=email, password="SecurePassword123")
    assert auth_user is not None
    assert auth_user.id == user.id

    # Test update
    from app.schemas.user import UserUpdate
    crud_user.update(db_session, db_obj=user, obj_in=UserUpdate(full_name="Dr. Leslie Taylor"))
    db_session.refresh(user)
    assert user.full_name == "Dr. Leslie Taylor"

def test_crud_project_creation(db_session):
    # Get user
    user = db_session.query(User).first()
    proj_in = ProjectCreate(
        name="Lung X-Ray Consolidation Study",
        description="Monitoring alveolar space metrics."
    )
    proj = crud_project.create_with_owner(db_session, obj_in=proj_in, owner_id=user.id)
    assert proj.name == "Lung X-Ray Consolidation Study"
    assert proj.owner_id == user.id
