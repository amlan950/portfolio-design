# Create comprehensive FastAPI backend code examples

# 1. Main FastAPI application file
main_py = '''
# app/main.py
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app.api import projects, auth, admin, media
from app.core.security import create_access_token, authenticate_user
from app.models import User

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Portfolio Website API",
    description="A sophisticated portfolio management system with admin panel",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(media.router, prefix="/api/media", tags=["media"])

@app.get("/")
async def homepage(request: Request):
    """Serve the main portfolio page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/admin")
async def admin_panel(request: Request):
    """Serve the admin panel"""
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Portfolio API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)
'''

# 2. Database configuration
database_py = '''
# app/database.py
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - use SQLite for development, PostgreSQL for production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./portfolio.db")

# For PostgreSQL on Hugging Face Spaces (if needed)
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL debugging
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Database dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''

# 3. Project service with business logic
project_service = '''
# app/services/project_service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from fastapi import UploadFile
import os
import shutil
from datetime import datetime

from app.models.project import Project, Category, Technology, ProjectTechnology, MediaFile
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.utils.file_utils import save_upload_file, validate_file_type

class ProjectService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_projects(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        technology: Optional[str] = None,
        search: Optional[str] = None,
        privacy_code: Optional[str] = None,
        show_all: bool = False
    ) -> List[Project]:
        """Get projects with filtering and privacy control"""
        query = self.db.query(Project)
        
        # Apply privacy filtering
        if not show_all:
            if privacy_code and self.validate_privacy_code(privacy_code):
                # Show NDA projects if valid code provided
                query = query.filter(
                    or_(
                        Project.privacy_level == "public",
                        Project.privacy_level == "nda_required"
                    )
                )
            else:
                # Only show public projects
                query = query.filter(Project.privacy_level == "public")
        
        # Apply filters
        if category:
            query = query.join(Category).filter(Category.name == category)
        
        if technology:
            query = query.join(Project.technologies).filter(Technology.name == technology)
        
        if search:
            query = query.filter(
                or_(
                    Project.title.ilike(f"%{search}%"),
                    Project.description.ilike(f"%{search}%")
                )
            )
        
        return query.offset(skip).limit(limit).all()
    
    def create_project(self, project_data: ProjectCreate) -> Project:
        """Create a new project"""
        db_project = Project(
            title=project_data.title,
            description=project_data.description,
            short_description=project_data.short_description,
            category_id=project_data.category_id,
            privacy_level=project_data.privacy_level,
            github_url=project_data.github_url,
            live_url=project_data.live_url,
            status=project_data.status
        )
        
        self.db.add(db_project)
        self.db.commit()
        self.db.refresh(db_project)
        
        # Add technologies
        if project_data.technologies:
            self.add_project_technologies(db_project.id, project_data.technologies)
        
        return db_project
    
    def update_project(self, project_id: int, project_data: ProjectUpdate) -> Project:
        """Update an existing project"""
        db_project = self.db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            raise ValueError("Project not found")
        
        # Update fields
        for field, value in project_data.dict(exclude_unset=True).items():
            if field != "technologies":
                setattr(db_project, field, value)
        
        db_project.updated_date = datetime.utcnow()
        
        # Update technologies if provided
        if hasattr(project_data, 'technologies') and project_data.technologies is not None:
            self.update_project_technologies(project_id, project_data.technologies)
        
        self.db.commit()
        self.db.refresh(db_project)
        return db_project
    
    def upload_media(self, project_id: int, files: List[UploadFile]) -> List[MediaFile]:
        """Upload and associate media files with a project"""
        project = self.db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError("Project not found")
        
        uploaded_files = []
        upload_dir = f"uploads/projects/{project_id}"
        os.makedirs(upload_dir, exist_ok=True)
        
        for file in files:
            # Validate file type
            if not validate_file_type(file):
                continue
            
            # Save file
            file_path = save_upload_file(file, upload_dir)
            
            # Create database record
            media_file = MediaFile(
                project_id=project_id,
                filename=os.path.basename(file_path),
                file_type=file.content_type,
                file_size=file.size,
                media_type=self.determine_media_type(file.content_type)
            )
            
            self.db.add(media_file)
            uploaded_files.append(media_file)
        
        self.db.commit()
        return uploaded_files
    
    def add_project_technologies(self, project_id: int, technology_ids: List[int]):
        """Add technologies to a project"""
        for tech_id in technology_ids:
            project_tech = ProjectTechnology(project_id=project_id, technology_id=tech_id)
            self.db.add(project_tech)
        self.db.commit()
    
    def update_project_technologies(self, project_id: int, technology_ids: List[int]):
        """Update project technologies (replace existing)"""
        # Remove existing technologies
        self.db.query(ProjectTechnology).filter(
            ProjectTechnology.project_id == project_id
        ).delete()
        
        # Add new technologies
        self.add_project_technologies(project_id, technology_ids)
    
    @staticmethod
    def validate_privacy_code(code: str) -> bool:
        """Validate NDA access code"""
        # In production, use a proper validation system
        valid_codes = ["NDA2024", "CLIENT_ACCESS", "INTERNAL_REVIEW"]
        return code in valid_codes
    
    @staticmethod
    def determine_media_type(content_type: str) -> str:
        """Determine media type from content type"""
        if content_type.startswith("image/"):
            return "image"
        elif content_type.startswith("video/"):
            return "video"
        elif content_type in ["application/pdf", "application/msword"]:
            return "document"
        else:
            return "other"
