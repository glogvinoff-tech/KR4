from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

# Создаём кастомные исключения (наследуем от HTTPException)
class CustomExceptionA(HTTPException):
    def __init__(self, detail: str = "Ошибка типа A"):
        super().__init__(status_code=400, detail=detail)

class CustomExceptionB(HTTPException):
    def __init__(self, detail: str = "Ресурс не найден"):
        super().__init__(status_code=404, detail=detail)

class ValidationError(HTTPException):
    def __init__(self, detail: str = "Ошибка валидации"):
        super().__init__(status_code=422, detail=detail)