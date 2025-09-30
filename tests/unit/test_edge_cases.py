"""Edge case tests for the Universal Data Cleaning Pipeline."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings

from universal_cleaning_pipeline import DataCleaningPipeline, SchemaDetector
from universal_cleaning_pipeline.schema_detection.types import DataTypeDetector
from universal_cleaning_pipeline.cleaning.missing_values import MissingValueHandler


class TestSchemaDetectionEdgeCases:
    """Test edge cases for schema detection."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = SchemaDetector()
        self.type_detector = DataTypeDetector()
    
    def test_empty_dataframe(self):
        """Test schema detection with empty DataFrame."""
        empty_df = pd.DataFrame()
        
        schema_info = self.detector.detect_schema(empty_df, "empty_test")
        
        assert schema_info.data_id == "empty_test"
        assert len(schema_info.columns) == 0
        assert schema_info.data_profile["row_count"] == 0
        assert schema_info.data_profile["column_count"] == 0
    
    def test_single_row_dataframe(self):
        """Test schema detection with single row."""
        single_row_df = pd.DataFrame({
            'col1': [1],
            'col2': ['text'],
            'col3': [True]
        })
        
        schema_info = self.detector.detect_schema(single_row_df, "single_row_test")
        
        assert len(schema_info.columns) == 3
        assert schema_info.data_profile["row_count"] == 1
        # Should still detect types correctly
        column_types = {col['name']: col['type'] for col in schema_info.columns}
        assert column_types['col1'] == 'integer'
        assert column_types['col2'] == 'text'
    
    def test_single_column_dataframe(self):
        """Test schema detection with single column."""
        single_col_df = pd.DataFrame({
            'only_col': [1, 2, 3, 4, 5]
        })
        
        schema_info = self.detector.detect_schema(single_col_df, "single_col_test")
        
        assert len(schema_info.columns) == 1
        assert schema_info.data_profile["column_count"] == 1
        assert schema_info.columns[0]['name'] == 'only_col'
        assert schema_info.columns[0]['type'] == 'integer'
    
    def test_all_null_column(self):
        """Test schema detection with all null values in a column."""
        all_null_df = pd.DataFrame({
            'all_null': [None, None, None, None, None],
            'normal_col': [1, 2, 3, 4, 5]
        })
        
        schema_info = self.detector.detect_schema(all_null_df, "all_null_test")
        
        assert len(schema_info.columns) == 2
        
        # Find the all-null column
        all_null_col = next(col for col in schema_info.columns if col['name'] == 'all_null')
        assert all_null_col['type'] == 'unknown'
        assert all_null_col['nullable'] == True
        assert all_null_col['statistics']['null_count'] == 5
    
    def test_mixed_types_column(self):
        """Test schema detection with mixed data types in a column."""
        mixed_df = pd.DataFrame({
            'mixed_col': [1, 'text', 3.14, True, None]
        })
        
        schema_info = self.detector.detect_schema(mixed_df, "mixed_test")
        
        assert len(schema_info.columns) == 1
        # Should default to text type for mixed data
        assert schema_info.columns[0]['type'] == 'text'
    
    def test_extreme_values(self):
        """Test schema detection with extreme values."""
        extreme_df = pd.DataFrame({
            'large_numbers': [1e10, 1e15, 1e20],
            'small_numbers': [1e-10, 1e-15, 1e-20],
            'infinity': [float('inf'), -float('inf'), float('nan')],
            'long_strings': ['a' * 1000, 'b' * 10000, 'c' * 100000]
        })
        
        schema_info = self.detector.detect_schema(extreme_df, "extreme_test")
        
        assert len(schema_info.columns) == 4
        
        # Should handle extreme values gracefully
        for col in schema_info.columns:
            assert col['confidence'] >= 0.0
            assert col['confidence'] <= 1.0
    
    def test_unicode_and_special_characters(self):
        """Test schema detection with Unicode and special characters."""
        unicode_df = pd.DataFrame({
            'unicode_col': ['café', '北京', '🚀', 'naïve', 'résumé'],
            'special_chars': ['@#$%', '!@#$%^&*()', '[]{}|\\', '<>?/', '`~'],
            'mixed_unicode': ['hello世界', 'café🚀', 'test北京', 'data科学', 'ai人工智能']
        })
        
        schema_info = self.detector.detect_schema(unicode_df, "unicode_test")
        
        assert len(schema_info.columns) == 3
        
        # All should be detected as text
        for col in schema_info.columns:
            assert col['type'] == 'text'
    
    def test_very_long_column_names(self):
        """Test schema detection with very long column names."""
        long_name = 'a' * 1000  # Very long column name
        
        long_names_df = pd.DataFrame({
            long_name: [1, 2, 3, 4, 5],
            'normal_name': ['a', 'b', 'c', 'd', 'e']
        })
        
        schema_info = self.detector.detect_schema(long_names_df, "long_names_test")
        
        assert len(schema_info.columns) == 2
        
        # Should handle long column names
        column_names = [col['name'] for col in schema_info.columns]
        assert long_name in column_names
        assert 'normal_name' in column_names
    
    def test_duplicate_column_names(self):
        """Test schema detection with duplicate column names."""
        # Pandas automatically handles duplicate column names by adding suffixes
        data = {
            'col': [1, 2, 3],
            'col.1': [4, 5, 6],  # Pandas would create this for duplicate 'col'
            'col.2': [7, 8, 9]   # And this for another duplicate 'col'
        }
        
        dup_names_df = pd.DataFrame(data)
        
        schema_info = self.detector.detect_schema(dup_names_df, "dup_names_test")
        
        assert len(schema_info.columns) == 3
        
        # All should be detected as integer
        for col in schema_info.columns:
            assert col['type'] == 'integer'


