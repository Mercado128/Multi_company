from tests.conftest import register_user, login_user


def test_create_and_list_projects(client):
    register_user(client)
    token = login_user(client)

    c = client.post("/companies", headers={"Authorization": f"Bearer {token}"}, json={"name": "ACME"})
    company_id = c.get_json()["id"]

    p = client.post(
        "/projects",
        headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company_id)},
        json={"name": "Proj 1", "description": "desc"},
    )
    assert p.status_code == 201

    lst = client.get("/projects", headers={"Authorization": f"Bearer {token}", "X-Company-Id": str(company_id)})
    assert lst.status_code == 200
    assert len(lst.get_json()["projects"]) == 1
