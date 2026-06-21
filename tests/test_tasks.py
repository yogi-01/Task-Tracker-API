def create_project(client, headers, name="Test Project"):
    response = client.post("/projects", json={"name": name}, headers=headers)
    return response.json()["id"]


def test_create_task_success(client, auth_headers):
    project_id = create_project(client, auth_headers)

    response = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Set up CI pipeline", "description": "GitHub Actions for tests"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Set up CI pipeline"
    assert data["status"] == "todo"
    assert data["project_id"] == project_id


def test_non_member_cannot_create_task(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)

    response = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Sneaky task"},
        headers=other_auth_headers,
    )

    assert response.status_code == 403


def test_viewer_cannot_create_task(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "viewer"},
        headers=auth_headers,
    )

    response = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Should be blocked"},
        headers=other_auth_headers,
    )

    assert response.status_code == 403


def test_viewer_can_read_tasks(client, auth_headers, other_auth_headers):
    project_id = create_project(client, auth_headers)
    other_user_id = client.get("/auth/me", headers=other_auth_headers).json()["id"]

    client.post(
        f"/projects/{project_id}/members",
        json={"user_id": other_user_id, "role": "viewer"},
        headers=auth_headers,
    )
    client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Visible task"},
        headers=auth_headers,
    )

    response = client.get(f"/projects/{project_id}/tasks", headers=other_auth_headers)

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_task_status(client, auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Task to update"},
        headers=auth_headers,
    ).json()["id"]

    response = client.patch(
        f"/projects/{project_id}/tasks/{task_id}",
        json={"status": "in_progress"},
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "in_progress"
    assert data["title"] == "Task to update"


def test_partial_update_does_not_clear_other_fields(client, auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "Original Title", "description": "Original description"},
        headers=auth_headers,
    ).json()["id"]

    client.patch(
        f"/projects/{project_id}/tasks/{task_id}",
        json={"status": "done"},
        headers=auth_headers,
    )

    response = client.get(f"/projects/{project_id}/tasks/{task_id}", headers=auth_headers)
    data = response.json()
    assert data["description"] == "Original description"


def test_delete_task(client, auth_headers):
    project_id = create_project(client, auth_headers)
    task_id = client.post(
        f"/projects/{project_id}/tasks",
        json={"title": "To delete"},
        headers=auth_headers,
    ).json()["id"]

    delete_response = client.delete(f"/projects/{project_id}/tasks/{task_id}", headers=auth_headers)
    assert delete_response.status_code == 204

    get_response = client.get(f"/projects/{project_id}/tasks/{task_id}", headers=auth_headers)
    assert get_response.status_code == 404


def test_filter_tasks_by_status(client, auth_headers):
    project_id = create_project(client, auth_headers)

    todo_id = client.post(
        f"/projects/{project_id}/tasks", json={"title": "Todo task"}, headers=auth_headers
    ).json()["id"]
    done_id = client.post(
        f"/projects/{project_id}/tasks", json={"title": "Done task"}, headers=auth_headers
    ).json()["id"]
    client.patch(
        f"/projects/{project_id}/tasks/{done_id}", json={"status": "done"}, headers=auth_headers
    )

    response = client.get(f"/projects/{project_id}/tasks?status=done", headers=auth_headers)

    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["id"] == done_id


def test_pagination_limit_and_cursor(client, auth_headers):
    project_id = create_project(client, auth_headers)

    task_ids = []
    for i in range(5):
        task_id = client.post(
            f"/projects/{project_id}/tasks",
            json={"title": f"Task {i}"},
            headers=auth_headers,
        ).json()["id"]
        task_ids.append(task_id)

    first_page = client.get(f"/projects/{project_id}/tasks?limit=2", headers=auth_headers).json()
    assert len(first_page) == 2
    assert [t["id"] for t in first_page] == task_ids[:2]

    cursor = first_page[-1]["id"]
    second_page = client.get(
        f"/projects/{project_id}/tasks?limit=2&cursor={cursor}", headers=auth_headers
    ).json()
    assert len(second_page) == 2
    assert [t["id"] for t in second_page] == task_ids[2:4]