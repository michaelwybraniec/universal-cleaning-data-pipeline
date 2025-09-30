"""Base classes for cleaning modules."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime

import pandas as pd
from pydantic import BaseModel


class CleaningResult(BaseModel):
    """Result from a cleaning operation."""
    
    data: Optional[pd.DataFrame] = None
    issues_resolved: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}
    processing_time_seconds: float = 0.0
    success: bool = True
    error_message: Optional[str] = None
    
    class Config:
        arbitrary_types_allowed = True


class BaseCleaningModule(ABC):
    """Base class for all cleaning modules."""
    
    def __init__(self, name: str):
        """Initialize the cleaning module."""
        self.name = name
        self.module_id = f"{name.lower().replace(' ', '_')}"
    
    @abstractmethod
    def process(
        self,
        data: pd.DataFrame,
        config: Dict[str, Any],
        schema_info: Optional[Any] = None
    ) -> CleaningResult:
        """
        Process the data using this cleaning module.
        
        Args:
            data: Input DataFrame to clean
            config: Configuration for this module
            schema_info: Optional schema information
            
        Returns:
            CleaningResult with processed data and metadata
        """
        pass
    
    def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the configuration for this module.
        
        Args:
            config: Configuration to validate
            
        Returns:
            Dictionary with validation results
        """
        return {"valid": True, "errors": []}
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get the default configuration for this module."""
        return {}
    
    def estimate_processing_time(self, data_shape: tuple) -> float:
        """
        Estimate processing time for given data shape.
        
        Args:
            data_shape: Tuple of (rows, columns)
            
        Returns:
            Estimated processing time in seconds
        """
        rows, cols = data_shape
        # Base estimate: 1 second per 100k cells
        return (rows * cols) / 100_000
    
    def _log_issue_resolved(
        self,
        issue_type: str,
        count: int,
        strategy: str,
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Helper method to log resolved issues."""
        return {
            "type": issue_type,
            "count": count,
            "strategy": strategy,
            "details": details or {},
            "resolved_at": datetime.utcnow().isoformat()
        }
