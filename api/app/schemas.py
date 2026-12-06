from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from .models import Category, ReportStatus, Role


class RegisterIn(BaseModel):
    email: EmailStr
    name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=72)


class LoginIn(BaseModel):
    email: str
    password: str = Field(max_length=72)


class UserOut(BaseModel):
    id: int
    email: str
    name: str
    role: Role
    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ReportIn(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10, max_length=5000)
    category: Category
    county: str = Field(min_length=2, max_length=60)
    anonymous: bool = True


class StatusUpdateIn(BaseModel):
    status: ReportStatus
    note: str | None = Field(default=None, max_length=1000)


class HistoryOut(BaseModel):
    from_status: ReportStatus | None
    to_status: ReportStatus
    note: str | None
    changed_at: datetime
    model_config = {"from_attributes": True}


class PublicReportOut(BaseModel):
    """What anyone holding a tracking code may see. Never includes the reporter."""
    tracking_code: str
    title: str
    category: Category
    county: str
    status: ReportStatus
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    history: list[HistoryOut]
    model_config = {"from_attributes": True}


class OfficerReportOut(PublicReportOut):
    id: int
    description: str
    anonymous: bool
