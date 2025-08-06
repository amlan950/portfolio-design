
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
