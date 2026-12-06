import re
from test_app import client, login

def test_access_lifecycle(client):
    csrf = login(client)
    path = client.post("/groups", data={"name":"Test","csrf":csrf}, follow_redirects=False).headers["location"]
    client.post(path+"/participants", data={"name":"<script>alert(1)</script>","csrf":csrf})
    page = client.post(path+"/access", data={"hours":4,"csrf":csrf})
    assert page.status_code == 200
    assert "<script>alert(1)</script>" not in page.text
    code = re.search(r"<code>([^<]+)</code>", page.text).group(1)
    assert code not in client.get(path).text
    response = client.post("/api/v1/access/exchange", json={"code":code})
    assert response.status_code == 200
    token = response.json()["token"]
    headers = {"Authorization":"Bearer "+token}
    assert client.get("/api/v1/access/session", headers=headers).status_code == 200
    client.post(path+"/access/revoke", data={"csrf":csrf})
    assert client.get("/api/v1/access/session", headers=headers).status_code == 401
    assert client.post("/api/v1/access/exchange", json={"code":code}).status_code == 401
