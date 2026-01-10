import sqlite3
import secrets
from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uvicorn
import os
import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

app = FastAPI()
templates = Jinja2Templates(directory=resource_path("templates"))

# Database Setup
DB_FILE = "contest.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS participants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT,
                    roll_no TEXT UNIQUE,
                    clan_name TEXT,
                    team_leader TEXT
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    participant_id INTEGER,
                    timestamp TEXT,
                    application TEXT,
                    window_title TEXT,
                    FOREIGN KEY(participant_id) REFERENCES participants(id)
                )''')
    conn.commit()
    conn.close()

init_db()

# Models
class Participant(BaseModel):
    full_name: str
    roll_no: str
    clan_name: str
    team_leader: str

class LogEntry(BaseModel):
    participant_id: int
    application: str
    window_title: str

# Security
security = HTTPBasic()

def get_current_username(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, "admin")
    correct_password = secrets.compare_digest(credentials.password, "admin")
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

# API Endpoints

@app.post("/register")
def register(participant: Participant):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO participants (full_name, roll_no, clan_name, team_leader) VALUES (?, ?, ?, ?)",
                  (participant.full_name, participant.roll_no, participant.clan_name, participant.team_leader))
        conn.commit()
        user_id = c.lastrowid
        return {"id": user_id, "message": "Registration successful"}
    except sqlite3.IntegrityError:
        # If roll_no exists, fetch the ID
        c.execute("SELECT id FROM participants WHERE roll_no = ?", (participant.roll_no,))
        row = c.fetchone()
        if row:
            return {"id": row[0], "message": "User already registered. ID retrieved."}
        raise HTTPException(status_code=400, detail="Registration failed")
    finally:
        conn.close()

@app.post("/log")
def log_activity(entry: LogEntry):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO logs (participant_id, timestamp, application, window_title) VALUES (?, ?, ?, ?)",
              (entry.participant_id, timestamp, entry.application, entry.window_title))
    conn.commit()
    conn.close()
    return {"status": "logged"}

@app.get("/api/participants")
def get_participants(username: str = Depends(get_current_username)):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM participants")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/api/logs/{participant_id}")
def get_logs(participant_id: int, username: str = Depends(get_current_username)):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM logs WHERE participant_id = ? ORDER BY id DESC", (participant_id,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/", response_class=HTMLResponse)
def admin_dashboard(request: Request, username: str = Depends(get_current_username)):
    return templates.TemplateResponse("admin.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
