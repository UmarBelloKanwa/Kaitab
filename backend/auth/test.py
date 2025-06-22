from fastapi.testclient import TestClient
from ..app import app

client = TestClient(app=app)

def url(point: str) -> str: return f"http://127.0.0.1:8080/api/auth/{point}"

def test_set_contact():
    response = client.post(
        url=url('/signup/contact'),
        json={"contact" : "umarbellokanwa@gmail.com", "contact_type": "email"}
    )
    print(response.json())
    