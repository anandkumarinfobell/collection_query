import time
import uuid
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logger import logger
from app.core.exceptions import AppException

class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to log every request and response.
    """
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info(f"Request: {request.method} {request.url.path}")
        
        try:
            response = await call_next(request)
            
            process_time = (time.time() - start_time) * 1000
            formatted_process_time = "{0:.2f}".format(process_time)
            
            logger.info(
                f"Response: {response.status_code} | "
                f"Duration: {formatted_process_time}ms"
            )
            return response
            
        except Exception as e:
            logger.exception(f"Unhandled exception in middleware: {str(e)}")
            raise

class ExceptionMiddleware(BaseHTTPMiddleware):
    """
    Global exception handler middleware.
    Catches AppException and standard Exceptions.
    """
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except AppException as exc:
            logger.warning(f"App error: {exc.message}")
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "success": False,
                    "error": {
                        "message": exc.message,
                        "details": exc.details,
                        "type": exc.error_type
                    }
                }
            )
        except Exception as exc:
            logger.exception(f"System error: {str(exc)}")
            return JSONResponse(
                status_code=500,
                content={
                    "success": False,
                    "error": {
                        "message": "Internal server error",
                        "details": str(exc),
                        "type": "InternalServerError"
                    }
                }
            )
