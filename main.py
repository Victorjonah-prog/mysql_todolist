from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
import models
import time

app = FastAPI()

# Wait for database and create tables
def init_db():
    retries = 5
    while retries > 0:
        try:
            Base.metadata.create_all(bind=engine)
            print("Database connected!")
            break
        except Exception as e:
            print(f" Database not ready, retrying... ({retries} left)")
            retries -= 1
            time.sleep(3)

init_db()

# Get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Todo API is running"}

@app.post("/users")
def create_user(username: str, password: str, db: Session = Depends(get_db)):
    new_user = models.User(username=username, password=password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/tasks")
def create_task(title: str, description: str, user_id: int, db: Session = Depends(get_db)):
    new_task = models.Task(title=title, description=description, user_id=user_id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.get("/users/{user_id}/")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    return user


@app.get("/tasks/{task_id}/")
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    return task

@app.get("/users/{user_id}/tasks/")
def get_todo_by_user(user_id: int, db: Session = Depends(get_db)):
    tasks = db.query(models.Task).filter(models.Task.user_id == user_id).all()
    return tasks