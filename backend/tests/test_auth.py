def test_register_student(client):
    resp = client.post("/api/auth/register", json={
        "email": "student@test.com",
        "username": "student1",
        "password": "password123",
        "role": "student"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "student@test.com"
    assert data["role"] == "student"
    assert "id" in data

def test_register_duplicate_email(client):
    client.post("/api/auth/register", json={
        "email": "dup@test.com", "username": "user1", "password": "pass123", "role": "student"
    })
    resp = client.post("/api/auth/register", json={
        "email": "dup@test.com", "username": "user2", "password": "pass123", "role": "student"
    })
    assert resp.status_code == 400

def test_login_success(client):
    client.post("/api/auth/register", json={
        "email": "login@test.com", "username": "loginuser", "password": "pass123", "role": "teacher"
    })
    resp = client.post("/api/auth/login", json={
        "email": "login@test.com", "password": "pass123"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()

def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
        "email": "wrong@test.com", "username": "wronguser", "password": "pass123", "role": "student"
    })
    resp = client.post("/api/auth/login", json={
        "email": "wrong@test.com", "password": "wrongpass"
    })
    assert resp.status_code == 401

def test_get_me(client):
    client.post("/api/auth/register", json={
        "email": "me@test.com", "username": "meuser", "password": "pass123", "role": "student"
    })
    login_resp = client.post("/api/auth/login", json={
        "email": "me@test.com", "password": "pass123"
    })
    token = login_resp.json()["access_token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == "me@test.com"
