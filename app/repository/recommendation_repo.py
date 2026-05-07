from datetime import datetime, timedelta
from typing import Tuple, Optional
from app.core.logger import logger
from app.core.exceptions import AppException

class RecommendationRepository:
    """
    Data access for recommendation analytics.
    Uses Dependency Injection for database access.
    """
    
    def __init__(self, db):
        self.db = db
        self.collection_name = "recommended_instances"
        self.collection = self.db[self.collection_name]

    async def get_24h_stats(self) -> Tuple[int, Optional[datetime]]:
        """
        Retrieves total count in last 24h and the current timestamp.
        """
        try:
            current_time = datetime.utcnow()
            start_time = current_time - timedelta(hours=24)
            
            count = await self.collection.count_documents({
                "created_at": {
                    "$gte": start_time,
                    "$lte": current_time
                }
            })
            
            return count, current_time
            
        except Exception as e:
            logger.error(f"DB Error in repository: {str(e)}")
            raise AppException(
                message="Failed to fetch stats",
                status_code=500,
                error_type="RepositoryError",
                details={"error": str(e)}
            )

    async def get_generation_stats(self, days: int) -> dict:
        """
        Aggregates recommendation counts by CPU generation and gets total active records.
        """
        try:
            start_time = datetime.utcnow() - timedelta(days=days)
            
            pipeline = [
                {"$match": {"created_at": {"$gte": start_time}}},
                {"$facet": {
                    "total": [
                        {"$count": "count"}
                    ],
                    "generations": [
                        {"$project": {
                            "CSP": {"$toUpper": "$CSP"},
                            "generation": {
                                "$switch": {
                                    "branches": [
                                        {
                                            "case": {
                                                "$or": [
                                                    {"$regexMatch": {"input": "$Recommendation I Instance", "regex": "6a", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation I Instance", "regex": "^(n2d|t2d)", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation I Instance", "regex": "_v5", "options": "i"}}
                                                ]
                                            },
                                            "then": "Milan"
                                        },
                                        {
                                            "case": {
                                                "$or": [
                                                    {"$regexMatch": {"input": "$Recommendation II Instance", "regex": "7a", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation II Instance", "regex": "^c3d", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation II Instance", "regex": "_v6", "options": "i"}}
                                                ]
                                            },
                                            "then": "Genoa"
                                        },
                                        {
                                            "case": {
                                                "$or": [
                                                    {"$regexMatch": {"input": "$Recommendation III Instance", "regex": "8a", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation III Instance", "regex": "^c4d", "options": "i"}},
                                                    {"$regexMatch": {"input": "$Recommendation III Instance", "regex": "_v7", "options": "i"}}
                                                ]
                                            },
                                            "then": "Turin"
                                        }
                                    ],
                                    "default": "Unknown"
                                }
                            }
                        }},
                        {"$match": {"generation": {"$ne": "Unknown"}}},
                        {"$group": {
                            "_id": "$generation",
                            "count": {"$sum": 1}
                        }}
                    ]
                }}
            ]
            
            cursor = self.collection.aggregate(pipeline)
            results = await cursor.to_list(length=1)
            
            total = 0
            if results and results[0].get("total"):
                total = results[0]["total"][0]["count"]
                
            generations = []
            if results and results[0].get("generations"):
                generations = results[0]["generations"]
                
            return {
                "total": total,
                "generations": generations
            }
            
        except Exception as e:
            logger.error(f"Aggregation Error: {str(e)}")
            raise AppException(
                message="Failed to aggregate generation stats",
                status_code=500,
                error_type="RepositoryError",
                details={"error": str(e)}
            )
