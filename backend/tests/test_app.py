from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models
from app.db import Base, get_db
from app.engine import Rule, eval_rule, evaluate
from app.main import app


def R(f, o, v): return Rule(f, o, v, {"en": f})

def test_rule_states():
    assert eval_rule(R("a", "eq", True), {"a": True}) == "met"
    assert eval_rule(R("a", "eq", True), {"a": False}) == "not_met"
    assert eval_rule(R("a", "eq", True), {}) == "unclear"
    assert eval_rule(R("a", "lte", 5), {"a": 3}) == "met"

def test_unknown_operator_raises():
    with pytest.raises(ValueError):
        eval_rule(R("a", "like", 1), {"a": 1})

def test_verdicts():
    rules = [R("a", "eq", True), R("b", "eq", False)]
    assert evaluate(rules, {"a": True, "b": False})[0] == "likely"
    assert evaluate(rules, {"a": True})[0] == "maybe"
    assert evaluate(rules, {"a": False})[0] == "unlikely"   # one failure outweighs unknowns
    assert evaluate([], {})[0] == "maybe"

@pytest.fixture
def client():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(eng)
    S = sessionmaker(bind=eng)
    with S() as db:
        def add(slug, status, state, deadline=None, has_text=True):
            s = models.Scheme(slug=slug, level="state", state_code=state, status=status, deadline=deadline,
                              official_url="https://example.gov.in")
            if has_text:
                s.translations = [models.SchemeTranslation(lang="en", name=slug, summary="x")]
            s.rules = [models.SchemeRule(field="owns_land", op="eq", value=True, label={"en": "Owns land"})]
            db.add(s)
        add("verified-pb", "verified", "PB")
        add("draft-pb", "draft", "PB")
        add("verified-hr", "verified", "HR")
        add("expired-pb", "verified", "PB", deadline=date(2000, 1, 1))
        add("no-text-pb", "verified", "PB", has_text=False)
        db.commit()
    def override():
        with S() as db:
            yield db
    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_only_verified_schemes_for_state(client):
    names = [s["slug"] for s in client.get("/api/v1/schemes?state=PB").json()]
    assert names == ["verified-pb"]

def test_match_explains_criteria(client):
    r = client.post("/api/v1/match", json={"state": "PB", "owns_land": False}).json()
    assert r[0]["verdict"] == "unlikely" and r[0]["criteria"][0]["state"] == "not_met"

def test_match_hides_expired_and_textless_schemes(client):
    r = client.post("/api/v1/match", json={"state": "PB"})
    assert r.status_code == 200
    assert [s["slug"] for s in r.json()] == ["verified-pb"]

def test_errors_have_one_shape(client):
    r = client.post("/api/v1/match", json={"owns_land": "banana"})
    assert r.status_code == 422
    assert r.json()["error"]["message"] == "Invalid input"
    assert r.json()["error"]["request_id"] == r.headers["X-Request-ID"]
    assert client.get("/nope").json()["error"]["message"] == "Not Found"
