from fastapi import FastAPI, HTTPException
from models import StudySession, StudySessionRecord
from sqlmodel import Session, select, func
from database import engine
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Home route
@app.get("/")
def home():
    return FileResponse("static/index.html")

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
#Changed the post route so new sessions get saved into the real databse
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
    return {"message" : f"Your session {record} is successfully updated!", "data" : record}