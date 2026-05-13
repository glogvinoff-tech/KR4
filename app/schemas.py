from pydantic import BaseModel, Field, EmailStr, constr, conint
from typing import Optional

# Для задания 9.1 - модели для Product
class ProductCreate(BaseModel):
    title: str
    price: float
    count: int
    description: str = ""  # значение по умолчанию

class ProductResponse(BaseModel):
    id: int
    title: str
    price: float
    count: int
    description: str

# Для задания 10.2 - модель для валидации пользователя
class UserData(BaseModel):
    username: str
    age: conint(gt=18)  # gt=18 означает "greater than" - больше 18
    email: EmailStr
    password: constr(min_length=8, max_length=16)  # строка с ограничениями длины
    phone: Optional[str] = 'Unknown'  # необязательное поле