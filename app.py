from typing import Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


app = FastAPI(title="Student Record API")


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=1, le=150)
    grade: str = Field(..., min_length=1, max_length=20)


class StudentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=1, le=150)
    grade: Optional[str] = Field(None, min_length=1, max_length=20)


class Student(StudentCreate):
    id: int


students: dict[int, Student] = {}
next_id = 1


@app.get("/")
def root():
    return {"message": "Student Record API"}


@app.post("/students", response_model=Student, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate):
    global next_id
    student = Student(id=next_id, **payload.dict())
    students[next_id] = student
    next_id += 1
    return student


@app.get("/students", response_model=list[Student])
def get_students():
    return list(students.values())


@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int):
    student = students.get(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}", response_model=Student)
def update_student(student_id: int, payload: StudentUpdate):
    student = students.get(student_id)
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    updates = payload.dict(exclude_unset=True)
    updated = Student(id=student_id, **{**student.dict(), **updates})
    students[student_id] = updated
    return updated


@app.delete("/students/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")
    del students[student_id]



 