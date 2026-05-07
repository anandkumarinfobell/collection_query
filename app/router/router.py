from fastapi import APIRouter, Depends
from app.services.recommendation_service import RecommendationService
from app.repository.recommendation_repo import RecommendationRepository
from app.models.recommendation import StandardResponse, ErrorResponse
from app.core.database import db
from app.core.logger import logger
from app.core.exceptions import AppException

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)

# Dependency Providers
def get_db():
    if db.database is None:
        raise AppException(
            message="Database not initialized",
            status_code=500,
            error_type="DatabaseError"
        )
    return db.database

def get_repository(database=Depends(get_db)):
    return RecommendationRepository(database)

def get_service(repository=Depends(get_repository)):
    return RecommendationService(repository)

@router.get(
    "/", 
    response_model=StandardResponse, 
    response_description="24-hour analytics and generation stats",
    responses={
        404: {"model": ErrorResponse, "description": "No records found"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def get_analytics(service: RecommendationService = Depends(get_service)):
    """
    Get combined 24-hour analytics and generation stats for 1, 7, 30, and 90 days.
    """
    logger.debug("Received request for combined analytics")
    result = await service.get_24h_analytics()
    return {
        "status": "success",
        "data": result
    }
