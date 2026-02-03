from tests.conftest import register_user, login_user


def test_create_company_and_list(client):
    register_user(client)
    token = login_user(client)

    c = client.post("/companies", headers={"Authorization": f"Bearer {token}"}, json={"name": "ACME"})
    assert c.status_code == 201
    company_id = c.get_json()["id"]

    lst = client.get("/companies", headers={"Authorization": f"Bearer {token}"})
    assert lst.status_code == 200
    companies = lst.get_json()["companies"]
    assert any(x["id"] == company_id for x in companies)
