"""Unit tests for schema detection."""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime

from universal_cleaning_pipeline.schema_detection import SchemaDetector, DataTypeDetector


class TestDataTypeDetector:
    """Test cases for DataTypeDetector."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = DataTypeDetector()
    
    def test_detect_integer_type(self):
        """Test integer type detection."""
        data = pd.DataFrame({
            'int_col': [1, 2, 3, 4, 5]
        })
        
        types = self.detector.detect_types(data)
        assert types['int_col'] == 'integer'
    
    def test_detect_float_type(self):
        """Test float type detection."""
        data = pd.DataFrame({
            'float_col': [1.1, 2.2, 3.3, 4.4, 5.5]
        })
        
        types = self.detector.detect_types(data)
        assert types['float_col'] == 'float'
    
    def test_detect_text_type(self):
        """Test text type detection."""
        data = pd.DataFrame({
            'text_col': ['hello', 'world', 'test', 'data', 'cleaning']
        })
        
        types = self.detector.detect_types(data)
        assert types['text_col'] == 'text'
    
    def test_detect_email_type(self):
        """Test email type detection."""
        data = pd.DataFrame({
            'email_col': [
                'user1@example.com',
                'user2@test.org', 
                'admin@company.net',
                'support@service.io'
            ]
        })
        
        types = self.detector.detect_types(data)
        assert types['email_col'] == 'email'
    
    def test_detect_boolean_type(self):
        """Test boolean type detection."""
        data = pd.DataFrame({
            'bool_col': ['true', 'false', 'true', 'false', 'true']
        })
        
        types = self.detector.detect_types(data)
        assert types['bool_col'] == 'boolean'
    
    def test_detect_datetime_type(self):
        """Test datetime type detection."""
        data = pd.DataFrame({
            'date_col': [
                '2024-01-01',
                '2024-01-02',
                '2024-01-03',
                '2024-01-04'
            ]
        })
        
        types = self.detector.detect_types(data)
        assert types['date_col'] == 'datetime'
    
    def test_detect_categorical_type(self):
        """Test categorical type detection."""
        data = pd.DataFrame({
            'cat_col': ['A', 'B', 'A', 'C', 'B', 'A', 'C', 'B'] * 10
        })
        
        types = self.detector.detect_types(data)
        assert types['cat_col'] == 'categorical'
    
    def test_mixed_data_types(self):
        """Test detection with mixed data types."""
        data = pd.DataFrame({
            'integers': [1, 2, 3, 4, 5],
            'floats': [1.1, 2.2, 3.3, 4.4, 5.5],
            'texts': ['hello', 'world', 'test', 'data', 'cleaning'],
            'emails': ['user1@example.com', 'user2@test.org', 'admin@company.net', 'support@service.io', 'contact@help.com'],
            'booleans': ['true', 'false', 'true', 'false', 'true']
        })
        
        types = self.detector.detect_types(data)
        
        assert types['integers'] == 'integer'
        assert types['floats'] == 'float'
        assert types['texts'] == 'text'
        assert types['emails'] == 'email'
        assert types['booleans'] == 'boolean'


class TestSchemaDetector:
    """Test cases for SchemaDetector."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.detector = SchemaDetector()
    
    def test_detect_schema_basic(self):
        """Test basic schema detection."""
        data = pd.DataFrame({
            'id': [1, 2, 3, 4, 5],
            'name': ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'],
            'age': [25, 30, 35, 28, 32],
            'email': ['alice@example.com', 'bob@test.org', 'charlie@company.net', 'diana@service.io', 'eve@help.com'],
            'active': ['true', 'false', 'true', 'true', 'false']
        })
        
        schema_info = self.detector.detect_schema(data, "test_data_001")
        
        # Check basic properties
        assert schema_info.data_id == "test_data_001"
        assert schema_info.confidence > 0.0
        assert len(schema_info.columns) == 5
        
        # Check column types
        column_types = {col['name']: col['type'] for col in schema_info.columns}
        assert column_types['id'] == 'integer'
        assert column_types['name'] == 'text'
        assert column_types['age'] == 'integer'
        assert column_types['email'] == 'email'
        assert column_types['active'] == 'boolean'
    
    def test_detect_schema_with_missing_values(self):
        """Test schema detection with missing values."""
        data = pd.DataFrame({
            'id': [1, 2, 3, None, 5],
            'name': ['Alice', None, 'Charlie', 'Diana', 'Eve'],
            'score': [85.5, 92.0, None, 78.5, 88.0]
        })
        
        schema_info = self.detector.detect_schema(data, "test_data_002")
        
        # Check that schema is detected despite missing values
        assert len(schema_info.columns) == 3
        assert schema_info.confidence > 0.0
        
        # Check nullable flags
        nullable_flags = {col['name']: col['nullable'] for col in schema_info.columns}
        assert nullable_flags['id'] == True
        assert nullable_flags['name'] == True
        assert nullable_flags['score'] == True
    
    def test_data_profile_generation(self):
        """Test data profile generation."""
        data = pd.DataFrame({
            'col1': range(100),
            'col2': ['text'] * 100,
            'col3': [1.5] * 100
        })
        
        schema_info = self.detector.detect_schema(data, "test_data_003")
        
        profile = schema_info.data_profile
        
        assert profile['row_count'] == 100
        assert profile['column_count'] == 3
        assert profile['memory_usage_mb'] > 0
        assert 'data_types' in profile
    
    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        # High confidence data (clear types)
        high_conf_data = pd.DataFrame({
            'integers': [1, 2, 3, 4, 5],
            'emails': ['user1@example.com', 'user2@test.org', 'admin@company.net', 'support@service.io', 'contact@help.com']
        })
        
        high_conf_schema = self.detector.detect_schema(high_conf_data, "high_conf")
        
        # Low confidence data (mixed/unclear types)
        low_conf_data = pd.DataFrame({
            'mixed': ['1', 'text', '3.14', 'another_text', '5'],
            'unclear': [None, None, 'value', None, None]
        })
        
        low_conf_schema = self.detector.detect_schema(low_conf_data, "low_conf")
        
        # High confidence should be higher than low confidence
        assert high_conf_schema.confidence > low_conf_schema.confidence


if __name__ == "__main__":
    pytest.main([__file__])
