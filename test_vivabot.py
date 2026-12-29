"""Run with: python -m pytest"""
import io

import pytest
from fastapi.testclient import TestClient

import check_marking
import vivabot as v

client = TestClient(v.app)


@pytest.fixture(autouse=True)
def no_ai(monkeypatch):
    for name in ("VIVABOT_API_KEY", "VIVABOT_BASE_URL", "VIVABOT_MODEL"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def ai(monkeypatch):
    monkeypatch.setenv("VIVABOT_API_KEY", "test")
    monkeypatch.setenv("VIVABOT_BASE_URL", "http://ai.invalid/v1")
    monkeypatch.setenv("VIVABOT_MODEL", "test")


def start(count=5):
    reply = client.post(f"/api/start?kind=sample&count={count}")
    assert reply.status_code == 200, reply.text
    return reply.json()


def test_every_question_comes_from_its_page():
    pages = v.tidy(v.read_pages((v.HERE / "sample_notes.pdf").read_bytes(), "pdf"))
    items = v.make_questions(pages)
    assert len(items) >= 15
    for item in items:
        assert item["quote"] in " ".join(pages[item["page"] - 1]["sentences"])


def test_whole_viva():
    viva = start(5)
    assert len(viva["questions"]) == 5
    assert len({q["page"] for q in viva["questions"]}) == 5      # spread over the notes
    first = client.post("/api/answer", json={"session": viva["session"], "index": 0, "answer": ""}).json()
    assert first["score"] == 0 and first["verdict"] == "not yet"
    again = client.post("/api/answer", json={"session": viva["session"], "index": 0, "answer": first["quote"]}).json()
    assert again["score"] == 1 and again["verdict"] == "good"


def test_wrong_answers_are_never_called_good():
    table = check_marking.run(show=False)
    assert table["not yet"]["good"] == 0
    assert table["good"]["not yet"] == 0


def test_warns_about_not():
    item = {"quote": "Erosion shrinks bright objects.", "words": ["shrinks", "bright", "objects"]}
    assert v.mark_by_words(item, "It does not shrink bright objects")["note"]
    assert not v.mark_by_words(item, "It shrinks bright objects")["note"]


def test_reads_powerpoint():
    from pptx import Presentation
    deck, out = Presentation(), io.BytesIO()
    slide = deck.slides.add_slide(deck.slide_layouts[1])
    slide.shapes.title.text = "Stacks"
    slide.placeholders[1].text = "A stack is a list where the last item added is the first one removed."
    deck.save(out)
    pages = v.tidy(v.read_pages(out.getvalue(), "pptx"))
    assert v.make_questions(pages)[0]["question"] == "What is a stack?"


@pytest.mark.parametrize("kind, data", [("pdf", b"not a pdf"), ("exe", b"x"), ("txt", b"too short")])
def test_bad_files_get_a_clear_message(kind, data):
    reply = client.post(f"/api/start?kind={kind}", content=data)
    assert reply.status_code == 400 and reply.json()["detail"]


def test_unknown_session():
    assert client.post("/api/answer", json={"session": "x", "index": 0, "answer": "a"}).status_code == 404


def test_ai_questions_need_a_real_quote(ai, monkeypatch):
    real = "An edge is a place where the brightness of an image changes sharply."
    base = {"question": "What is an edge?", "answer": real, "points": ["place", "brightness changes sharply"]}
    monkeypatch.setattr(v, "ask_ai", lambda prompt: [
        base | {"page": 4, "quote": real}, base | {"page": 2, "quote": real},
        base | {"page": 4, "quote": "An invented sentence that is not in the notes."}])
    pages = v.tidy(v.read_pages((v.HERE / "sample_notes.pdf").read_bytes(), "pdf"))
    assert [i["page"] for i in v.ai_questions(pages, 5)] == [4]


def test_works_when_the_ai_fails(ai):
    viva = start(3)                       # the address does not exist
    assert viva["by"] == "rules" and viva["warning"] and len(viva["questions"]) == 3


def test_ai_marking(ai, monkeypatch):
    item = {"question": "q", "points": ["a", "b"]}
    monkeypatch.setattr(v, "ask_ai", lambda prompt: {"covered": [0, 7], "feedback": "Add b."})
    assert v.mark_by_ai(item, "x") == {"score": 0.5, "verdict": "partly", "note": "Add b.", "by": "ai",
                                       "covered": ["a"], "missed": ["b"]}
