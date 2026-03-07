import random

def _auth(client, role="teacher"):
    r = random.randint(1, 99999)
    client.post("/api/auth/register", json={
        "email": f"t{r}@t.com", "username": f"t{r}", "password": "pass", "role": role
    })
    resp = client.post("/api/auth/login", json={"email": f"t{r}@t.com", "password": "pass"})
    return resp.json()["access_token"]

def test_create_classroom(client):
    token = _auth(client, "teacher")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 201
    assert "access_code" in resp.json()
    assert len(resp.json()["access_code"]) == 6

def test_join_classroom(client):
    t_token = _auth(client, "teacher")
    s_token = _auth(client, "student")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {t_token}"})
    code = resp.json()["access_code"]
    join_resp = client.post("/api/classroom/join", json={"access_code": code}, headers={"Authorization": f"Bearer {s_token}"})
    assert join_resp.status_code == 200

def test_get_classroom_students(client):
    t_token = _auth(client, "teacher")
    s_token = _auth(client, "student")
    resp = client.post("/api/teacher/classroom", json={"name": "History 101"}, headers={"Authorization": f"Bearer {t_token}"})
    code = resp.json()["access_code"]
    cid = resp.json()["id"]
    client.post("/api/classroom/join", json={"access_code": code}, headers={"Authorization": f"Bearer {s_token}"})
    detail = client.get(f"/api/teacher/classroom/{cid}", headers={"Authorization": f"Bearer {t_token}"})
    assert detail.status_code == 200
    assert len(detail.json()["students"]) == 1
