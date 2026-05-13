import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from faker import Faker

fake = Faker()

@pytest.fixture
def clear_db():
    from app.main import user_db
    user_db.clear()
    yield
    user_db.clear()

@pytest.mark.asyncio
async def test_create_user(clear_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        user_data = {
            "username": fake.name(),
            "age": fake.random_int(min=18, max=99)
        }
        response = await ac.post("/users", json=user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["age"] == user_data["age"]
        assert "id" in data
        print("✓ test_create_user passed")

@pytest.mark.asyncio
async def test_get_existing_user(clear_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        user_data = {"username": fake.name(), "age": 25}
        create_resp = await ac.post("/users", json=user_data)
        user_id = create_resp.json()["id"]
        
        get_resp = await ac.get(f"/users/{user_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["username"] == user_data["username"]
        print("✓ test_get_existing_user passed")

@pytest.mark.asyncio
async def test_get_nonexistent_user():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/users/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
        print("✓ test_get_nonexistent_user passed")

@pytest.mark.asyncio
async def test_delete_existing_user(clear_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        user_data = {"username": fake.name(), "age": 30}
        create_resp = await ac.post("/users", json=user_data)
        user_id = create_resp.json()["id"]
        
        delete_resp = await ac.delete(f"/users/{user_id}")
        assert delete_resp.status_code == 204
        
        get_resp = await ac.get(f"/users/{user_id}")
        assert get_resp.status_code == 404
        print("✓ test_delete_existing_user passed")

@pytest.mark.asyncio
async def test_delete_nonexistent_user():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.delete("/users/99999")
        assert response.status_code == 404
        print("✓ test_delete_nonexistent_user passed")