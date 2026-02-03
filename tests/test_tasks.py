from tests.conftest import register_user, login_user


def test_create_task_and_complete(client):
    register_user(client)
    token = login_user(client)

    c = client.post("/companies", headers={"Authorization": f"Bearer {token}"}, json={"name": "ACME"})
    company_id = c.get_json()["id"]

    p = client.post(
        "/projects",
        headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company_id)},
        json={"name": "Proj 1"},
    )
    project_id = p.get_json()["id"]

    t = client.post(
        "/tasks",
        headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company_id)},
        json={"project_id": project_id, "title": "Task 1"},
    )
    assert t.status_code == 201
    task_id = t.get_json()["id"]

    done = client.post(
        f"/tasks/{task_id}/complete",
        headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company_id)},
    )
    assert done.status_code == 200
    assert done.get_json()["task"]["status"] == "done"
