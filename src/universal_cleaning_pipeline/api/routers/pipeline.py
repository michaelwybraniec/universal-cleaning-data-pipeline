"""Pipeline processing router."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import pandas as pd
import numpy as np

router = APIRouter()


class PipelineRequest(BaseModel):
    """Pipeline processing request model."""
    data: List[Dict[str, Any]]
    operations: List[str] = ["missing_values", "outliers", "duplicates"]


class PipelineResponse(BaseModel):
    """Pipeline processing response model."""
    success: bool
    processed_data: List[Dict[str, Any]]
    operations_performed: List[str]
    issues_found: int
    issues_resolved: int
    processing_time: float


@router.post("/process", response_model=PipelineResponse)
async def process_data(request: PipelineRequest):
    """Process data through the cleaning pipeline."""
    try:
        import time
        start_time = time.time()
        
        # Convert to DataFrame
        df = pd.DataFrame(request.data)
        original_issues = df.isnull().sum().sum() + df.duplicated().sum()
        
        operations_performed = []
        issues_resolved = 0
        
        # Apply operations
        for operation in request.operations:
            if operation == "missing_values":
                # Simple missing value handling
                df = df.fillna(df.median(numeric_only=True))
                df = df.fillna(df.mode().iloc[0] if not df.mode().empty else "Unknown")
                operations_performed.append("missing_values")
                
            elif operation == "outliers":
                # Simple outlier detection and handling
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
                operations_performed.append("outliers")
                
            elif operation == "duplicates":
                # Remove duplicates
                initial_count = len(df)
                df = df.drop_duplicates()
                duplicates_removed = initial_count - len(df)
                if duplicates_removed > 0:
                    operations_performed.append("duplicates")
        
        final_issues = df.isnull().sum().sum() + df.duplicated().sum()
        issues_resolved = original_issues - final_issues
        
        processing_time = time.time() - start_time
        
        return PipelineResponse(
            success=True,
            processed_data=df.to_dict('records'),
            operations_performed=operations_performed,
            issues_found=original_issues,
            issues_resolved=issues_resolved,
            processing_time=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/operations")
async def get_available_operations():
    """Get list of available pipeline operations."""
    return {
        "operations": [
            {
                "name": "missing_values",
                "description": "Handle missing values using various strategies",
                "parameters": ["strategy"]
            },
            {
                "name": "outliers",
                "description": "Detect and handle outliers",
                "parameters": ["method", "threshold"]
            },
            {
                "name": "duplicates",
                "description": "Remove duplicate rows",
                "parameters": ["subset"]
            },
            {
                "name": "data_types",
                "description": "Convert and validate data types",
                "parameters": ["schema"]
            }
        ]
    }