class TestMissingValueEdgeCases:
    """Test edge cases for missing value handling."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.handler = MissingValueHandler()
    
    def test_all_missing_dataframe(self):
        """Test handling DataFrame with all missing values."""
        all_missing_df = pd.DataFrame({
            'col1': [None, None, None],
            'col2': [np.nan, np.nan, np.nan],
            'col3': [pd.NA, pd.NA, pd.NA]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(all_missing_df, config)
        
        # Should handle gracefully
        assert result.success
        assert result.metadata["original_missing"] == 9  # 3x3 all missing
    
    def test_no_missing_values(self):
        """Test handling DataFrame with no missing values."""
        no_missing_df = pd.DataFrame({
            'col1': [1, 2, 3, 4, 5],
            'col2': ['a', 'b', 'c', 'd', 'e']
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(no_missing_df, config)
        
        assert result.success
        assert result.metadata["original_missing"] == 0
        assert len(result.issues_resolved) == 0
        pd.testing.assert_frame_equal(result.data, no_missing_df)
    
    def test_single_missing_value(self):
        """Test handling single missing value."""
        single_missing_df = pd.DataFrame({
            'col1': [1, 2, None, 4, 5]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(single_missing_df, config)
        
        assert result.success
        assert result.data['col1'].isnull().sum() == 0
        assert result.metadata["original_missing"] == 1
        assert result.metadata["missing_resolved"] == 1
    
    def test_extreme_missing_ratio(self):
        """Test handling extremely high missing value ratio."""
        # 99% missing values
        high_missing_df = pd.DataFrame({
            'mostly_missing': [1] + [None] * 99
        })
        
        config = {"strategy": "auto", "threshold": 0.5}
        result = self.handler.process(high_missing_df, config)
        
        # Should handle gracefully, likely by dropping rows
        assert result.success
    
    def test_infinite_values(self):
        """Test handling infinite values (treated as missing)."""
        infinite_df = pd.DataFrame({
            'with_inf': [1, 2, float('inf'), 4, -float('inf')]
        })
        
        config = {"strategy": "median"}
        result = self.handler.process(infinite_df, config)
        
        assert result.success
        # Infinite values should be handled appropriately
    
    def test_very_large_dataset_missing_values(self):
        """Test missing value handling on very large dataset."""
        # Create large dataset with missing values
        n_rows = 100000
        large_df = pd.DataFrame({
            'col1': [i if i % 10 != 0 else None for i in range(n_rows)],
            'col2': [f'text_{i}' if i % 15 != 0 else None for i in range(n_rows)]
        })
        
        config = {"strategy": "auto"}
        result = self.handler.process(large_df, config)
        
        assert result.success
        assert result.data.shape[0] <= n_rows  # May remove some rows
        assert result.metadata["original_missing"] > 0
    
    def test_inconsistent_data_types_with_missing(self):
        """Test missing value handling with inconsistent data types."""
        inconsistent_df = pd.DataFrame({
            'mixed_col': [1, 'text', 3.14, None, True, None, 'another_text']
        })
        
        config = {"strategy": "mode"}
        result = self.handler.process(inconsistent_df, config)
        
        assert result.success
        # Should handle mixed types gracefully
        assert result.data['mixed_col'].isnull().sum() <= inconsistent_df['mixed_col'].isnull().sum()


class TestPipelineEdgeCases:
    """Test edge cases for the complete pipeline."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.pipeline = DataCleaningPipeline()
    
    def test_empty_dataframe_pipeline(self):
        """Test pipeline with empty DataFrame."""
        empty_df = pd.DataFrame()
        
        result = self.pipeline.clean_data(empty_df, data_id="empty_pipeline_test")
        
        # Should handle gracefully
        assert isinstance(result.status, str)
        assert result.records_processed == 0
    
    def test_single_row_pipeline(self):
        """Test pipeline with single row."""
        single_row_df = pd.DataFrame({
            'id': [1],
            'name': ['John'],
            'age': [25]
        })
        
        result = self.pipeline.clean_data(single_row_df, data_id="single_row_pipeline_test")
        
        assert result.records_processed == 1
        # Should complete successfully even with minimal data
    
    def test_problematic_data_pipeline(self):
        """Test pipeline with highly problematic data."""
        problematic_df = pd.DataFrame({
            'all_null': [None, None, None, None, None],
            'mixed_types': [1, 'text', 3.14, True, None],
            'extreme_values': [float('inf'), -float('inf'), 1e20, -1e20, 0],
            'special_chars': ['@#$', '!@#$%^&*()', None, '', '   '],
            'unicode': ['café', '北京', '🚀', None, 'test']
        })
        
        result = self.pipeline.clean_data(problematic_df, data_id="problematic_pipeline_test")
        
        # Should handle gracefully without crashing
        assert isinstance(result.status, str)
        assert result.records_processed == 5
    
    def test_very_wide_dataframe(self):
        """Test pipeline with very wide DataFrame (many columns)."""
        # Create DataFrame with 1000 columns
        wide_data = {f'col_{i}': [1, 2, 3, 4, 5] for i in range(1000)}
        wide_df = pd.DataFrame(wide_data)
        
        # Add some missing values
        for i in range(0, 1000, 100):
            wide_df.loc[0, f'col_{i}'] = None
        
        result = self.pipeline.clean_data(wide_df, data_id="wide_pipeline_test")
        
        assert result.records_processed == 5
        # Should handle wide data efficiently
    
    def test_invalid_file_path(self):
        """Test pipeline with invalid file path."""
        with pytest.raises(Exception):
            # Should raise an exception for invalid file path
            self.pipeline.clean_data("/nonexistent/path/file.csv", data_id="invalid_file_test")
    
    def test_unsupported_file_format(self):
        """Test pipeline with unsupported file format."""
        with pytest.raises(Exception):
            # Should raise an exception for unsupported format
            self.pipeline.clean_data("test.unsupported", data_id="unsupported_format_test")
    
    def test_memory_intensive_operations(self):
        """Test pipeline with memory-intensive operations."""
        # Create dataset that might cause memory issues
        memory_intensive_df = pd.DataFrame({
            'large_text': ['x' * 10000 for _ in range(1000)],  # Large text fields
            'numbers': list(range(1000)),
            'duplicates': [1, 2, 3] * 334  # Many duplicates
        })
        
        # Add missing values
        memory_intensive_df.loc[::10, 'large_text'] = None
        
        result = self.pipeline.clean_data(memory_intensive_df, data_id="memory_intensive_test")
        
        # Should complete without memory errors
        assert isinstance(result.status, str)
        assert result.records_processed > 0
    
    def test_concurrent_pipeline_executions(self):
        """Test concurrent pipeline executions."""
        import threading
        import queue
        
        def run_pipeline(data, result_queue, thread_id):
            """Run pipeline in separate thread."""
            try:
                result = self.pipeline.clean_data(data, data_id=f"concurrent_test_{thread_id}")
                result_queue.put(("success", result, thread_id))
            except Exception as e:
                result_queue.put(("error", str(e), thread_id))
        
        # Create test data
        test_data = pd.DataFrame({
            'col1': [1, None, 3, 4, 5],
            'col2': ['a', 'b', None, 'd', 'e']
        })
        
        # Run concurrent executions
        n_threads = 3
        threads = []
        result_queue = queue.Queue()
        
        for i in range(n_threads):
            thread = threading.Thread(
                target=run_pipeline,
                args=(test_data.copy(), result_queue, i)
            )
            threads.append(thread)
            thread.start()
        
        # Wait for completion
        for thread in threads:
            thread.join()
        
        # Check results
        results = []
        while not result_queue.empty():
            results.append(result_queue.get())
        
        assert len(results) == n_threads
        for status, result, thread_id in results:
            assert status == "success"
            assert result.records_processed > 0


