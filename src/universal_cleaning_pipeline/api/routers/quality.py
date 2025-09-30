"""Quality assessment router."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import pandas as pd

router = APIRouter()


class QualityRequest(BaseModel):
    """Quality assessment request model."""
    data: List[Dict[str, Any]]


class QualityResponse(BaseModel):
    """Quality assessment response model."""
    overall_score: float
    dimension_scores: Dict[str, float]
    issues_found: List[Dict[str, Any]]
    recommendations: List[str]


@router.post("/assess", response_model=QualityResponse)
async def assess_quality(request: QualityRequest):
    """Assess data quality."""
    try:
        from universal_cleaning_pipeline import QualityAssessor
        
        # Convert to DataFrame
        df = pd.DataFrame(request.data)
        
        # Run quality assessment
        assessor = QualityAssessor()
        quality_report = assessor.assess_quality(df, "api_data")
        
        return QualityResponse(
            overall_score=quality_report.overall_score,
            dimension_scores=quality_report.dimension_scores,
            issues_found=quality_report.issues_found,
            recommendations=quality_report.recommendations
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/dimensions")
async def get_quality_dimensions():
    """Get available quality dimensions."""
    return {
        "dimensions": [
            {
                "name": "completeness",
                "description": "Measures the presence of required data values",
                "threshold": 0.9
            },
            {
                "name": "accuracy",
                "description": "Measures how closely data represents real-world values",
                "threshold": 0.85
            },
            {
                "name": "consistency",
                "description": "Measures uniformity of data format and structure",
                "threshold": 0.8
            },
            {
                "name": "validity",
                "description": "Measures conformance to defined formats and constraints",
                "threshold": 0.9
            },
            {
                "name": "uniqueness",
                "description": "Measures absence of duplicate records",
                "threshold": 0.95
            },
            {
                "name": "timeliness",
                "description": "Measures currency and availability of data",
                "threshold": 0.8
            }
        ]
    }

