from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Priority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"


class CreateTaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1)
    description: str | None = None
    priority: Priority

    @field_validator("title")
    @classmethod
    def trim_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Title must not be empty.")
        return value


class UpdateTaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1)
    description: str | None = None
    priority: Priority | None = None

    @field_validator("title")
    @classmethod
    def trim_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("Title must not be empty.")
        return value

    @model_validator(mode="after")
    def validate_patch_fields(self) -> "UpdateTaskRequest":
        if not self.model_fields_set:
            raise ValueError("At least one task field must be provided.")
        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("Title cannot be null.")
        if "priority" in self.model_fields_set and self.priority is None:
            raise ValueError("Priority cannot be null.")
        return self


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int = Field(ge=1)
    title: str
    description: str | None
    priority: Priority
    status: TaskStatus
    created_at: datetime
    due_at: datetime
    updated_at: datetime
    completed_at: datetime | None
    is_overdue: bool


class TaskListResponse(BaseModel):
    items: list[TaskResponse]


class PriorityCounts(BaseModel):
    high: int = Field(ge=0)
    medium: int = Field(ge=0)
    low: int = Field(ge=0)


class DashboardSummary(BaseModel):
    as_of: datetime
    total_tasks: int = Field(ge=0)
    pending_tasks: int = Field(ge=0)
    completed_tasks: int = Field(ge=0)
    overdue_tasks: int = Field(ge=0)
    by_priority: PriorityCounts
