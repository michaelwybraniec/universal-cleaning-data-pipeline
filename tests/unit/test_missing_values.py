"""Unit tests for missing value handling."""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import patch, MagicMock

from universal_cleaning_pipeline.cleaning.missing_values import MissingValueHandler
from universal_cleaning_pipeline.core.base import CleaningResult


class TestMissingValueHandler:
    """Test cases for MissingValueHandler."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.handler = MissingValueHandler()
    
    def test_initialization(self):
        """Test handler initialization."""
        assert self.handler.name == "Missing Value Handler"
        assert self.handler.module_id == "missing_value_handler"
        assert len(self.handler.strategies) == 11  # All available strategies
    
    def test_no_missing_values(self):
        """Test handling data with no missing values."""
        data = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e']
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert len(result.issues_resolved) == 0
        assert result.metadata["original_missing"] == 0
        assert result.metadata["strategy_used"] == "none"
        pd.testing.assert_frame_equal(result.data, data)
    
    def test_drop_missing_strategy(self):
        """Test drop missing values strategy."""
        data = pd.DataFrame({
            'col1': [1, 2, None, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e']
        })
        
        config = {"strategy": "drop"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert len(result.issues_resolved) == 1
        assert result.data.shape[0] == 4  # One row dropped
        assert result.data['col1'].isnull().sum() == 0
    
    def test_mean_imputation_numeric(self):
        """Test mean imputation for numeric data."""
        data = pd.DataFrame({
            'numeric_col': [1.0, 2.0, None, 4.0, 5.0]
        })
        
        config = {"strategy": "mean"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['numeric_col'].isnull().sum() == 0
        # Mean of [1, 2, 4, 5] = 3.0
        assert result.data['numeric_col'].iloc[2] == 3.0
    
    def test_median_imputation_numeric(self):
        """Test median imputation for numeric data."""
        data = pd.DataFrame({
            'numeric_col': [1.0, 2.0, None, 4.0, 5.0]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['numeric_col'].isnull().sum() == 0
        # Median of [1, 2, 4, 5] = 3.0
        assert result.data['numeric_col'].iloc[2] == 3.0
    
    def test_mode_imputation_categorical(self):
        """Test mode imputation for categorical data."""
        data = pd.DataFrame({
            'cat_col': ['A', 'B', 'A', None, 'A']
        })
        
        config = {"strategy": "mode"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['cat_col'].isnull().sum() == 0
        # Mode is 'A'
        assert result.data['cat_col'].iloc[3] == 'A'
    
    def test_forward_fill_strategy(self):
        """Test forward fill strategy."""
        data = pd.DataFrame({
            'col1': [1, None, None, 4, 5]
        })
        
        config = {"strategy": "forward_fill"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['col1'].isnull().sum() == 0
        assert result.data['col1'].iloc[1] == 1  # Forward filled
        assert result.data['col1'].iloc[2] == 1  # Forward filled
    
    def test_backward_fill_strategy(self):
        """Test backward fill strategy."""
        data = pd.DataFrame({
            'col1': [None, None, 3, 4, 5]
        })
        
        config = {"strategy": "backward_fill"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['col1'].isnull().sum() == 0
        assert result.data['col1'].iloc[0] == 3  # Backward filled
        assert result.data['col1'].iloc[1] == 3  # Backward filled
    
    def test_interpolate_strategy(self):
        """Test interpolation strategy."""
        data = pd.DataFrame({
            'numeric_col': [1.0, None, None, 4.0]
        })
        
        config = {"strategy": "interpolate"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['numeric_col'].isnull().sum() == 0
        # Linear interpolation: 1, 2, 3, 4
        assert abs(result.data['numeric_col'].iloc[1] - 2.0) < 0.01
        assert abs(result.data['numeric_col'].iloc[2] - 3.0) < 0.01
    
    def test_constant_fill_strategy(self):
        """Test constant fill strategy."""
        data = pd.DataFrame({
            'col1': [1, None, 3, None, 5]
        })
        
        config = {
            "strategy": "constant",
            "fill_value": -999
        }
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['col1'].isnull().sum() == 0
        assert result.data['col1'].iloc[1] == -999
        assert result.data['col1'].iloc[3] == -999
    
    def test_column_specific_strategies(self):
        """Test column-specific strategies."""
        data = pd.DataFrame({
            'numeric_col': [1.0, None, 3.0, None, 5.0],
            'text_col': ['a', None, 'c', None, 'e']
        })
        
        config = {
            "strategy": "median",  # Default strategy
            "columns": {
                "numeric_col": "mean",
                "text_col": "constant"
            },
            "fill_value": "MISSING"
        }
        
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data.isnull().sum().sum() == 0
        
        # Numeric column should use mean
        expected_mean = data['numeric_col'].mean()
        assert result.data['numeric_col'].iloc[1] == expected_mean
        
        # Text column should use constant fill
        assert result.data['text_col'].iloc[1] == "MISSING"
    
    def test_auto_strategy_selection(self):
        """Test automatic strategy selection."""
        data = pd.DataFrame({
            'numeric_col': [1.0, None, 3.0, 4.0, 5.0],
            'text_col': ['a', None, 'c', 'd', 'e'],
            'datetime_col': pd.to_datetime(['2024-01-01', None, '2024-01-03', '2024-01-04', '2024-01-05'])
        })
        
        config = {"strategy": "auto", "threshold": 0.5}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data.isnull().sum().sum() == 0
        assert len(result.issues_resolved) == 3  # One for each column
    
    def test_high_missing_threshold(self):
        """Test handling of columns with high missing value ratio."""
        data = pd.DataFrame({
            'high_missing': [1, None, None, None, None],  # 80% missing
            'low_missing': [1, 2, None, 4, 5]  # 20% missing
        })
        
        config = {"strategy": "auto", "threshold": 0.5}
        result = self.handler.process(data, config)
        
        assert result.success
        # High missing column should be dropped (rows with missing values)
        # Low missing column should be imputed
    
    @patch('universal_cleaning_pipeline.cleaning.missing_values.KNNImputer')
    def test_knn_imputation(self, mock_knn):
        """Test KNN imputation strategy."""
        # Mock KNN imputer
        mock_imputer = MagicMock()
        mock_imputer.fit_transform.return_value = np.array([[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]])
        mock_knn.return_value = mock_imputer
        
        data = pd.DataFrame({
            'col1': [1.0, None, 3.0],
            'col2': [2.0, 3.0, None]
        })
        
        config = {"strategy": "knn"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data.isnull().sum().sum() == 0
        mock_knn.assert_called_once()
    
    def test_knn_fallback_non_numeric(self):
        """Test KNN imputation fallback for non-numeric data."""
        data = pd.DataFrame({
            'text_col': ['a', None, 'c', 'd', 'e']
        })
        
        config = {"strategy": "knn"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data['text_col'].isnull().sum() == 0
        # Should fallback to mode for non-numeric data
    
    @patch('universal_cleaning_pipeline.cleaning.missing_values.IterativeImputer')
    def test_iterative_imputation(self, mock_iterative):
        """Test iterative imputation strategy."""
        # Mock iterative imputer
        mock_imputer = MagicMock()
        mock_imputer.fit_transform.return_value = np.array([[1.0, 2.0], [2.0, 3.0], [3.0, 4.0]])
        mock_iterative.return_value = mock_imputer
        
        data = pd.DataFrame({
            'col1': [1.0, None, 3.0],
            'col2': [2.0, 3.0, None]
        })
        
        config = {"strategy": "iterative"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.data.isnull().sum().sum() == 0
        mock_iterative.assert_called_once()
    
    def test_error_handling(self):
        """Test error handling in missing value processing."""
        # Create problematic data that might cause errors
        data = pd.DataFrame({
            'problematic_col': [float('inf'), -float('inf'), None, 1, 2]
        })
        
        # Use a strategy that might fail
        config = {"strategy": "mean"}
        result = self.handler.process(data, config)
        
        # Should handle errors gracefully
        assert isinstance(result, CleaningResult)
    
    def test_validate_config_valid(self):
        """Test configuration validation with valid config."""
        config = {
            "strategy": "median",
            "threshold": 0.5,
            "columns": {"col1": "mean"}
        }
        
        validation = self.handler.validate_config(config)
        
        assert validation["valid"] is True
        assert len(validation["errors"]) == 0
    
    def test_validate_config_invalid_strategy(self):
        """Test configuration validation with invalid strategy."""
        config = {
            "strategy": "invalid_strategy",
            "threshold": 0.5
        }
        
        validation = self.handler.validate_config(config)
        
        assert validation["valid"] is False
        assert len(validation["errors"]) > 0
        assert "invalid_strategy" in validation["errors"][0].lower()
    
    def test_validate_config_invalid_threshold(self):
        """Test configuration validation with invalid threshold."""
        config = {
            "strategy": "median",
            "threshold": 1.5  # Invalid: > 1
        }
        
        validation = self.handler.validate_config(config)
        
        assert validation["valid"] is False
        assert len(validation["errors"]) > 0
        assert "threshold" in validation["errors"][0].lower()
    
    def test_get_default_config(self):
        """Test getting default configuration."""
        default_config = self.handler.get_default_config()
        
        assert "strategy" in default_config
        assert "threshold" in default_config
        assert "columns" in default_config
        assert default_config["strategy"] == "auto"
        assert default_config["threshold"] == 0.5
    
    def test_processing_time_tracking(self):
        """Test that processing time is tracked."""
        data = pd.DataFrame({
            'col1': [1, None, 3, 4, 5]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert result.processing_time_seconds >= 0
        assert isinstance(result.processing_time_seconds, float)
    
    def test_issues_resolved_tracking(self):
        """Test that resolved issues are properly tracked."""
        data = pd.DataFrame({
            'col1': [1, None, 3, None, 5],
            'col2': ['a', None, 'c', 'd', 'e']
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert len(result.issues_resolved) == 2  # Two columns had missing values
        
        for issue in result.issues_resolved:
            assert issue["type"] == "missing_values"
            assert issue["count"] > 0
            assert "strategy" in issue
            assert "resolved_at" in issue
    
    def test_metadata_tracking(self):
        """Test that metadata is properly tracked."""
        data = pd.DataFrame({
            'col1': [1, None, None, 4, 5]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(data, config)
        
        assert result.success
        assert "original_missing" in result.metadata
        assert "final_missing" in result.metadata
        assert "missing_resolved" in result.metadata
        assert "strategy_used" in result.metadata
        
        assert result.metadata["original_missing"] == 2
        assert result.metadata["final_missing"] == 0
        assert result.metadata["missing_resolved"] == 2


if __name__ == "__main__":
    pytest.main([__file__])
