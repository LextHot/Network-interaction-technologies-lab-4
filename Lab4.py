from enum import Enum
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import students_collection

class LabsChoices(str, Enum):
    Lab1 = 'LR1'
    Lab2 = 'LR2'
    Lab3 = 'LR3'
    Lab4 = 'LR4'

class Student(BaseModel):
    first_name: str
    second_name: str
    group: int
    completed_labs: list[LabsChoices] = []

class StudentWithID(Student):
    id: int

class StudentUpdate(BaseModel):
    first_name: str | None = None
    second_name: str | None = None
    group: int | None = None
    completed_labs: list[LabsChoices] | None = None

app = FastAPI(
    title="Labs API",
    description="Лабораторная работа №4: ЛР3 + MongoDB вместо SQLite"
)

# GET получение всего списка студентов
@app.get('/Students')
async def students() -> list[StudentWithID]:
    return await students_collection.find({}, {"_id": 0}).to_list(length=1000)

# GET получение студента по ID
@app.get('/Students/{student_id}')
async def student_with_id(student_id: int) -> StudentWithID:
    exact_student = await students_collection.find_one({"id": student_id}, {"_id": 0})
    if not exact_student:
        raise HTTPException(status_code=404, detail=f'Student with ID {student_id} not found')
    return exact_student


# POST создание новой записи студента
@app.post('/Students')
async def create_student(student_data: Student) -> StudentWithID:
    last_student = await students_collection.find_one(sort=[("id", -1)])
    new_id = (last_student["id"] + 1) if last_student else 1

    data = {
        "id": new_id,
        **student_data.model_dump()
    }
    await students_collection.insert_one(data)
    data.pop("_id", None)
    return data

# DELETE удаление студента по ID
@app.delete('/Students/{student_id}')
async def delete_student(student_id: int):
    result = await students_collection.delete_one({"id": student_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail=f'Student with ID {student_id} not found')
    return None

# PATCH изменение данных студента по ID
@app.patch('/Students/{student_id}')
async def update_student(student_id: int, student_update: StudentUpdate) -> StudentWithID:
    update_data = student_update.model_dump(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail='No fields provided for update')

    res = await students_collection.update_one({"id": student_id}, {"$set": update_data})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail=f'Student with ID {student_id} not found')

    exact_student = await students_collection.find_one({"id": student_id}, {"_id": 0})
    return exact_student