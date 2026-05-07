from typing import Any, Dict, Optional
from fastapi import status

class AppException(Exception):
    """
    Single exception class for all application-specific errors.
    Use status_code and error_type to differentiate between different types of errors.
    """
    def __init__(
        self, 
        message: str, 
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        error_type: str = "AppException",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type
        self.details = details
