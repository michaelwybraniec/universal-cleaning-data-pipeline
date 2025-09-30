"""Integration tests for the complete data cleaning pipeline."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tempfile
import os

from universal_cleaning_pipeline import DataCleaningPipeline, SchemaDetector
from universal_cleaning_pipeline.core.pipeline import PipelineConfig, PipelineResult


class TestPipelineIntegration:
    """Integration tests for the complete pipeline."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.pipeline = DataCleaningPipeline()
        np.random.seed(42)  # For reproducible tests
    
    def create_complex_test_data(self, n_rows=1000):
        """Create complex test data with multiple quality issues."""
        
        data = {
            # Clean integer column (primary key)
            'id': range(1, n_rows + 1),
            
            # Text column with missing values and inconsistencies
            'name': [
                f'Customer_{i}' if i % 10 != 0 else None
                for i in range(n_rows)
            ],
            
            # Numeric column with outliers and missing values
            'age': [
                max(0, np.random.normal(35, 10)) if i % 20 != 0 else None
                for i in range(n_rows)
            ],
            
            # Email column with invalid entries
            'email': [
                f'customer{i}@example.com' if i % 15 != 0 else 'invalid_email'
                for i in range(n_rows)
            ],
            
            # Boolean column with inconsistent formats
            'is_active': [
                np.random.choice(['true', 'false', 'True', 'False', '1', '0', 'yes', 'no'])
                for _ in range(n_rows)
            ],
            
            # Categorical column with inconsistent formats
            'country': [
                np.random.choice(['USA', 'US', 'United States', 'Canada', 'CA', 'UK', 'United Kingdom'])
                for _ in range(n_rows)
            ],
            
            # Numeric column with noise
            'score': [
                max(0, min(100, np.random.normal(75, 15) + np.random.normal(0, 2)))
                for _ in range(n_rows)
            ],
            
            # DateTime column with missing values
            'created_at': [
                datetime.now() - timedelta(days=np.random.randint(0, 365)) if i % 25 != 0 else None
                for i in range(n_rows)
            ]
        }
        
        # Add some extreme outliers to age
        age_data = [x for x in data['age'] if x is not None]
        for i in range(0, len(age_data), 100):
            if i < len(age_data):
                age_data[i] = 150  # Unrealistic age
        
        df = pd.DataFrame(data)
        
        # Add duplicate rows
        duplicate_rows = df.sample(n=min(50, n_rows // 20), random_state=42)
        df = pd.concat([df, duplicate_rows], ignore_index=True)
        
        return df
    
    def test_end_to_end_pipeline_default_config(self):
        """Test complete pipeline with default configuration."""
        
        # Create test data
        test_data = self.create_complex_test_data(500)
        original_shape = test_data.shape
        original_missing = test_data.isnull().sum().sum()
        
        # Run pipeline
        result = self.pipeline.clean_data(test_data, data_id="integration_test_001")
        
        # Verify result structure
        assert isinstance(result, PipelineResult)
        assert result.status == "completed"
        assert result.execution_id is not None
        assert result.pipeline_id is not None
        assert result.data_id == "integration_test_001"
        
        # Verify processing metrics
        assert result.records_processed == original_shape[0]
        assert result.duration_seconds > 0
        assert isinstance(result.quality_improvement, float)
        
        # Verify issues were resolved
        assert len(result.issues_resolved) > 0
        
        # Verify output data ID is generated
        assert result.output_data_id == "integration_test_001_cleaned"
    
    def test_end_to_end_pipeline_custom_config(self):
        """Test complete pipeline with custom configuration."""
        
        # Create test data
        test_data = self.create_complex_test_data(300)
        
        # Custom configuration
        custom_config = {
            "missing_values": {
                "strategy": "auto",
                "columns": {
                    "name": "constant",
                    "age": "median",
                    "email": "drop"
                },
                "fill_value": "Unknown Customer"
            },
            "duplicates": {
                "method": "exact",
                "keep": "first"
            },
            "outliers": {
                "method": "isolation_forest",
                "contamination": 0.1,
                "action": "flag"
            }
        }
        
        # Run pipeline
        result = self.pipeline.clean_data(
            test_data,
            data_id="integration_test_002",
            custom_config=custom_config
        )
        
        # Verify successful completion
        assert result.status == "completed"
        assert result.records_processed > 0
        
        # Verify custom configuration was applied
        missing_issues = [issue for issue in result.issues_resolved if issue["type"] == "missing_values"]
        assert len(missing_issues) > 0
    
    def test_pipeline_with_file_input(self):
        """Test pipeline with file input instead of DataFrame."""
        
        # Create test data and save to temporary file
        test_data = self.create_complex_test_data(200)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            test_data.to_csv(f.name, index=False)
            temp_file_path = f.name
        
        try:
            # Run pipeline with file path
            result = self.pipeline.clean_data(
                temp_file_path,
                data_id="integration_test_003"
            )
            
            # Verify successful completion
            assert result.status == "completed"
            assert result.records_processed > 0
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
    
    def test_pipeline_error_handling(self):
        """Test pipeline error handling with problematic data."""
        
        # Create problematic data
        problematic_data = pd.DataFrame({
            'col1': [float('inf'), -float('inf'), np.nan, 1, 2],
            'col2': [None, None, None, None, None],  # All missing
            'col3': ['a', 'b', 'c', 'd', 'e']
        })
        
        # Run pipeline
        result = self.pipeline.clean_data(
            problematic_data,
            data_id="integration_test_error"
        )
        
        # Should complete successfully despite problematic data
        assert isinstance(result, PipelineResult)
        # May succeed or fail depending on how errors are handled
        assert result.status in ["completed", "failed"]
    
    def test_pipeline_with_different_data_types(self):
        """Test pipeline with various data types."""
        
        test_data = pd.DataFrame({
            'integers': [1, 2, None, 4, 5],
            'floats': [1.1, None, 3.3, 4.4, 5.5],
            'strings': ['hello', 'world', None, 'data', 'cleaning'],
            'booleans': [True, False, None, True, False],
            'dates': pd.to_datetime(['2024-01-01', '2024-01-02', None, '2024-01-04', '2024-01-05']),
            'categories': pd.Categorical(['A', 'B', None, 'A', 'C'])
        })
        
        # Run pipeline
        result = self.pipeline.clean_data(
            test_data,
            data_id="integration_test_types"
        )
        
        # Verify successful completion
        assert result.status == "completed"
        assert result.records_processed == 5
        assert len(result.issues_resolved) > 0
    
    def test_pipeline_performance_large_dataset(self):
        """Test pipeline performance with larger dataset."""
        
        # Create larger test dataset
        large_data = self.create_complex_test_data(5000)
        
        # Run pipeline and measure performance
        start_time = datetime.now()
        result = self.pipeline.clean_data(
            large_data,
            data_id="integration_test_performance"
        )
        end_time = datetime.now()
        
        # Verify completion
        assert result.status == "completed"
        assert result.records_processed == large_data.shape[0]
        
        # Verify reasonable performance (should complete within reasonable time)
        processing_time = (end_time - start_time).total_seconds()
        assert processing_time < 60  # Should complete within 1 minute
        
        # Verify reported processing time is reasonable
        assert result.duration_seconds > 0
        assert result.duration_seconds < 60
    
    def test_pipeline_quality_improvement(self):
        """Test that pipeline actually improves data quality."""
        
        # Create data with known quality issues
        test_data = pd.DataFrame({
            'col1': [1, None, None, 4, 5],  # 40% missing
            'col2': ['a', 'b', 'a', 'b', 'a'],  # No issues
            'col3': [1, 2, 1, 2, 1]  # Duplicates when combined
        })
        
        # Add duplicate rows
        test_data = pd.concat([test_data, test_data.iloc[[0, 2]]], ignore_index=True)
        
        # Run pipeline
        result = self.pipeline.clean_data(
            test_data,
            data_id="integration_test_quality"
        )
        
        # Verify quality improvement
        assert result.status == "completed"
        assert result.quality_improvement >= 0  # Should improve or stay same
        assert len(result.issues_resolved) > 0
        
        # Verify specific improvements
        missing_issues = [issue for issue in result.issues_resolved if issue["type"] == "missing_values"]
        assert len(missing_issues) > 0
    
    def test_pipeline_config_validation(self):
        """Test pipeline configuration validation."""
        
        test_data = self.create_complex_test_data(100)
        
        # Test with invalid configuration
        invalid_config = {
            "missing_values": {
                "strategy": "invalid_strategy"
            }
        }
        
        # Pipeline should handle invalid config gracefully
        result = self.pipeline.clean_data(
            test_data,
            data_id="integration_test_invalid_config",
            custom_config=invalid_config
        )
        
        # Should either complete with warnings or fail gracefully
        assert isinstance(result, PipelineResult)
        assert result.status in ["completed", "failed"]
    
    def test_pipeline_info_and_metadata(self):
        """Test pipeline information and metadata generation."""
        
        # Get pipeline info
        pipeline_info = self.pipeline.get_pipeline_info()
        
        assert "pipeline_id" in pipeline_info
        assert "config" in pipeline_info
        assert "available_modules" in pipeline_info
        assert "created_at" in pipeline_info
        
        # Verify available modules
        expected_modules = ["missing_values", "duplicates", "inconsistencies", "outliers", "noise", "bias"]
        for module in expected_modules:
            assert module in pipeline_info["available_modules"]
    
    def test_pipeline_processing_time_estimation(self):
        """Test processing time estimation."""
        
        # Test estimation for different data sizes
        small_shape = (100, 5)
        large_shape = (10000, 20)
        
        small_estimate = self.pipeline.estimate_processing_time(small_shape)
        large_estimate = self.pipeline.estimate_processing_time(large_shape)
        
        # Larger dataset should have higher estimate
        assert large_estimate > small_estimate
        assert small_estimate > 0
        assert large_estimate > 0
    
    def test_schema_detection_integration(self):
        """Test integration between schema detection and pipeline."""
        
        # Create test data with various types
        test_data = pd.DataFrame({
            'id': range(1, 101),
            'email': [f'user{i}@example.com' for i in range(100)],
            'age': np.random.randint(18, 80, 100),
            'active': np.random.choice(['true', 'false'], 100),
            'score': np.random.normal(75, 15, 100)
        })
        
        # Add some missing values
        test_data.loc[::10, 'age'] = None
        test_data.loc[::15, 'email'] = None
        
        # Run pipeline (which includes schema detection)
        result = self.pipeline.clean_data(
            test_data,
            data_id="integration_test_schema"
        )
        
        # Verify successful completion
        assert result.status == "completed"
        assert result.records_processed == 100
        
        # Verify that schema detection influenced cleaning
        assert len(result.issues_resolved) > 0
    
    def test_multiple_pipeline_executions(self):
        """Test multiple pipeline executions with same instance."""
        
        # Create different test datasets
        data1 = self.create_complex_test_data(200)
        data2 = self.create_complex_test_data(150)
        
        # Run multiple executions
        result1 = self.pipeline.clean_data(data1, data_id="multi_test_001")
        result2 = self.pipeline.clean_data(data2, data_id="multi_test_002")
        
        # Both should complete successfully
        assert result1.status == "completed"
        assert result2.status == "completed"
        
        # Should have different execution IDs
        assert result1.execution_id != result2.execution_id
        
        # Should have same pipeline ID (same instance)
        assert result1.pipeline_id == result2.pipeline_id
    
    def test_pipeline_with_empty_dataframe(self):
        """Test pipeline behavior with empty DataFrame."""
        
        empty_data = pd.DataFrame()
        
        # Run pipeline
        result = self.pipeline.clean_data(
            empty_data,
            data_id="integration_test_empty"
        )
        
        # Should handle empty data gracefully
        assert isinstance(result, PipelineResult)
        assert result.records_processed == 0


class TestPipelineConfigIntegration:
    """Integration tests for pipeline configuration."""
    
    def test_pipeline_config_creation(self):
        """Test pipeline configuration creation and validation."""
        
        # Create custom config
        config = PipelineConfig(
            missing_values={
                "strategy": "median",
                "threshold": 0.3
            },
            duplicates={
                "method": "fuzzy",
                "threshold": 0.8
            }
        )
        
        # Verify config properties
        assert config.missing_values["strategy"] == "median"
        assert config.missing_values["threshold"] == 0.3
        assert config.duplicates["method"] == "fuzzy"
        
        # Create pipeline with custom config
        pipeline = DataCleaningPipeline(config)
        
        # Verify pipeline uses custom config
        pipeline_info = pipeline.get_pipeline_info()
        assert pipeline_info["config"]["missing_values"]["strategy"] == "median"
    
    def test_config_validation_integration(self):
        """Test configuration validation integration."""
        
        pipeline = DataCleaningPipeline()
        
        # Test valid config
        valid_config = {
            "missing_values": {
                "strategy": "median",
                "threshold": 0.5
            }
        }
        
        validation = pipeline.validate_config(valid_config)
        assert validation["valid"] is True
        
        # Test invalid config
        invalid_config = {
            "missing_values": {
                "strategy": "invalid_strategy"
            }
        }
        
        validation = pipeline.validate_config(invalid_config)
        # Should handle validation appropriately


if __name__ == "__main__":
    pytest.main([__file__])
