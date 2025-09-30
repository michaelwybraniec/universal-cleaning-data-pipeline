"""Main schema detection engine."""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

import pandas as pd
import numpy as np
from pydantic import BaseModel

from .types import DataTypeDetector
from .relationships import RelationshipAnalyzer
from .constraints import ConstraintDiscovery

logger = logging.getLogger(__name__)


class SchemaInfo(BaseModel):
    """Schema information model."""
    
    data_id: str
    schema_version: int = 1
    detected_at: datetime
    confidence: float
    columns: List[Dict[str, Any]]
    relationships: List[Dict[str, Any]]
    data_profile: Dict[str, Any]


class SchemaDetector:
    """Automatic schema detection engine."""
    
    def __init__(self):
        """Initialize schema detector with component analyzers."""
        self.type_detector = DataTypeDetector()
        self.relationship_analyzer = RelationshipAnalyzer()
        self.constraint_discovery = ConstraintDiscovery()
        
    def detect_schema(
        self, 
        data: pd.DataFrame, 
        data_id: str,
        sample_size: Optional[int] = None
    ) -> SchemaInfo:
        """
        Detect comprehensive schema information from data.
        
        Args:
            data: Input DataFrame
            data_id: Unique identifier for the data
            sample_size: Optional sample size for large datasets
            
        Returns:
            SchemaInfo object with detected schema
        """
        logger.info(f"Starting schema detection for data_id: {data_id}")
        
        # Sample data if needed for performance
        if sample_size and len(data) > sample_size:
            sample_data = data.sample(n=sample_size, random_state=42)
            logger.info(f"Using sample of {sample_size} rows from {len(data)} total rows")
        else:
            sample_data = data
            
        # Detect data types for each column
        logger.info("Detecting data types...")
        column_types = self.type_detector.detect_types(sample_data)
        
        # Analyze relationships between columns
        logger.info("Analyzing relationships...")
        relationships = self.relationship_analyzer.analyze_relationships(sample_data)
        
        # Discover constraints
        logger.info("Discovering constraints...")
        constraints = self.constraint_discovery.discover_constraints(sample_data)
        
        # Generate column information
        columns = []
        overall_confidence = 0.0
        
        for column in data.columns:
            column_info = self._generate_column_info(
                data[column], column, column_types, constraints
            )
            columns.append(column_info)
            overall_confidence += column_info.get("confidence", 0.0)
            
        # Calculate overall confidence
        overall_confidence = overall_confidence / len(columns) if columns else 0.0
        
        # Generate data profile
        data_profile = self._generate_data_profile(data)
        
        schema_info = SchemaInfo(
            data_id=data_id,
            detected_at=datetime.utcnow(),
            confidence=overall_confidence,
            columns=columns,
            relationships=relationships,
            data_profile=data_profile
        )
        
        logger.info(f"Schema detection completed with confidence: {overall_confidence:.2f}")
        return schema_info
    
    def _generate_column_info(
        self,
        series: pd.Series,
        column_name: str,
        column_types: Dict[str, str],
        constraints: Dict[str, List[Dict]]
    ) -> Dict[str, Any]:
        """Generate comprehensive column information."""
        
        # Basic type information
        detected_type = column_types.get(column_name, "unknown")
        nullable = series.isnull().any()
        unique = series.nunique() == len(series)
        
        # Statistical information
        statistics = self._calculate_statistics(series, detected_type)
        
        # Pattern analysis
        patterns = self._analyze_patterns(series, detected_type)
        
        # Confidence calculation
        confidence = self._calculate_type_confidence(series, detected_type)
        
        column_info = {
            "name": column_name,
            "type": detected_type,
            "nullable": nullable,
            "unique": unique,
            "constraints": constraints.get(column_name, []),
            "statistics": statistics,
            "patterns": patterns,
            "confidence": confidence
        }
        
        return column_info
    
    def _calculate_statistics(self, series: pd.Series, data_type: str) -> Dict[str, Any]:
        """Calculate statistical information for a column."""
        stats = {
            "count": len(series),
            "null_count": series.isnull().sum(),
            "unique_count": series.nunique(),
            "null_percentage": series.isnull().sum() / len(series) * 100
        }
        
        if data_type in ["integer", "float", "numeric"]:
            # Numeric statistics
            numeric_series = pd.to_numeric(series, errors="coerce")
            stats.update({
                "min": float(numeric_series.min()) if not numeric_series.isna().all() else None,
                "max": float(numeric_series.max()) if not numeric_series.isna().all() else None,
                "mean": float(numeric_series.mean()) if not numeric_series.isna().all() else None,
                "std": float(numeric_series.std()) if not numeric_series.isna().all() else None,
                "median": float(numeric_series.median()) if not numeric_series.isna().all() else None,
                "q25": float(numeric_series.quantile(0.25)) if not numeric_series.isna().all() else None,
                "q75": float(numeric_series.quantile(0.75)) if not numeric_series.isna().all() else None,
            })
        elif data_type in ["string", "text", "categorical"]:
            # String statistics
            string_lengths = series.astype(str).str.len()
            stats.update({
                "min_length": int(string_lengths.min()) if not string_lengths.isna().all() else None,
                "max_length": int(string_lengths.max()) if not string_lengths.isna().all() else None,
                "avg_length": float(string_lengths.mean()) if not string_lengths.isna().all() else None,
                "most_common": series.value_counts().head(5).to_dict()
            })
        elif data_type == "datetime":
            # DateTime statistics
            datetime_series = pd.to_datetime(series, errors="coerce")
            stats.update({
                "min_date": datetime_series.min().isoformat() if not datetime_series.isna().all() else None,
                "max_date": datetime_series.max().isoformat() if not datetime_series.isna().all() else None,
                "date_range_days": (datetime_series.max() - datetime_series.min()).days if not datetime_series.isna().all() else None
            })
        elif data_type == "boolean":
            # Boolean statistics
            value_counts = series.value_counts()
            stats.update({
                "true_count": int(value_counts.get(True, 0)),
                "false_count": int(value_counts.get(False, 0)),
                "true_percentage": float(value_counts.get(True, 0) / len(series) * 100)
            })
            
        return stats
    
    def _analyze_patterns(self, series: pd.Series, data_type: str) -> List[Dict[str, Any]]:
        """Analyze patterns in the data."""
        patterns = []
        
        if data_type in ["string", "text"]:
            # Analyze string patterns
            import re
            
            # Common patterns
            pattern_checks = {
                "email": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                "phone": r"^\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}$",
                "url": r"^https?://[^\s/$.?#].[^\s]*$",
                "uuid": r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
                "ip_address": r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$",
                "postal_code": r"^\d{5}(-\d{4})?$",
            }
            
            for pattern_name, pattern_regex in pattern_checks.items():
                matches = series.astype(str).str.match(pattern_regex, na=False).sum()
                if matches > 0:
                    frequency = matches / len(series)
                    patterns.append({
                        "pattern": pattern_name,
                        "regex": pattern_regex,
                        "matches": int(matches),
                        "frequency": float(frequency)
                    })
        
        return patterns
    
    def _calculate_type_confidence(self, series: pd.Series, detected_type: str) -> float:
        """Calculate confidence score for detected type."""
        
        if detected_type == "unknown":
            return 0.0
            
        # Base confidence
        confidence = 0.5
        
        # Increase confidence based on successful conversions
        try:
            if detected_type in ["integer", "float", "numeric"]:
                numeric_series = pd.to_numeric(series, errors="coerce")
                valid_ratio = (1 - numeric_series.isna().sum() / len(series))
                confidence = min(0.95, 0.5 + valid_ratio * 0.45)
                
            elif detected_type == "datetime":
                datetime_series = pd.to_datetime(series, errors="coerce")
                valid_ratio = (1 - datetime_series.isna().sum() / len(series))
                confidence = min(0.95, 0.5 + valid_ratio * 0.45)
                
            elif detected_type == "boolean":
                # Check if values are clearly boolean
                unique_values = set(series.dropna().astype(str).str.lower().unique())
                boolean_values = {"true", "false", "1", "0", "yes", "no", "y", "n"}
                if unique_values.issubset(boolean_values):
                    confidence = 0.9
                else:
                    confidence = 0.6
                    
            elif detected_type in ["string", "text", "categorical"]:
                # String types are generally reliable
                confidence = 0.8
                
        except Exception as e:
            logger.warning(f"Error calculating confidence for {detected_type}: {e}")
            confidence = 0.3
            
        return confidence
    
    def _generate_data_profile(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Generate overall data profile."""
        
        # Memory usage calculation
        memory_usage = data.memory_usage(deep=True).sum()
        memory_mb = memory_usage / (1024 * 1024)
        
        # Data type distribution
        type_counts = {}
        for dtype in data.dtypes:
            dtype_str = str(dtype)
            type_counts[dtype_str] = type_counts.get(dtype_str, 0) + 1
        
        profile = {
            "row_count": len(data),
            "column_count": len(data.columns),
            "memory_usage_bytes": int(memory_usage),
            "memory_usage_mb": round(memory_mb, 2),
            "data_types": type_counts,
            "total_cells": len(data) * len(data.columns),
            "missing_cells": data.isnull().sum().sum(),
            "missing_percentage": round(data.isnull().sum().sum() / (len(data) * len(data.columns)) * 100, 2)
        }
        
        return profile
