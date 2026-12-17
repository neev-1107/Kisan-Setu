from datetime import datetime, timedelta, timezone
import logging
from fastapi import APIRouter, FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from . import models
from .config import CORS_ORIGINS
from .db import Base, engine, get_db
from .engine import Rule, evaluate
from .errors import setup_errors

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
app = FastAPI(title="Kisan Setu API", version="0.1.0")
setup_errors(app)
# added after setup_errors so CORS headers are also present on error replies
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type"])
api = APIRouter(prefix="/api/v1")
Base.metadata.create_all(engine)
LANGS = {"en", "hi", "pa"}
IST = timezone(timedelta(hours=5, minutes=30))  # India time

class Profile(BaseModel):
    """Minimum facts only. No Aadhaar, bank details or OTPs, ever."""
    state: str = "PB"
    owns_land: bool | None = None
    pays_income_tax: bool | None = None
    govt_employee: bool | None = None
    has_ration_card: bool | None = None
    wants_machinery: bool | None = None

def pick(scheme, lang):
    t = {x.lang: x for x in scheme.translations}
    return t.get(lang) or t.get("en")

def visible(db: Session, state: str):
    today = datetime.now(IST).date()
    q = select(models.Scheme).where(models.Scheme.status == "verified",
        or_(models.Scheme.state_code == state, models.Scheme.state_code.is_(None)),
        or_(models.Scheme.deadline.is_(None), models.Scheme.deadline >= today))  # hide past deadlines
    return db.scalars(q).all()

@app.get("/health")
def health(): return {"ok": True}

@api.get("/schemes")
def schemes(state: str = "PB", lang: str = Query("en"), db: Session = Depends(get_db)):
    lang = lang if lang in LANGS else "en"
    out = []
    for s in visible(db, state):
        t = pick(s, lang)
        if t is None:  # no text to show, so skip instead of crashing
            continue
        out.append({"slug": s.slug, "name": t.name, "summary": t.summary, "official_url": s.official_url,
                    "last_verified_at": s.last_verified_at})
    return out

@api.post("/match")
def match(profile: Profile, lang: str = "en", db: Session = Depends(get_db)):
    lang = lang if lang in LANGS else "en"
    facts = profile.model_dump()
    order = {"likely": 0, "maybe": 1, "unlikely": 2}
    out = []
    for s in visible(db, profile.state):
        verdict, res = evaluate([Rule(r.field, r.op, r.value, r.label) for r in s.rules], facts)
        t = pick(s, lang)
        if t is None:  # no text to show, so skip instead of crashing
            continue
        out.append({"slug": s.slug, "name": t.name, "summary": t.summary, "verdict": verdict,
            "official_url": s.official_url, "last_verified_at": s.last_verified_at,
            "criteria": [{"label": r.label.get(lang) or r.label.get("en"), "state": st} for r, st in res],
            "documents": [d.label.get(lang) or d.label.get("en") for d in s.documents]})
    return sorted(out, key=lambda x: order[x["verdict"]])

app.include_router(api)
