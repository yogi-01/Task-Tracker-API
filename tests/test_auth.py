def test_register_user_success(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "password": "securepassword123",
            "full_name": "Alice Test",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["full_name"] == "Alice Test"
    assert "id" in data
    assert "hashed_password" not in data
    assert "password" not in data


def test_register_duplicate_email_fails(client):
    client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "password123"},
    )

    response = client.post(
        "/auth/register",
        json={"email": "bob@example.com", "password": "differentpassword"},
    )

    assert response.status_code == 400


def test_register_missing_password_fails(client):
    response = client.post(
        "/auth/register",
        json={"email": "incomplete@example.com"},
    )

    assert response.status_code == 422


def test_login_success(client):
    client.post(
        "/auth/register",
        json={"email": "carol@example.com", "password": "mypassword123"},
    )

    response = client.post(
        "/auth/login",
        json={"email": "carol@example.com", "password": "mypassword123"},
    )

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password_fails(client):
    client.post(
        "/auth/register",
        json={"email": "dave@example.com", "password": "correctpassword"},
    )

    response = client.post(
        "/auth/login",
        json={"email": "dave@example.com", "password": "wrongpassword"},
    )

    assert response.status_code == 401


def test_login_nonexistent_user_fails(client):
    response = client.post(
        "/auth/login",
        json={"email": "ghost@example.com", "password": "anything"},
    )

    assert response.status_code == 401