from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException
from datetime import datetime
import models
import schemas

def create_registration(db: Session, registration: schemas.RegistrationCreate):
    # Kiểm tra sinh viên tồn tại
    student = db.query(models.Student).filter(models.Student.id == registration.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Không tìm thấy sinh viên!")
    if student.status.value != "active":
        raise HTTPException(status_code=400, detail="Sinh viên không còn hoạt động!")

    # Kiểm tra workshop tồn tại
    workshop = db.query(models.Workshop).filter(models.Workshop.id == registration.workshop_id).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Không tìm thấy workshop!")

    # Kiểm tra workshop còn mở
    if workshop.status.value != "open":
        raise HTTPException(status_code=400, detail="Workshop đã đóng hoặc không mở đăng ký!")

    # Kiểm tra workshop chưa bắt đầu
    if workshop.start_time and workshop.start_time < datetime.now():
        raise HTTPException(status_code=400, detail="Workshop đã bắt đầu, không thể đăng ký!")

    # Kiểm tra đăng ký trùng
    existing = db.query(models.Registration).filter(
        and_(
            models.Registration.student_id == registration.student_id,
            models.Registration.workshop_id == registration.workshop_id,
            models.Registration.status == models.RegistrationStatus.REGISTERED
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Sinh viên đã đăng ký workshop này rồi!")

    # Kiểm tra số lượng tham gia
    registered_count = db.query(models.Registration).filter(
        and_(
            models.Registration.workshop_id == registration.workshop_id,
            models.Registration.status == models.RegistrationStatus.REGISTERED
        )
    ).count()
    if registered_count >= workshop.maximum_participants:
        raise HTTPException(status_code=400, detail="Workshop đã đủ số lượng!")

    # Tạo đăng ký
    db_registration = models.Registration(
        student_id=registration.student_id,
        workshop_id=registration.workshop_id
    )
    db.add(db_registration)
    db.commit()
    db.refresh(db_registration)
    return db_registration


def get_student_workshops(db: Session, student_id: int):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Không tìm thấy sinh viên!")
    
    registrations = db.query(models.Registration).filter(
        and_(
            models.Registration.student_id == student_id,
            models.Registration.status == models.RegistrationStatus.REGISTERED
        )
    ).all()
    return [reg.workshop for reg in registrations]


def get_workshop_students(db: Session, workshop_id: int):
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Không tìm thấy workshop!")
    
    registrations = db.query(models.Registration).filter(
        and_(
            models.Registration.workshop_id == workshop_id,
            models.Registration.status == models.RegistrationStatus.REGISTERED
        )
    ).all()
    return [reg.student for reg in registrations]


def cancel_registration(db: Session, registration_id: int):
    registration = db.query(models.Registration).filter(models.Registration.id == registration_id).first()
    if not registration:
        raise HTTPException(status_code=404, detail="Không tìm thấy đăng ký!")
    
    registration.status = models.RegistrationStatus.CANCELLED
    db.commit()
    db.refresh(registration)
    return {"message": "Hủy đăng ký thành công!", "registration_id": registration.id}