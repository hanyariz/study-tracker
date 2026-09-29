from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session
from datetime import date
import json
import os

app = FastAPI()

# Temporary storage for study logs (resets when server stops)
study_logs = []
DATA_FILE = "sessions.json"

 #check whether the file exist
if os.path.exists(DATA_FILE):
    with open(DATA_FILE,"r") as f:
        study_logs = json.load(f) 

#find the biggest ID so new sessions continue from there
highest = 0
for log in study_logs:
    if log["id"] > highest:
        highest = log["id"]
next_id = highest + 1

#opens the file for writing and creates it if it doesnt exist yet
def save_logs():    
    with open(DATA_FILE, "w") as f:
        #writes your lost into the file as JSON text
        json.dump(study_logs, f, indent =2)

# This defines what structure a study log must have
class StudySession(SQLModel):
    subject: str
    hours: float = Field(..., gt=0, description="Hours must be greater than 0")
    study_date: date = Field(default_factory=date.today)
    study_notes: str | None = None

class StudySessionRecord(StudySession, table=True):
    id : int | None = Field(default=None, primary_key=True)

#sets up the connection to your database
#sqlite:///study.db means "use SQLite, with a file called study.db in this folder.
engine = create_engine("sqlite:///study.db")
SQLModel.metadata.create_all(engine)

# Home route
@app.get("/")
def home():
    return {"message": "Welcome to Hanya's personal study tracker API!"}

# Route 1: View all saved study sessions
@app.get("/sessions")
def get_sessions(subject: str | None = None):
    if subject is None:
        return {"total_sessions": len(study_logs), "logs": study_logs}
    matches = []
    for log in study_logs:
        if log["subject"].lower() == subject.lower():
            matches.append(log)
    return {"total_sessions": len(matches), "logs": matches}

# Route 2: View a study session with that given id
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
# Route 7: View how many hours you studied for a specifc subject
@app.get("/stats")
def get_stats():
    totals = {}
    for log in study_logs: 
        subject = log["subject"].lower()
        if subject in totals:
            totals[subject] += log["hours"]
        else:
            totals[subject] = log["hours"]
    return totals
            

# Route 4: Add a new study session
@app.post("/sessions")
def add_session(session: StudySession):
    global next_id
    new_session = session.model_dump(mode="json")
    new_session["id"] = next_id
    next_id += 1
    study_logs.append(new_session)
    #calling JSON function
    save_logs()
    return {"message": "Study session logged successfully!", "data": new_session} 

# Route 5: Delete a study session with that given id
@app.delete("/sessions/{session_id}")
def delete_session(session_id: int):
    for log in study_logs:
        if log["id"] == session_id:
            study_logs.remove(log)
            save_logs()
            return {'message': "Session deleted!", "data": log}
    raise HTTPException(status_code=404, detail="Session not found")

# Route 6: Update a study session with that given id
@app.put("/sessions/{session_id}")
def update_session(session_id: int, session: StudySession) :
    for log in study_logs:
        if log["id"] == session_id:
            #instead of adding a line for each field, we can use the model_dump() method to update the log with the new session data
            log.update(session.model_dump(mode="json"))
            save_logs()
            return {'message' : "Your session has been updated!", 'data': log}
    raise HTTPException(status_code=404, detail= 'Session not found, sorry :(') 