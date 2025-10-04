from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from uuid import uuid4
from fastapi.testclient import TestClient  

app = FastAPI()

users = []
courses = []
enrollments = []

class User(BaseModel):
    id: str
    name: str
    email: str
    is_active: bool = True

class Course(BaseModel):
    id: str
    title: str
    description: str
    is_open: bool = True

class Enrollment(BaseModel):
    id: str
    user_id: str
    course_id: str
    enrolled_date: str
    completed: bool = False

@app.post("/users/", response_model=User)
def create_user(user: User):
    user.id = str(uuid4())  # Create a unique ID
    users.append(user)
    return user

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: str):
    user = next((user for user in users if user.id == user_id), None)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=User)
def update_user(user_id: str, user: User):
    existing_user = next((u for u in users if u.id == user_id), None)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")
    existing_user.name = user.name
    existing_user.email = user.email
    existing_user.is_active = user.is_active
    return existing_user

@app.delete("/users/{user_id}")
def delete_user(user_id: str):
    global users
    users = [user for user in users if user.id != user_id]
    return {"msg": "User deleted"}

@app.post("/courses/", response_model=Course)
def create_course(course: Course):
    course.id = str(uuid4())
    courses.append(course)
    return course

@app.get("/courses/{course_id}", response_model=Course)
def get_course(course_id: str):
    course = next((course for course in courses if course.id == course_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

@app.put("/courses/{course_id}", response_model=Course)
def update_course(course_id: str, course: Course):
    existing_course = next((c for c in courses if c.id == course_id), None)
    if not existing_course:
        raise HTTPException(status_code=404, detail="Course not found")
    existing_course.title = course.title
    existing_course.description = course.description
    existing_course.is_open = course.is_open
    return existing_course

@app.delete("/courses/{course_id}")
def delete_course(course_id: str):
    global courses
    courses = [course for course in courses if course.id != course_id]
    return {"msg": "Course deleted"}

# --- Enrollment Endpoints ---
@app.post("/enrollments/", response_model=Enrollment)
def enroll_user(enrollment: Enrollment):
    user = next((u for u in users if u.id == enrollment.user_id), None)
    course = next((c for c in courses if c.id == enrollment.course_id), None)
    if not user or not course:
        raise HTTPException(status_code=404, detail="User or Course not found")

    if not user.is_active:
        raise HTTPException(status_code=400, detail="User is not active")
    if not course.is_open:
        raise HTTPException(status_code=400, detail="Course is closed for enrollment")

    if any(e for e in enrollments if e.user_id == enrollment.user_id and e.course_id == enrollment.course_id):
        raise HTTPException(status_code=400, detail="User already enrolled in this course")

    enrollment.id = str(uuid4())  
    enrollments.append(enrollment)
    return enrollment

@app.get("/enrollments/user/{user_id}", response_model=List[Enrollment])
def get_user_enrollments(user_id: str):
    return [e for e in enrollments if e.user_id == user_id]

@app.get("/enrollments/course/{course_id}", response_model=List[Enrollment])
def get_course_enrollments(course_id: str):
    return [e for e in enrollments if e.course_id == course_id]

@app.put("/enrollments/{enrollment_id}", response_model=Enrollment)
def mark_course_completed(enrollment_id: str):
    enrollment = next((e for e in enrollments if e.id == enrollment_id), None)
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    enrollment.completed = True
    return enrollment

# Test client setup
client = TestClient(app)


