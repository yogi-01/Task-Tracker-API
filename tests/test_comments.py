def create_project(client, headers, name="Test Project"):
    return client.post("/projects", json={"name": name}, headers=headers).json()["id"]


def create_task(client, headers, project_id, title="Test Task"):
    return client.post(
        f"/projects/{project_id}/tasks", json={"title": title}, headers=headers
    ).json()["id"]


def test_create_comment_success(client, auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)

    response = client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "Looking into this now"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Looking into this now"
    assert data["task_id"] == task_id


def test_viewer_cannot_post_comment(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "viewer"},
        headers=auth_headers,
    )

    response = client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "Should be blocked"},
        headers=other_auth_headers,
    )

    assert response.status_code == 403


def test_list_comments_ordered_by_creation(client, auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)

    client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "First comment"},
        headers=auth_headers,
    )
    client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "Second comment"},
        headers=auth_headers,
    )

    response = client.get(
        f"/projects/{project_id}/tasks/{task_id}/comments", headers=auth_headers
    )

    assert response.status_code == 200
    contents = [c["content"] for c in response.json()]
    assert contents == ["First comment", "Second comment"]


def test_author_can_delete_own_comment(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "member"},
        headers=auth_headers,
    )

    comment_id = client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "My own comment"},
        headers=other_auth_headers,
    ).json()["id"]

    response = client.delete(
        f"/projects/{project_id}/tasks/{task_id}/comments/{comment_id}",
        headers=other_auth_headers,
    )

    assert response.status_code == 204


def test_member_cannot_delete_others_comment(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "member"},
        headers=auth_headers,
    )

    comment_id = client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "Owner's comment"},
        headers=auth_headers,
    ).json()["id"]

    response = client.delete(
        f"/projects/{project_id}/tasks/{task_id}/comments/{comment_id}",
        headers=other_auth_headers,
    )

    assert response.status_code == 403


def test_admin_can_delete_any_comment(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = create_task(client, auth_headers, project_id)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "member"},
        headers=auth_headers,
    )

    comment_id = client.post(
        f"/projects/{project_id}/tasks/{task_id}/comments",
        json={"content": "Member's comment"},
        headers=other_auth_headers,
    ).json()["id"]

    response = client.delete(
        f"/projects/{project_id}/tasks/{task_id}/comments/{comment_id}",
        headers=auth_headers,
    )

    assert response.status_code == 204