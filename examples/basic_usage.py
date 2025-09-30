"""Basic usage example for the Universal Data Cleaning Pipeline."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import the pipeline
from universal_cleaning_pipeline import DataCleaningPipeline, SchemaDetector


def create_sample_data():
    """Create sample data with various quality issues."""
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Create base data
    n_rows = 1000
    
    data = {
        # Clean integer column
        'customer_id': range(1, n_rows + 1),
        
        # Text column with missing values
        'name': [f'Customer_{i}' if i % 10 != 0 else None for i in range(n_rows)],
        
        # Numeric column with outliers and missing values
        'age': [
            np.random.normal(35, 10) if i % 20 != 0 else None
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
        ]
    }
    
    # Add some outliers to age
    age_data = [x for x in data['age'] if x is not None]
    for i in range(0, len(age_data), 100):
        if i < len(age_data):
            age_data[i] = 150  # Unrealistic age
    
    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Add some duplicate rows
    duplicate_rows = df.sample(n=50, random_state=42)
    df = pd.concat([df, duplicate_rows], ignore_index=True)
    
    return df


def main():
    """Main example function."""
    
    print("🚀 Universal Data Cleaning Pipeline - Basic Usage Example")
    print("=" * 60)
    
    # Create sample data
    print("\n📊 Creating sample data with quality issues...")
    sample_data = create_sample_data()
    
    print(f"Original data shape: {sample_data.shape}")
    print(f"Missing values: {sample_data.isnull().sum().sum()}")
    print(f"Duplicate rows: {sample_data.duplicated().sum()}")
    
    # Display sample of original data
    print("\n📋 Sample of original data:")
    print(sample_data.head(10))
    
    # Initialize schema detector
    print("\n🔍 Detecting data schema...")
    schema_detector = SchemaDetector()
    schema_info = schema_detector.detect_schema(sample_data, "sample_data_001")
    
    print(f"Schema detection confidence: {schema_info.confidence:.2f}")
    print("Detected column types:")
    for column in schema_info.columns:
        print(f"  - {column['name']}: {column['type']} (confidence: {column['confidence']:.2f})")
    
    # Initialize and configure pipeline
    print("\n🔧 Initializing data cleaning pipeline...")
    pipeline = DataCleaningPipeline()
    
    # Custom configuration for this example
    custom_config = {
        "missing_values": {
            "strategy": "auto",
            "columns": {
                "name": "constant",
                "age": "median"
            },
            "fill_value": "Unknown Customer"
        },
        "duplicates": {
            "method": "exact",
            "keep": "first"
        },
        "inconsistencies": {
            "standardize_formats": True,
            "normalize_values": True
        }
    }
    
    # Clean the data
    print("\n🧹 Cleaning data...")
    result = pipeline.clean_data(
        sample_data,
        data_id="sample_data_001",
        custom_config=custom_config
    )
    
    # Display results
    print(f"\n✅ Pipeline execution completed!")
    print(f"Status: {result.status}")
    print(f"Processing time: {result.duration_seconds:.2f} seconds")
    print(f"Records processed: {result.records_processed}")
    print(f"Records cleaned: {result.records_cleaned}")
    print(f"Records removed: {result.records_removed}")
    print(f"Quality improvement: {result.quality_improvement:.3f}")
    
    print("\n🔧 Issues resolved:")
    for issue in result.issues_resolved:
        print(f"  - {issue['type']}: {issue['count']} issues resolved using {issue['strategy']}")
    
    # Note: In a real implementation, you would access the cleaned data
    # For this example, we'll just show the pipeline information
    print("\n📈 Pipeline Information:")
    pipeline_info = pipeline.get_pipeline_info()
    print(f"Pipeline ID: {pipeline_info['pipeline_id']}")
    print(f"Available modules: {', '.join(pipeline_info['available_modules'])}")
    
    print("\n🎉 Example completed successfully!")
    print("\nNext steps:")
    print("1. Access cleaned data from the result")
    print("2. Save cleaned data to file or database")
    print("3. Generate quality reports")
    print("4. Set up automated pipelines")


if __name__ == "__main__":
    main()
