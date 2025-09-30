"""Data processing router."""

from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any
import pandas as pd
import io

router = APIRouter()


@router.post("/upload")
async def upload_data(file: UploadFile = File(...)):
    """Upload and analyze data file."""
    try:
        # Read file content
        content = await file.read()
        
        # Try to parse as CSV
        try:
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        except:
            return {"error": "Could not parse file as CSV"}
        
        # Basic analysis
        analysis = {
            "filename": file.filename,
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "data_types": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "memory_usage": df.memory_usage(deep=True).sum()
        }
        
        return {
            "message": "File uploaded successfully",
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/sample")
async def get_sample_data():
    """Get sample data for testing."""
    import numpy as np
    
    # Create sample data
    np.random.seed(42)
    data = {
        'id': range(1, 101),
        'name': [f'Item {i}' for i in range(1, 101)],
        'value': np.random.normal(100, 15, 100),
        'category': np.random.choice(['A', 'B', 'C'], 100)
    }
    
    df = pd.DataFrame(data)
    return {
        "data": df.to_dict('records'),
        "shape": df.shape,
        "columns": list(df.columns)
    }
