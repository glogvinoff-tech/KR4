import pytest
from fastapi.testclient import TestClient
import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

client = TestClient(app)

def test_create_product():
    response = client.post("/products", json={
        "title": "Test Product",
        "price": 99.99,
        "count": 10,
        "description": "Test description"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Product"
    print("✓ test_create_product passed")

def test_get_product():
    response = client.get("/products/1")
    assert response.status_code in [200, 404]
    print("✓ test_get_product passed")

def test_get_all_products():
    response = client.get("/products")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    print("✓ test_get_all_products passed")

def test_custom_exception_a():
    response = client.get("/test-exception/a")
    assert response.status_code == 400
    print("✓ test_custom_exception_a passed")

def test_custom_exception_b():
    response = client.get("/test-exception/b")
    assert response.status_code == 404
    print("✓ test_custom_exception_b passed")