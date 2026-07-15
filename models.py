from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base

class StudentStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class WorkshopStatus(str, enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class RegistrationStatus(str, enum.Enum):
    REGISTERED = "registered"
    CANCELLED = "cancelled"

# ==================== STUDENT ====================
class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    status = Column(Enum(StudentStatus), default=StudentStatus.ACTIVE)

    registrations = relationship("Registration", back_populates="student")

# ==================== WORKSHOP ====================
class Workshop(Base):
    __tablename__ = "workshops"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(500))
    maximum_participants = Column(Integer, default=50)
    status = Column(Enum(WorkshopStatus), default=WorkshopStatus.OPEN)
    start_time = Column(DateTime, nullable=True)

    registrations = relationship("Registration", back_populates="workshop")

# ==================== REGISTRATION ====================
class Registration(Base):
    __tablename__ = "registrations"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    workshop_id = Column(Integer, ForeignKey("workshops.id"), nullable=False)
    registered_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(Enum(RegistrationStatus), default=RegistrationStatus.REGISTERED)

    student = relationship("Student", back_populates="registrations")
    workshop = relationship("Workshop", back_populates="registrations")