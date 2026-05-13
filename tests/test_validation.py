from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

client = TestClient(app)

def test_valid_user():
    response = client.post("/users/validate", json={
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "securepass123",
        "phone": "+1234567890"
    })
    assert response.status_code == 200
    print("✓ test_valid_user passed")

def test_invalid_age():
    response = client.post("/users/validate", json={
        "username": "john_doe",
        "age": 16,
        "email": "john@example.com",
        "password": "securepass123"
    })
    assert response.status_code == 422
    print("✓ test_invalid_age passed")

def test_invalid_email():
    response = client.post("/users/validate", json={
        "username": "john_doe",
        "age": 25,
        "email": "not-an-email",
        "password": "securepass123"
    })
    assert response.status_code == 422
    print("✓ test_invalid_email passed")

def test_short_password():
    response = client.post("/users/validate", json={
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "short"
    })
    assert response.status_code == 422
    print("✓ test_short_password passed")