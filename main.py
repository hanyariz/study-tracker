from fastapi import FastAPI, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select, func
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

#This is the database table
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
    with Session(engine) as db:
        query = select(StudySessionRecord)
        if subject is not None:
            query = query.where(func.lower(StudySessionRecord.subject) == subject.lower())
        records = db.exec(query).all()
        return {"total_sessions": len(records), "logs": records}

# Route 2: View a study session with that given id
@app.get("/sessions/{session_id}")
def get_session(session_id: int):
    with Session(engine) as db:
        #look up a row
        record = db.get(StudySessionRecord, session_id)
        if record is None:
            raise HTTPException(status_code=404, detail= 'Session not found, sorry :(')
    return {"data" : record}

# Route 3: Calculate total study hours logged
@app.get("/total-hours")
def get_total_hours():
    with Session(engine) as db:
        records = db.exec(select(StudySessionRecord)).all()
        total = sum(record.hours for record in records)
        return {
            "total_sessions": len(records), #counts how many rows come back
            "total_hours": total, #sum
            "message": f"You have studied for {total} hours so far! Keep going girlie!"
        }

# Route 7: View how many hours you studied for a specifc subject
@app.get("/stats")
def get_stats():
    with Session(engine) as db:
        records = db.exec(select(StudySessionRecord)).all()
        totals = {}
        for record in records: 
            subject = record.subject.lower()
            if subject in totals:
                totals[subject] += record.hours
            else:
                totals[subject] = record.hours
        return totals
            

# Route 4: Add a new study session
#Changed the post route so new sessions get saved into the real databse instead of JSON
@app.post("/sessions")
def add_session(study_session: StudySession):
    #turns the users input into a table row (no id yet)
    record = StudySessionRecord.model_validate(study_session)
    with Session(engine) as db:
        db.add(record)
        db.commit()
        #reloads the row so it now has the id the database picked
        db.refresh(record)
        return {"message": "Study session logged successfully!", "data": record}

# Route 5: Delete a study session with that given id
@app.delete("/sessions/{session_id}")
def delete_session(session_id: int):
    with Session(engine) as db:
        record = db.get(StudySessionRecord, session_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Session not found")
        else:
            db.delete(record)
            db.commit()
    return {"message": f"study Session {record} successfully deleted"}

# Route 6: Update a study session with that given id
@app.put("/sessions/{session_id}")
def update_session(session_id: int, study_session: StudySession) :
    with Session(engine) as db:
        record = db.get(StudySessionRecord, session_id)
        if record is None:    
            raise HTTPException(status_code=404, detail= 'Session not found, sorry :(')
        #new data is in our parameter
        record.sqlmodel_update(study_session.model_dump()) 
        db.add(record)
        db.commit()
        db.refresh(record)
    return {"message" : f"Your session {record} is successfully updated!"}