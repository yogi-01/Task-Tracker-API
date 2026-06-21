def test_create_project_success(client, auth_headers):
    response = client.post(
        "/projects",
        json={"name": "Website Redesign", "description": "Rebuild the portfolio site"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Website Redesign"
    assert "id" in data


def test_create_project_requires_auth(client):
    response = client.post(
        "/projects",
        json={"name": "No Auth Project"},
    )

    assert response.status_code in (401, 403)


def test_creator_is_auto_admin_and_appears_in_list(client, auth_headers):
    create_response = client.post(
        "/projects",
        json={"name": "My Project"},
        headers=auth_headers,
    )
    project_id = create_response.json()["id"]

    list_response = client.get("/projects", headers=auth_headers)

    assert list_response.status_code == 200
    project_ids = [p["id"] for p in list_response.json()]
    assert project_id in project_ids


def test_non_member_cannot_access_project(client, auth_headers, other_auth_headers):
    create_response = client.post(
        "/projects",
        json={"name": "Private Project"},
        headers=auth_headers,
    )
    project_id = create_response.json()["id"]

    response = client.get(f"/projects/{project_id}", headers=other_auth_headers)

    assert response.status_code == 403


def test_non_admin_cannot_update_project(client, auth_headers, other_auth_headers):
    create_response = client.post(
        "/projects",
        json={"name": "Owner Only Project"},
        headers=auth_headers,
    )
    project_id = create_response.json()["id"]

    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "member"},
        headers=auth_headers,
    )

    response = client.patch(
        f"/projects/{project_id}",
        json={"name": "Hacked Name"},
        headers=other_auth_headers,
    )

    assert response.status_code == 403


def test_admin_can_update_project(client, auth_headers):
    create_response = client.post(
        "/projects",
        json={"name": "Original Name"},
        headers=auth_headers,
    )
    project_id = create_response.json()["id"]

    response = client.patch(
        f"/projects/{project_id}",
        json={"name": "Updated Name"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"


def test_delete_project_success(client, auth_headers):
    create_response = client.post(
        "/projects",
        json={"name": "To Be Deleted"},
        headers=auth_headers,
    )
    project_id = create_response.json()["id"]

    delete_response = client.delete(f"/projects/{project_id}", headers=auth_headers)
    assert delete_response.status_code == 204

    get_response = client.get(f"/projects/{project_id}", headers=auth_headers)
    assert get_response.status_code in (403, 404)