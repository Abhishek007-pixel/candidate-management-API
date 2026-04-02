"""Synthetic candidates loaded when the SQLite DB has no rows."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Candidate

SYNTHETIC_CANDIDATES: list[dict[str, str]] = [
    {
        "name": "Aisha Khan",
        "email": "aisha.khan@example.com",
        "skill": "Python",
        "status": "applied",
    },
    {
        "name": "Marcus Chen",
        "email": "marcus.chen@example.com",
        "skill": "FastAPI",
        "status": "interview",
    },
    {
        "name": "Elena Rossi",
        "email": "elena.rossi@example.com",
        "skill": "Data Engineering",
        "status": "selected",
    },
    {
        "name": "James O'Neil",
        "email": "james.oneil@example.com",
        "skill": "DevOps",
        "status": "rejected",
    },
    {
        "name": "Priya Sharma",
        "email": "priya.sharma@example.com",
        "skill": "React",
        "status": "applied",
    },
    {
        "name": "Diego Alvarez",
        "email": "diego.alvarez@example.com",
        "skill": "Python",
        "status": "interview",
    },
    {
        "name": "Yuki Tanaka",
        "email": "yuki.tanaka@example.com",
        "skill": "Machine Learning",
        "status": "applied",
    },
    {
        "name": "Sofia Andersson",
        "email": "sofia.andersson@example.com",
        "skill": "SQL",
        "status": "selected",
    },
    {
        "name": "Oliver Wright",
        "email": "oliver.wright@example.com",
        "skill": "TypeScript",
        "status": "rejected",
    },
    {
        "name": "Amara Okonkwo",
        "email": "amara.okonkwo@example.com",
        "skill": "Python",
        "status": "interview",
    },
]


def seed_if_empty(db: Session) -> None:
    count = db.scalar(select(func.count()).select_from(Candidate)) or 0
    if count > 0:
        return
    for row in SYNTHETIC_CANDIDATES:
        db.add(Candidate(**row))
    db.commit()
