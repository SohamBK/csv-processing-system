from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel

# success and error response models and helper functions for consistent API responses
T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Success"
    data: Optional[T] = None


class ErrorResponse(BaseModel):
    success: bool = False
    message: str = "Something went wrong"
    error: Optional[str] = None


def success_response(data: Any = None, message: str = "Success") -> dict:
    return {
        "success": True,
        "message": message,
        "data": data
    }


def error_response(message: str = "Something went wrong", error: Optional[Any] = None) -> dict:
    return {
        "success": False,
        "message": message,
        "error": error
    }