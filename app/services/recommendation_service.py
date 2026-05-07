from typing import Dict, Any
from app.core.logger import logger
from app.core.exceptions import AppException

class RecommendationService:
    """
    Service for 24-hour recommendation analytics.
    Uses Dependency Injection for repository access.
    """
    
    def __init__(self, repository):
        self.repository = repository

    async def get_24h_analytics(self) -> Dict[str, Any]:
        """
        Calculates 24-hour analytics and generation stats for 1, 7, 30, and 90 days.
        """
        try:
            n, latest_time = await self.repository.get_24h_stats()
            
            import asyncio
            periods = {"1day": 1, "7day": 7, "30days": 30, "90days": 90}
            
            # Fetch generation stats concurrently
            tasks = [self.repository.get_generation_stats(days) for days in periods.values()]
            results = await asyncio.gather(*tasks)
            
            response_data = {}
            for period_name, period_days, raw_data in zip(periods.keys(), periods.values(), results):
                total = raw_data.get("total", 0)
                raw_stats = raw_data.get("generations", [])
                
                processed_stats = {"milan": 0, "genoa": 0, "turin": 0}
                for item in raw_stats:
                    gen = item["_id"].lower()
                    count = item["count"]
                    if gen in processed_stats:
                        processed_stats[gen] = count
                
                minutes = period_days * 1440
                seconds = period_days * 86400
                
                processed_stats["active_records"] = total
                processed_stats["requests_per_minute"] = round(total / minutes, 4) if minutes > 0 else 0.0
                processed_stats["average_record_generation_time"] = round(seconds / total, 2) if total > 0 else 0.0
                
                response_data[period_name] = {"stats": processed_stats}
            
            response_data["simulated_now"] = latest_time
            response_data["message"] = "Successfully retrieved analytics"
            
            return response_data
            
        except Exception as e:
            if isinstance(e, AppException):
                raise
            logger.error(f"Service Error: {str(e)}")
            raise AppException(
                message="Analytics calculation failed",
                status_code=500,
                error_type="ServiceError",
                details={"error": str(e)}
            )
