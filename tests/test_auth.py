from tests.conftest import register_user, login_user


def test_register_and_login(client):
    r = register_user(client)
    assert r.status_code == 201

    token = login_user(client)
    assert token

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.get_json()["email"] == "a@test.com"
