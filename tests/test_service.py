import json
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

import service


@pytest.fixture
def base_url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), service.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


def test_health_reports_the_version(base_url, monkeypatch):
    monkeypatch.setattr(service, "VERSION", "abc123")
    with urlopen(f"{base_url}/health") as reply:
        assert reply.headers["Content-Type"] == "application/json"
        assert json.load(reply) == {"status": "ok", "version": "abc123"}


def test_ask_gives_the_known_answer(base_url):
    with urlopen(f"{base_url}/ask?q=What+do+threads+of+the+same+process+share%3F") as reply:
        body = json.load(reply)
    assert body["answer"].startswith("Threads of the same process share code, data and open files")
    assert body["sources"][0] == "thread.txt"


def test_question_outside_the_notes_is_not_answered():
    status, body = service.respond("/ask?q=What+is+the+capital+of+Canada%3F")
    assert (status, body) == (200, {"answer": "I don't know", "sources": []})


@pytest.mark.parametrize("path", ["/ask", "/ask?q=", "/ask?q=%20"])
def test_empty_question_is_a_bad_request(path):
    assert service.respond(path)[0] == 400


def test_unknown_path_is_not_found(base_url):
    with pytest.raises(HTTPError) as error:
        urlopen(f"{base_url}/nothing")
    assert error.value.code == 404


def test_weak_but_correct_match_is_still_answered():
    # This failed when MIN_SCORE was 0.3, and no other test noticed
    _, body = service.respond("/ask?q=What+information+is+stored+in+a+PCB%3F")
    assert "Process Control Block" in body["answer"]


def test_k_limits_the_number_of_sources():
    path = "/ask?q=What+do+threads+of+the+same+process+share%3F"
    assert len(service.respond(path)[1]["sources"]) > 1
    assert service.respond(path + "&k=1")[1]["sources"] == ["thread.txt"]


@pytest.mark.parametrize("k", ["0", "-1", "abc", "1.5"])
def test_bad_k_is_a_bad_request(k):
    assert service.respond(f"/ask?q=thread&k={k}")[0] == 400
