from __future__ import annotations

from contextlib import asynccontextmanager
from enum import Enum

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine, get_db
from models import Candidate
from seed import seed_if_empty


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(title="Candidate Management API", lifespan=lifespan)


class CandidateStatus(str, Enum):
    applied = "applied"
    interview = "interview"
    selected = "selected"
    rejected = "rejected"


class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    skill: str
    status: CandidateStatus


class StatusUpdate(BaseModel):
    status: CandidateStatus


class CandidateResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    name: str
    email: EmailStr
    skill: str
    status: CandidateStatus


def _to_response(row: Candidate) -> CandidateResponse:
    return CandidateResponse(
        id=row.id,
        name=row.name,
        email=row.email,
        skill=row.skill,
        status=CandidateStatus(row.status),
    )


@app.post("/candidates", response_model=CandidateResponse, status_code=201)
def create_candidate(body: CandidateCreate, db: Session = Depends(get_db)) -> CandidateResponse:
    row = Candidate(
        name=body.name,
        email=str(body.email),
        skill=body.skill,
        status=body.status.value,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _to_response(row)


@app.get("/candidates", response_model=list[CandidateResponse])
def list_candidates(
    status: CandidateStatus | None = None,
    db: Session = Depends(get_db),
) -> list[CandidateResponse]:
    stmt = select(Candidate).order_by(Candidate.id)
    if status is not None:
        stmt = stmt.where(Candidate.status == status.value)
    rows = db.scalars(stmt).all()
    return [_to_response(r) for r in rows]


@app.put("/candidates/{candidate_id}/status", response_model=CandidateResponse)
def update_candidate_status(
    candidate_id: int,
    body: StatusUpdate,
    db: Session = Depends(get_db),
) -> CandidateResponse:
    row = db.get(Candidate, candidate_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    row.status = body.status.value
    db.commit()
    db.refresh(row)
    return _to_response(row)
