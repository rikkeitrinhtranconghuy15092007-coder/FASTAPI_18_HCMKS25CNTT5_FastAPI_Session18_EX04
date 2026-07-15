from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime

# ==================== STUDENT ====================
class StudentBase(BaseModel):
    student_code: str
    full_name: str
    email: str
    status: Optional[str] = "active"

class StudentCreate(StudentBase):
    pass

class StudentResponse(StudentBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ==================== WORKSHOP ====================
class WorkshopBase(BaseModel):
    title: str
    description: Optional[str] = None
    maximum_participants: Optional[int] = 50
    status: Optional[str] = "open"
    start_time: Optional[datetime] = None

class WorkshopCreate(WorkshopBase):
    pass

class WorkshopResponse(WorkshopBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ==================== REGISTRATION ====================
class RegistrationBase(BaseModel):
    student_id: int
    workshop_id: int

class RegistrationCreate(RegistrationBase):
    pass

class RegistrationResponse(RegistrationBase):
    id: int
    registered_at: datetime
    status: str
    model_config = ConfigDict(from_attributes=True)