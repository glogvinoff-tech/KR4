from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from typing import List
from threading import Lock
from itertools import count
from pydantic import BaseModel  # <-- ЭТОТ ИМПОРТ БЫЛ ПРОПУЩЕН

from app.database import get_db, engine
from app import models, schemas
from app.exceptions import CustomExceptionA, CustomExceptionB, ValidationError

# Создаём таблицы в БД (если их ещё нет)
models.Base.metadata.create_all(bind=engine)

# Создаём приложение FastAPI
app = FastAPI(title="KR4 Application", version="1.0.0")

# ========== Обработчики исключений для задания 10.1 ==========
@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error_type": "CustomExceptionA"}
    )

@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error_type": "CustomExceptionB"}
    )

@app.exception_handler(ValidationError)
async def validation_error_handler(request, exc: ValidationError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error_type": "ValidationError"}
    )

# Обработчик для ошибок валидации Pydantic (задание 10.2)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc), "error_type": "PydanticValidationError"}
    )

# ========== Задание 9.1 - CRUD для Product ==========
@app.post("/products", response_model=schemas.ProductResponse, status_code=201)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Создаёт новый продукт"""
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@app.get("/products/{product_id}", response_model=schemas.ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Получает продукт по ID"""
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise CustomExceptionB(detail=f"Product with id {product_id} not found")
    return product

@app.get("/products", response_model=List[schemas.ProductResponse])
def get_all_products(db: Session = Depends(get_db)):
    """Получает список всех продуктов"""
    return db.query(models.Product).all()

# ========== Задание 10.1 - конечные точки с кастомными исключениями ==========
@app.get("/test-exception/{case}")
def test_exception(case: str):
    """Тестовый эндпоинт для проверки кастомных исключений"""
    if case == "a":
        raise CustomExceptionA(detail="Это ошибка типа A - неправильный запрос")
    elif case == "b":
        raise CustomExceptionB(detail="Это ошибка типа B - ресурс не найден")
    return {"message": "OK, исключение не вызвано"}

# ========== Задание 10.2 - валидация данных пользователя ==========
@app.post("/users/validate")
def validate_user(user: schemas.UserData):
    """Проверяет данные пользователя через Pydantic валидацию"""
    return {"message": "User data is valid", "user": user.dict()}

# ========== Задания 11.1 и 11.2 - In-memory хранилище для пользователей ==========
user_db: dict[int, dict] = {}
_user_id_seq = count(start=1)
_user_id_lock = Lock()

def next_user_id() -> int:
    with _user_id_lock:
        return next(_user_id_seq)

# Модели для этих эндпоинтов
class UserIn(BaseModel):
    username: str
    age: int

class UserOut(BaseModel):
    id: int
    username: str
    age: int

@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserIn):
    """Создаёт пользователя в in-memory хранилище"""
    user_id = next_user_id()
    user_db[user_id] = user.dict()
    return {"id": user_id, **user_db[user_id]}

@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    """Получает пользователя из in-memory хранилища"""
    if user_id not in user_db:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **user_db[user_id]}

@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    """Удаляет пользователя из in-memory хранилища"""
    if user_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return None