class TestDataTypeDetectionEdgeCases:
    """Test edge cases for data type detection."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = DataTypeDetector()
    
    def test_ambiguous_numeric_strings(self):
        """Test detection of ambiguous numeric strings."""
        ambiguous_df = pd.DataFrame({
            'phone_numbers': ['123-456-7890', '987-654-3210', '555-123-4567'],
            'zip_codes': ['12345', '67890', '54321'],
            'ids': ['001', '002', '003'],
            'mixed_numbers': ['1.0', '2', '3.14', '4.0']
        })
        
        types = self.detector.detect_types(ambiguous_df)
        
        # Should detect appropriate types
        assert types['phone_numbers'] == 'phone'
        # zip_codes might be detected as integer or text depending on implementation
        assert types['zip_codes'] in ['integer', 'text']
        assert types['ids'] in ['integer', 'text']
        assert types['mixed_numbers'] == 'float'
    
    def test_boolean_edge_cases(self):
        """Test boolean detection edge cases."""
        boolean_edge_df = pd.DataFrame({
            'classic_bool': ['true', 'false', 'true', 'false'],
            'numeric_bool': ['1', '0', '1', '0'],
            'yes_no': ['yes', 'no', 'yes', 'no'],
            'mixed_case': ['True', 'FALSE', 'true', 'False'],
            'with_nulls': ['true', 'false', None, 'true']
        })
        
        types = self.detector.detect_types(boolean_edge_df)
        
        # All should be detected as boolean
        for col in boolean_edge_df.columns:
            assert types[col] == 'boolean'
    
    def test_datetime_edge_cases(self):
        """Test datetime detection edge cases."""
        datetime_edge_df = pd.DataFrame({
            'iso_dates': ['2024-01-01', '2024-12-31', '2023-06-15'],
            'us_dates': ['01/01/2024', '12/31/2024', '06/15/2023'],
            'timestamps': ['2024-01-01 12:00:00', '2024-01-01 23:59:59'],
            'partial_dates': ['2024-01', '2024-12', '2023-06'],
            'with_timezone': ['2024-01-01T12:00:00Z', '2024-01-01T12:00:00+05:00']
        })
        
        types = self.detector.detect_types(datetime_edge_df)
        
        # Most should be detected as datetime
        for col in datetime_edge_df.columns:
            assert types[col] in ['datetime', 'text']  # Some might fall back to text
    
    def test_email_edge_cases(self):
        """Test email detection edge cases."""
        email_edge_df = pd.DataFrame({
            'valid_emails': ['user@domain.com', 'test@example.org', 'admin@site.net'],
            'complex_emails': ['user.name+tag@domain.co.uk', 'test123@sub.domain.com'],
            'edge_case_emails': ['a@b.co', 'very.long.email.address@very.long.domain.name.com'],
            'invalid_emails': ['not_an_email', '@domain.com', 'user@', 'user@domain']
        })
        
        types = self.detector.detect_types(email_edge_df)
        
        # Valid emails should be detected as email
        assert types['valid_emails'] == 'email'
        assert types['complex_emails'] == 'email'
        # Edge cases might be detected as email or text
        assert types['edge_case_emails'] in ['email', 'text']
        # Invalid emails should not be detected as email
        assert types['invalid_emails'] == 'text'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