'''

# 4. Authentication and security
security_py = '''
# app/core/security.py
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

# Security configuration
SECRET_KEY = "your-secret-key-change-in-production"  # Use environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash password"""
    return pwd_context.hash(password)

def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate user with username and password"""
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_admin_user(current_user: User = Depends(get_current_user)):
    """Ensure current user is an active admin"""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return current_user
'''

# 5. Dockerfile for deployment
dockerfile = '''
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create upload directories
RUN mkdir -p uploads/projects

# Expose port (Hugging Face Spaces uses 7860)
EXPOSE 7860

# Run the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
'''

# 6. Requirements file
requirements = '''
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.12.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
jinja2==3.1.2
aiofiles==23.2.1
pillow==10.1.0
python-dotenv==1.0.0
pytest==7.4.3
httpx==0.25.2
pytest-asyncio==0.21.1
'''

print("🔥 COMPLETE FASTAPI BACKEND CODE EXAMPLES")
print("=" * 60)
print("Ready for immediate implementation!")
print("\n1. MAIN APPLICATION (app/main.py):")
print("-" * 40)
print(main_py[:500] + "...")

print("\n2. DATABASE SETUP (app/database.py):")
print("-" * 40)
print(database_py[:400] + "...")

print("\n3. BUSINESS LOGIC SERVICE:")
print("-" * 40)
print(project_service[:600] + "...")

print("\n4. SECURITY & AUTH:")
print("-" * 40)
print(security_py[:500] + "...")

print("\n5. DOCKER DEPLOYMENT:")
print("-" * 40)
print(dockerfile)

print("\n6. REQUIREMENTS:")
print("-" * 40)
print(requirements)

# Save all files for easy access
files_to_save = {
    "main.py": main_py,
    "database.py": database_py, 
    "project_service.py": project_service,
    "security.py": security_py,
    "Dockerfile": dockerfile,
    "requirements.txt": requirements
}

for filename, content in files_to_save.items():
    with open(f"fastapi_{filename}", "w") as f:
        f.write(content)

print(f"\n✅ All code files saved with 'fastapi_' prefix")
print(f"🚀 Ready for deployment to Hugging Face Spaces!")
print(f"📊 Interactive admin demo: https://ppl-ai-code-interpreter-files.s3.amazonaws.com/web/direct-files/9b38fede030773092f7f25641a830b81/683c5536-0368-42a7-9f70-d49f1f5155d1/index.html")