from sqlmodel import SQLModel, create_engine
from models import StudySessionRecord

#sets up the connection to your database
# sqlite:///study.db means use SQLite with a file called study.db in this folder
engine = create_engine("sqlite:///study.db")
SQLModel.metadata.create_all(engine)