"""Missing value handling module."""

import logging
from typing import Dict, Any, Optional, List
import warnings

import pandas as pd
import numpy as np
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer

from ..core.base import BaseCleaningModule, CleaningResult

logger = logging.getLogger(__name__)


class MissingValueHandler(BaseCleaningModule):
    """Handles missing values using multiple strategies."""
    
    def __init__(self):
        """Initialize missing value handler."""
        super().__init__("Missing Value Handler")
        
        self.strategies = {
            "drop": self._drop_missing,
            "mean": self._impute_mean,
            "median": self._impute_median,
            "mode": self._impute_mode,
            "forward_fill": self._forward_fill,
            "backward_fill": self._backward_fill,
            "interpolate": self._interpolate,
            "knn": self._knn_impute,
            "iterative": self._iterative_impute,
            "constant": self._constant_fill,
            "auto": self._auto_strategy
        }
    
    def process(
        self,
        data: pd.DataFrame,
        config: Dict[str, Any],
        schema_info: Optional[Any] = None
    ) -> CleaningResult:
        """
        Process missing values in the data.
        
        Args:
            data: Input DataFrame
            config: Configuration for missing value handling
            schema_info: Optional schema information
            
        Returns:
            CleaningResult with processed data
        """
        start_time = pd.Timestamp.now()
        
        try:
            # Get configuration
            strategy = config.get("strategy", "auto")
            column_strategies = config.get("columns", {})
            threshold = config.get("threshold", 0.5)
            
            # Track original missing values
            original_missing = data.isnull().sum().sum()
            
            if original_missing == 0:
                return CleaningResult(
                    data=data,
                    issues_resolved=[],
                    metadata={"original_missing": 0, "strategy_used": "none"},
                    processing_time_seconds=0.0,
                    success=True
                )
            
            processed_data = data.copy()
            issues_resolved = []
            
            # Process columns with specific strategies
            for column, col_strategy in column_strategies.items():
                if column in processed_data.columns:
                    missing_count = processed_data[column].isnull().sum()
                    if missing_count > 0:
                        processed_data = self._apply_strategy_to_column(
                            processed_data, column, col_strategy, config
                        )
                        
                        issues_resolved.append(
                            self._log_issue_resolved(
                                "missing_values",
                                missing_count,
                                col_strategy,
                                {"column": column}
                            )
                        )
            
            # Process remaining columns with general strategy
            remaining_missing_cols = processed_data.columns[processed_data.isnull().any()].tolist()
            
            if remaining_missing_cols:
                if strategy == "auto":
                    # Automatically select best strategy for each column
                    for column in remaining_missing_cols:
                        missing_count = processed_data[column].isnull().sum()
                        if missing_count > 0:
                            auto_strategy = self._select_auto_strategy(
                                processed_data[column], threshold
                            )
                            processed_data = self._apply_strategy_to_column(
                                processed_data, column, auto_strategy, config
                            )
                            
                            issues_resolved.append(
                                self._log_issue_resolved(
                                    "missing_values",
                                    missing_count,
                                    auto_strategy,
                                    {"column": column, "auto_selected": True}
                                )
                            )
                else:
                    # Apply general strategy to all remaining columns
                    for column in remaining_missing_cols:
                        missing_count = processed_data[column].isnull().sum()
                        if missing_count > 0:
                            processed_data = self._apply_strategy_to_column(
                                processed_data, column, strategy, config
                            )
                            
                            issues_resolved.append(
                                self._log_issue_resolved(
                                    "missing_values",
                                    missing_count,
                                    strategy,
                                    {"column": column}
                                )
                            )
            
            # Calculate processing time
            processing_time = (pd.Timestamp.now() - start_time).total_seconds()
            
            # Final missing count
            final_missing = processed_data.isnull().sum().sum()
            
            return CleaningResult(
                data=processed_data,
                issues_resolved=issues_resolved,
                metadata={
                    "original_missing": int(original_missing),
                    "final_missing": int(final_missing),
                    "missing_resolved": int(original_missing - final_missing),
                    "strategy_used": strategy
                },
                processing_time_seconds=processing_time,
                success=True
            )
            
        except Exception as e:
            logger.error(f"Error in missing value handling: {str(e)}")
            processing_time = (pd.Timestamp.now() - start_time).total_seconds()
            
            return CleaningResult(
                data=None,
                issues_resolved=[],
                metadata={},
                processing_time_seconds=processing_time,
                success=False,
                error_message=str(e)
            )
    
    def _apply_strategy_to_column(
        self,
        data: pd.DataFrame,
        column: str,
        strategy: str,
        config: Dict[str, Any]
    ) -> pd.DataFrame:
        """Apply a specific strategy to a column."""
        
        if strategy not in self.strategies:
            logger.warning(f"Unknown strategy '{strategy}', using 'median'")
            strategy = "median"
        
        return self.strategies[strategy](data, column, config)
    
    def _select_auto_strategy(self, series: pd.Series, threshold: float) -> str:
        """Automatically select the best strategy for a column."""
        
        missing_ratio = series.isnull().sum() / len(series)
        
        # If too many missing values, consider dropping
        if missing_ratio > threshold:
            return "drop"
        
        # Select strategy based on data type
        if pd.api.types.is_numeric_dtype(series):
            # For numeric data, use median for robustness
            return "median"
        elif pd.api.types.is_datetime64_any_dtype(series):
            # For datetime, use forward fill
            return "forward_fill"
        else:
            # For categorical/text data, use mode
            return "mode"
    
    def _drop_missing(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Drop rows with missing values in the specified column."""
        return data.dropna(subset=[column])
    
    def _impute_mean(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Impute missing values with mean."""
        if pd.api.types.is_numeric_dtype(data[column]):
            data[column] = data[column].fillna(data[column].mean())
        else:
            logger.warning(f"Cannot compute mean for non-numeric column '{column}', using mode")
            data[column] = data[column].fillna(data[column].mode().iloc[0] if not data[column].mode().empty else "Unknown")
        return data
    
    def _impute_median(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Impute missing values with median."""
        if pd.api.types.is_numeric_dtype(data[column]):
            data[column] = data[column].fillna(data[column].median())
        else:
            logger.warning(f"Cannot compute median for non-numeric column '{column}', using mode")
            data[column] = data[column].fillna(data[column].mode().iloc[0] if not data[column].mode().empty else "Unknown")
        return data
    
    def _impute_mode(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Impute missing values with mode."""
        mode_value = data[column].mode()
        if not mode_value.empty:
            data[column] = data[column].fillna(mode_value.iloc[0])
        else:
            # If no mode, use a default value
            if pd.api.types.is_numeric_dtype(data[column]):
                data[column] = data[column].fillna(0)
            else:
                data[column] = data[column].fillna("Unknown")
        return data
    
    def _forward_fill(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Forward fill missing values."""
        data[column] = data[column].fillna(method='ffill')
        # Fill any remaining NaN values (at the beginning) with backward fill
        data[column] = data[column].fillna(method='bfill')
        return data
    
    def _backward_fill(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Backward fill missing values."""
        data[column] = data[column].fillna(method='bfill')
        # Fill any remaining NaN values (at the end) with forward fill
        data[column] = data[column].fillna(method='ffill')
        return data
    
    def _interpolate(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Interpolate missing values."""
        if pd.api.types.is_numeric_dtype(data[column]):
            data[column] = data[column].interpolate()
        else:
            logger.warning(f"Cannot interpolate non-numeric column '{column}', using forward fill")
            data = self._forward_fill(data, column, config)
        return data
    
    def _knn_impute(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """KNN imputation for missing values."""
        try:
            # Only use numeric columns for KNN
            numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
            
            if column not in numeric_cols:
                logger.warning(f"KNN imputation not suitable for non-numeric column '{column}', using mode")
                return self._impute_mode(data, column, config)
            
            if len(numeric_cols) < 2:
                logger.warning("Not enough numeric columns for KNN imputation, using median")
                return self._impute_median(data, column, config)
            
            # Prepare data for KNN
            knn_data = data[numeric_cols].copy()
            
            # Apply KNN imputation
            n_neighbors = min(5, len(knn_data.dropna()) - 1)
            if n_neighbors > 0:
                imputer = KNNImputer(n_neighbors=n_neighbors)
                imputed_values = imputer.fit_transform(knn_data)
                
                # Update only the target column
                col_idx = numeric_cols.index(column)
                data[column] = imputed_values[:, col_idx]
            else:
                logger.warning("Not enough data for KNN imputation, using median")
                return self._impute_median(data, column, config)
                
        except Exception as e:
            logger.warning(f"KNN imputation failed for column '{column}': {str(e)}, using median")
            return self._impute_median(data, column, config)
        
        return data
    
    def _iterative_impute(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Iterative imputation for missing values."""
        try:
            # Only use numeric columns for iterative imputation
            numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
            
            if column not in numeric_cols:
                logger.warning(f"Iterative imputation not suitable for non-numeric column '{column}', using mode")
                return self._impute_mode(data, column, config)
            
            if len(numeric_cols) < 2:
                logger.warning("Not enough numeric columns for iterative imputation, using median")
                return self._impute_median(data, column, config)
            
            # Prepare data for iterative imputation
            iter_data = data[numeric_cols].copy()
            
            # Apply iterative imputation
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                imputer = IterativeImputer(random_state=42, max_iter=10)
                imputed_values = imputer.fit_transform(iter_data)
            
            # Update only the target column
            col_idx = numeric_cols.index(column)
            data[column] = imputed_values[:, col_idx]
                
        except Exception as e:
            logger.warning(f"Iterative imputation failed for column '{column}': {str(e)}, using median")
            return self._impute_median(data, column, config)
        
        return data
    
    def _constant_fill(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Fill missing values with a constant."""
        fill_value = config.get("fill_value", 0 if pd.api.types.is_numeric_dtype(data[column]) else "Unknown")
        data[column] = data[column].fillna(fill_value)
        return data
    
    def _auto_strategy(self, data: pd.DataFrame, column: str, config: Dict[str, Any]) -> pd.DataFrame:
        """Auto strategy - should not be called directly."""
        # This is handled in the main process method
        return self._impute_median(data, column, config)
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get default configuration for missing value handling."""
        return {
            "strategy": "auto",
            "numeric_strategy": "median",
            "categorical_strategy": "mode",
            "threshold": 0.5,
            "columns": {},
            "fill_value": None
        }
    
    def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration for missing value handling."""
        errors = []
        
        strategy = config.get("strategy", "auto")
        if strategy not in self.strategies:
            errors.append(f"Invalid strategy '{strategy}'. Must be one of: {list(self.strategies.keys())}")
        
        threshold = config.get("threshold", 0.5)
        if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
            errors.append("Threshold must be a number between 0 and 1")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
