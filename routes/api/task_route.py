import app
@app.get("/tasks")
def get_tasks():
    return {"message": "Hello from the task route!"}