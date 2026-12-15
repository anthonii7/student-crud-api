from fastapi import FastAPI

from app.database import Base, engine
from app.models import student  # imported so Base knows about the Student table
from app.routers import students

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student CRUD API", description="Full CRUD for students with SQLAlchemy")

app.include_router(students.router)


@app.get("/")
def root():
    return {"app": "Student CRUD API", "docs": "/docs"}
