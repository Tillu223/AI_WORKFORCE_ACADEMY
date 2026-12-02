"""Learning path and course schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class LessonBase(BaseModel):
    """Base lesson schema."""

    title: str
    content: str
    content_type: str  # text, video, interactive
    estimated_minutes: int


class LessonCreate(LessonBase):
    """Lesson creation schema."""

    module_id: int


class LessonResponse(LessonBase):
    """Lesson response schema."""

    id: int
    module_id: int
    order: int
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""

        from_attributes = True


class ModuleBase(BaseModel):
    """Base module schema."""

    title: str
    description: Optional[str] = None


class ModuleCreate(ModuleBase):
    """Module creation schema."""

    course_id: int
    order: int


class ModuleResponse(ModuleBase):
    """Module response schema."""

    id: int
    course_id: int
    order: int
    created_at: datetime
    updated_at: datetime
    lessons: Optional[list[LessonResponse]] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class CourseBase(BaseModel):
    """Base course schema."""

    title: str
    description: str
    thumbnail_url: Optional[str] = None


class CourseCreate(CourseBase):
    """Course creation schema."""

    learning_path_id: int
    order: int
    estimated_hours: float


class CourseUpdate(BaseModel):
    """Course update schema."""

    title: Optional[str] = None
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    estimated_hours: Optional[float] = None
    is_published: Optional[bool] = None


class CourseResponse(CourseBase):
    """Course response schema."""

    id: int
    learning_path_id: int
    order: int
    estimated_hours: float
    is_published: bool
    created_at: datetime
    updated_at: datetime
    modules: Optional[list[ModuleResponse]] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class LearningPathBase(BaseModel):
    """Base learning path schema."""

    title: str
    description: str
    thumbnail_url: Optional[str] = None
    difficulty_level: str  # beginner, intermediate, advanced


class LearningPathCreate(LearningPathBase):
    """Learning path creation schema."""

    estimated_hours: float


class LearningPathUpdate(BaseModel):
    """Learning path update schema."""

    title: Optional[str] = None
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_hours: Optional[float] = None
    is_published: Optional[bool] = None
    is_featured: Optional[bool] = None


class LearningPathResponse(LearningPathBase):
    """Learning path response schema."""

    id: int
    tenant_id: int
    estimated_hours: float
    is_published: bool
    is_featured: bool
    created_at: datetime
    updated_at: datetime
    courses: Optional[list[CourseResponse]] = None

    class Config:
        """Pydantic config."""

        from_attributes = True


class EnrollmentResponse(BaseModel):
    """Enrollment response schema."""

    message: str
    learning_path_id: int
    enrolled_at: datetime
