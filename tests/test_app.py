import pytest
from app import create_app, db
from config import TestConfig

@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.test_client() as c:
        yield c

def register(c):
    return c.post("/register", data={"username": "king", "email": "k@x.com", "password": "password123", "confirm": "password123"}, follow_redirects=True)

def test_landing(client): assert client.get("/").status_code == 200
def test_protected_redirects(client): assert client.get("/dashboard").status_code == 302
def test_register_login_logout(client):
    assert b"Hi, king" in register(client).data
    client.post("/logout"); assert client.get("/dashboard").status_code == 302
    r = client.post("/login", data={"email": "k@x.com", "password": "password123"}, follow_redirects=True)
    assert b"Hi, king" in r.data
def test_generate_fallback_is_labelled_and_saved(client):
    register(client)
    r = client.post("/generate", data={"ingredients": ["egg", "tomato"], "diet": "Vegetarian", "cuisine": "Any Cuisine",
                                       "time": "15–30 minutes", "difficulty": "Easy"}, follow_redirects=True)
    assert b"Template recipe" in r.data
    assert b"Egg" in client.get("/history/?q=egg").data
    assert b"Egg" not in client.get("/history/?q=zzz").data
def test_favourite_toggle(client):
    register(client)
    client.post("/generate", data={"ingredients": ["rice"], "diet": "Vegan", "cuisine": "Any Cuisine", "time": "15–30 minutes", "difficulty": "Easy"})
    client.post("/favourites/toggle/1"); assert b"Rice" in client.get("/favourites/").data
    client.post("/favourites/toggle/1"); assert b"Nothing saved" in client.get("/favourites/").data
def test_history_delete_authorization(client):
    register(client)
    client.post("/generate", data={"ingredients": ["rice"], "diet": "Vegan", "cuisine": "Any Cuisine", "time": "15–30 minutes", "difficulty": "Easy"})
    client.post("/logout")
    client.post("/register", data={"username": "bob", "email": "b@x.com", "password": "password123", "confirm": "password123"})
    assert client.post("/history/delete/1").status_code == 403
