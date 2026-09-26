from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# Temporary storage for study logs (resets when server stops)
study_logs = []
next_id = 1

# This defines what structure a study log must have
class StudySession(BaseModel):
    subject: str
    hours: float = Field(..., gt=0, description="Hours must be greater than 0")

# Home route
@app.get("/")
def home():
    return {"message": "Welcome to Hanya's personal study tracker API!"}

# Route 1: View all saved study sessions
@app.get("/sessions")
def get_sessions():
    return {"total_sessions": len(study_logs), "logs": study_logs}

# Route 2: View a study sessions with that given id
@app.get("/sessions/{session_id}")
def get_session(session_id: int):
    for log in study_logs:
        if log["id"] == session_id:
            return {"data" : log}
    raise HTTPException(status_code=404, detail="Session not found")

# Route 3: Calculate total study hours logged
@app.get("/total-hours")
def get_total_hours():
    total = sum(log["hours"] for log in study_logs)
    return {
        "total_sessions": len(study_logs),
        "total_hours": total,
        "message": f"You have studied for {total} hours so far! Keep it up!"
    }

# Route 4: Add a new study session with that given id
@app.post("/sessions")
def add_session(session: StudySession):
    global next_id
    new_session = session.model_dump()
    new_session["id"] = next_id
    next_id += 1
    study_logs.append(new_session)
    return {"message": "Study session logged successfully!", "data": new_session} 

#Route 5: Delete a study session with that given id
@app.delete("/sessions/{session_id}")
def delete_session(session_id: int):
    for log in study_logs:
        if log["id"] == session_id:
            study_logs.remove(log)
            return {'message': "Session deleted!", "data": log}
    raise HTTPException(status_code=404, detail="Session not found")

#Route 6: Update a study session with that given id
@app.put("/sessions/{session_id}")
def update_session(session_id: int, session: StudySession) :
    for log in study_logs:
        if log["id"] == session_id:
            log["subject"] = session.subject
            log["hours"] = session.hours
            return {'message' : "Your session has been updated!", 'data': log}
    raise HTTPException(status_code=404, detail= 'Session not found, sorry :()')

