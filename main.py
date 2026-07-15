from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import engine, Base, get_db
import models
import schemas
import crud

app = FastAPI(title="Workshop Registration System API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tạo bảng khi startup
@app.on_event("startup")
def startup_event():
    try:
        Base.metadata.create_all(bind=engine)
        print("--- ĐÃ KHỞI TẠO CÁC BẢNG WORKSHOP THÀNH CÔNG! ---")
    except Exception as e:
        print(f"Lỗi tạo bảng: {e}")

@app.get("/")
def root():
    return {"status": "Success", "message": "Hệ thống Đăng ký Workshop đang hoạt động!"}

# ==================== STUDENT ====================
@app.post("/students", response_model=schemas.StudentResponse, status_code=status.HTTP_201_CREATED, tags=["Student"])
def create_student(student_data: schemas.StudentCreate, db: Session = Depends(get_db)):
    # Kiểm tra student_code đã tồn tại
    existing = db.query(models.Student).filter(models.Student.student_code == student_data.student_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Mã sinh viên đã tồn tại!")
    
    db_student = models.Student(**student_data.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@app.get("/students", response_model=list[schemas.StudentResponse], tags=["Student"])
def get_students(db: Session = Depends(get_db)):
    return db.query(models.Student).all()

# ==================== WORKSHOP ====================
@app.post("/workshops", response_model=schemas.WorkshopResponse, status_code=status.HTTP_201_CREATED, tags=["Workshop"])
def create_workshop(workshop_data: schemas.WorkshopCreate, db: Session = Depends(get_db)):
    db_workshop = models.Workshop(**workshop_data.model_dump())
    db.add(db_workshop)
    db.commit()
    db.refresh(db_workshop)
    return db_workshop

@app.get("/workshops", response_model=list[schemas.WorkshopResponse], tags=["Workshop"])
def get_workshops(db: Session = Depends(get_db)):
    return db.query(models.Workshop).all()

# ==================== REGISTRATION ====================
@app.post("/registrations", response_model=schemas.RegistrationResponse, status_code=status.HTTP_201_CREATED, tags=["Registration"])
def create_registration(reg_data: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    return crud.create_registration(db, reg_data)

@app.get("/students/{student_id}/workshops", response_model=list[schemas.WorkshopResponse], tags=["Registration"])
def get_student_workshops(student_id: int, db: Session = Depends(get_db)):
    return crud.get_student_workshops(db, student_id)

@app.get("/workshops/{workshop_id}/students", response_model=list[schemas.StudentResponse], tags=["Registration"])
def get_workshop_students(workshop_id: int, db: Session = Depends(get_db)):
    return crud.get_workshop_students(db, workshop_id)

@app.delete("/registrations/{registration_id}", tags=["Registration"])
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    return crud.cancel_registration(db, registration_id)