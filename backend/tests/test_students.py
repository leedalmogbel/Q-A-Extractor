import fitz
import os
import tempfile


def _create_pdf(text):
    path = os.path.join(tempfile.gettempdir(), "upload_test.pdf")
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text, fontsize=11)
    doc.save(path)
    doc.close()
    return path


def _register_and_login(client, role="student"):
    import random

    r = random.randint(1, 99999)
    client.post(
        "/api/auth/register",
        json={
            "email": f"u{r}@t.com",
            "username": f"u{r}",
            "password": "pass",
            "role": role,
        },
    )
    resp = client.post(
        "/api/auth/login", json={"email": f"u{r}@t.com", "password": "pass"}
    )
    return resp.json()["access_token"]


def test_upload_pdf(client):
    token = _register_and_login(client)
    pdf_path = _create_pdf(
        "The French Revolution began in 1789. It was a radical change."
    )
    with open(pdf_path, "rb") as f:
        resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert "pdf_id" in data
    assert "reviewer" in data
    os.unlink(pdf_path)


def test_get_reviewer(client):
    token = _register_and_login(client)
    pdf_path = _create_pdf(
        "Democracy refers to government by the people. The Revolution is defined as change."
    )
    with open(pdf_path, "rb") as f:
        upload_resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    pdf_id = upload_resp.json()["pdf_id"]
    resp = client.get(
        f"/api/student/reviewer/{pdf_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "overview" in resp.json()
    os.unlink(pdf_path)


def test_generate_and_submit_quiz(client):
    token = _register_and_login(client)
    text = "The French Revolution began in 1789. Napoleon Bonaparte rose to power. The Bastille was stormed. Louis XVI was king. Robespierre led the Terror. The Republic was established. Democracy refers to rule by people."
    pdf_path = _create_pdf(text)
    with open(pdf_path, "rb") as f:
        upload_resp = client.post(
            "/api/student/upload-pdf",
            files={"file": ("test.pdf", f, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
        )
    pdf_id = upload_resp.json()["pdf_id"]
    resp = client.post(
        "/api/student/generate-quiz",
        json={"pdf_id": pdf_id, "difficulty": "easy", "quiz_type": "multiple_choice"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert "quiz_id" in resp.json()
    os.unlink(pdf_path)
