"""Data type detection and inference."""

import re
import logging
from typing import Dict, Any, Set
from datetime import datetime

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class DataTypeDetector:
    """Automatically detects data types from raw data."""
    
    def __init__(self):
        """Initialize type detector with pattern definitions."""
        self.email_pattern = re.compile(
            r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        )
        self.url_pattern = re.compile(
            r"^https?://[^\s/$.?#].[^\s]*$"
        )
        self.phone_pattern = re.compile(
            r"^\+?1?[-.\s]?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}$"
        )
        self.uuid_pattern = re.compile(
            r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
            re.IGNORECASE
        )
        self.ip_pattern = re.compile(
            r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
        )
        
        # Boolean value mappings
        self.boolean_true_values = {
            "true", "t", "yes", "y", "1", "on", "enabled", "active"
        }
        self.boolean_false_values = {
            "false", "f", "no", "n", "0", "off", "disabled", "inactive"
        }
        
    def detect_types(self, data: pd.DataFrame) -> Dict[str, str]:
        """
        Detect data types for each column in the DataFrame.
        
        Args:
            data: Input DataFrame
            
        Returns:
            Dictionary mapping column names to detected types
        """
        type_mapping = {}
        
        for column in data.columns:
            detected_type = self._infer_column_type(data[column])
            type_mapping[column] = detected_type
            logger.debug(f"Column '{column}' detected as type: {detected_type}")
            
        return type_mapping
    
    def _infer_column_type(self, series: pd.Series) -> str:
        """
        Infer the data type for a single column.
        
        Args:
            series: Pandas Series to analyze
            
        Returns:
            Detected data type as string
        """
        # Remove null values for analysis
        non_null_series = series.dropna()
        
        if len(non_null_series) == 0:
            return "unknown"
        
        # Convert to string for pattern matching
        string_series = non_null_series.astype(str)
        
        # Check for numeric types first (most common)
        if self._is_integer(non_null_series):
            return "integer"
        
        if self._is_float(non_null_series):
            return "float"
        
        # Check for datetime
        if self._is_datetime(non_null_series):
            return "datetime"
        
        # Check for boolean
        if self._is_boolean(string_series):
            return "boolean"
        
        # Check for specialized string types
        if self._is_email(string_series):
            return "email"
        
        if self._is_url(string_series):
            return "url"
        
        if self._is_phone(string_series):
            return "phone"
        
        if self._is_uuid(string_series):
            return "uuid"
        
        if self._is_ip_address(string_series):
            return "ip_address"
        
        # Check for categorical (limited unique values)
        if self._is_categorical(non_null_series):
            return "categorical"
        
        # Default to text
        return "text"
    
    def _is_integer(self, series: pd.Series) -> bool:
        """Check if series contains integer values."""
        try:
            # Try to convert to numeric
            numeric_series = pd.to_numeric(series, errors="coerce")
            
            # Check if conversion was successful for most values
            success_rate = (1 - numeric_series.isna().sum() / len(series))
            if success_rate < 0.8:
                return False
            
            # Check if values are integers (no decimal part)
            valid_numeric = numeric_series.dropna()
            if len(valid_numeric) == 0:
                return False
                
            return (valid_numeric % 1 == 0).all()
            
        except (ValueError, TypeError):
            return False
    
    def _is_float(self, series: pd.Series) -> bool:
        """Check if series contains float values."""
        try:
            # Try to convert to numeric
            numeric_series = pd.to_numeric(series, errors="coerce")
            
            # Check if conversion was successful for most values
            success_rate = (1 - numeric_series.isna().sum() / len(series))
            if success_rate < 0.8:
                return False
            
            # Check if any values have decimal parts
            valid_numeric = numeric_series.dropna()
            if len(valid_numeric) == 0:
                return False
                
            return (valid_numeric % 1 != 0).any()
            
        except (ValueError, TypeError):
            return False
    
    def _is_datetime(self, series: pd.Series) -> bool:
        """Check if series contains datetime values."""
        try:
            # Try to convert to datetime
            datetime_series = pd.to_datetime(series, errors="coerce")
            
            # Check if conversion was successful for most values
            success_rate = (1 - datetime_series.isna().sum() / len(series))
            return success_rate >= 0.8
            
        except (ValueError, TypeError):
            return False
    
    def _is_boolean(self, string_series: pd.Series) -> bool:
        """Check if series contains boolean values."""
        # Convert to lowercase for comparison
        lower_values = set(string_series.str.lower().unique())
        
        # Remove any NaN values that might have been converted to string
        lower_values.discard("nan")
        lower_values.discard("none")
        
        if not lower_values:
            return False
        
        # Check if all values are boolean-like
        all_boolean_values = self.boolean_true_values.union(self.boolean_false_values)
        return lower_values.issubset(all_boolean_values)
    
    def _is_email(self, string_series: pd.Series) -> bool:
        """Check if series contains email addresses."""
        if len(string_series) == 0:
            return False
        
        # Check if most values match email pattern
        matches = string_series.str.match(self.email_pattern, na=False).sum()
        match_rate = matches / len(string_series)
        
        return match_rate >= 0.8
    
    def _is_url(self, string_series: pd.Series) -> bool:
        """Check if series contains URLs."""
        if len(string_series) == 0:
            return False
        
        # Check if most values match URL pattern
        matches = string_series.str.match(self.url_pattern, na=False).sum()
        match_rate = matches / len(string_series)
        
        return match_rate >= 0.8
    
    def _is_phone(self, string_series: pd.Series) -> bool:
        """Check if series contains phone numbers."""
        if len(string_series) == 0:
            return False
        
        # Check if most values match phone pattern
        matches = string_series.str.match(self.phone_pattern, na=False).sum()
        match_rate = matches / len(string_series)
        
        return match_rate >= 0.8
    
    def _is_uuid(self, string_series: pd.Series) -> bool:
        """Check if series contains UUIDs."""
        if len(string_series) == 0:
            return False
        
        # Check if most values match UUID pattern
        matches = string_series.str.match(self.uuid_pattern, na=False).sum()
        match_rate = matches / len(string_series)
        
        return match_rate >= 0.8
    
    def _is_ip_address(self, string_series: pd.Series) -> bool:
        """Check if series contains IP addresses."""
        if len(string_series) == 0:
            return False
        
        # Check if most values match IP pattern
        matches = string_series.str.match(self.ip_pattern, na=False).sum()
        match_rate = matches / len(string_series)
        
        return match_rate >= 0.8
    
    def _is_categorical(self, series: pd.Series, max_unique_ratio: float = 0.1) -> bool:
        """
        Check if series should be treated as categorical.
        
        Args:
            series: Series to check
            max_unique_ratio: Maximum ratio of unique values to total values
            
        Returns:
            True if series should be categorical
        """
        if len(series) == 0:
            return False
        
        # Calculate unique value ratio
        unique_ratio = series.nunique() / len(series)
        
        # Consider categorical if:
        # 1. Low unique ratio (many repeated values)
        # 2. String/object type
        # 3. Reasonable number of categories (not too many)
        return (
            unique_ratio <= max_unique_ratio and
            series.dtype == "object" and
            series.nunique() <= 50  # Max 50 categories
        )
