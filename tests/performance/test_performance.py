"""Performance tests for the Universal Data Cleaning Pipeline."""

import pytest
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import psutil
import os
from typing import Dict, Any, List

from universal_cleaning_pipeline import DataCleaningPipeline, SchemaDetector
from universal_cleaning_pipeline.cleaning.missing_values import MissingValueHandler


class PerformanceMetrics:
    """Helper class to track performance metrics."""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.start_memory = None
        self.end_memory = None
        self.peak_memory = None
        
    def start_monitoring(self):
        """Start performance monitoring."""
        self.start_time = time.time()
        self.start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        self.peak_memory = self.start_memory
        
    def end_monitoring(self):
        """End performance monitoring."""
        self.end_time = time.time()
        self.end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        self.peak_memory = max(self.peak_memory, self.end_memory)
        
    def get_metrics(self) -> Dict[str, float]:
        """Get performance metrics."""
        return {
            "duration_seconds": self.end_time - self.start_time if self.end_time and self.start_time else 0,
            "memory_start_mb": self.start_memory or 0,
            "memory_end_mb": self.end_memory or 0,
            "memory_peak_mb": self.peak_memory or 0,
            "memory_delta_mb": (self.end_memory - self.start_memory) if self.end_memory and self.start_memory else 0
        }


class TestSchemaDetectionPerformance:
    """Performance tests for schema detection."""
    
    def create_performance_data(self, n_rows: int, n_cols: int) -> pd.DataFrame:
        """Create test data for performance testing."""
        np.random.seed(42)
        
        data = {}
        
        # Create columns with different data types
        for i in range(n_cols):
            col_type = i % 6
            
            if col_type == 0:  # Integer
                data[f'int_col_{i}'] = np.random.randint(1, 1000, n_rows)
            elif col_type == 1:  # Float
                data[f'float_col_{i}'] = np.random.normal(50, 15, n_rows)
            elif col_type == 2:  # String
                data[f'str_col_{i}'] = [f'value_{j}_{i}' for j in range(n_rows)]
            elif col_type == 3:  # Email
                data[f'email_col_{i}'] = [f'user{j}@domain{i}.com' for j in range(n_rows)]
            elif col_type == 4:  # Boolean
                data[f'bool_col_{i}'] = np.random.choice(['true', 'false'], n_rows)
            else:  # DateTime
                base_date = datetime.now()
                data[f'date_col_{i}'] = [
                    base_date - timedelta(days=np.random.randint(0, 365))
                    for _ in range(n_rows)
                ]
        
        return pd.DataFrame(data)
    
    @pytest.mark.performance
    def test_schema_detection_small_dataset(self):
        """Test schema detection performance on small dataset."""
        
        # Small dataset: 1K rows, 10 columns
        data = self.create_performance_data(1000, 10)
        detector = SchemaDetector()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        schema_info = detector.detect_schema(data, "perf_test_small")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 5.0  # Should complete in < 5 seconds
        assert perf_metrics["memory_delta_mb"] < 100  # Should not use > 100MB additional memory
        
        # Functionality assertions
        assert schema_info.confidence > 0.0
        assert len(schema_info.columns) == 10
        
        print(f"Small dataset performance: {perf_metrics}")
    
    @pytest.mark.performance
    def test_schema_detection_medium_dataset(self):
        """Test schema detection performance on medium dataset."""
        
        # Medium dataset: 10K rows, 20 columns
        data = self.create_performance_data(10000, 20)
        detector = SchemaDetector()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        schema_info = detector.detect_schema(data, "perf_test_medium")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 15.0  # Should complete in < 15 seconds
        assert perf_metrics["memory_delta_mb"] < 200  # Should not use > 200MB additional memory
        
        # Functionality assertions
        assert schema_info.confidence > 0.0
        assert len(schema_info.columns) == 20
        
        print(f"Medium dataset performance: {perf_metrics}")
    
    @pytest.mark.performance
    @pytest.mark.slow
    def test_schema_detection_large_dataset(self):
        """Test schema detection performance on large dataset."""
        
        # Large dataset: 100K rows, 50 columns
        data = self.create_performance_data(100000, 50)
        detector = SchemaDetector()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        schema_info = detector.detect_schema(data, "perf_test_large")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 60.0  # Should complete in < 1 minute
        assert perf_metrics["memory_delta_mb"] < 500  # Should not use > 500MB additional memory
        
        # Functionality assertions
        assert schema_info.confidence > 0.0
        assert len(schema_info.columns) == 50
        
        print(f"Large dataset performance: {perf_metrics}")
    
    @pytest.mark.performance
    def test_schema_detection_wide_dataset(self):
        """Test schema detection performance on wide dataset (many columns)."""
        
        # Wide dataset: 1K rows, 100 columns
        data = self.create_performance_data(1000, 100)
        detector = SchemaDetector()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        schema_info = detector.detect_schema(data, "perf_test_wide")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 30.0  # Should complete in < 30 seconds
        assert perf_metrics["memory_delta_mb"] < 300  # Should not use > 300MB additional memory
        
        # Functionality assertions
        assert schema_info.confidence > 0.0
        assert len(schema_info.columns) == 100
        
        print(f"Wide dataset performance: {perf_metrics}")


class TestMissingValuePerformance:
    """Performance tests for missing value handling."""
    
    def create_missing_value_data(self, n_rows: int, missing_ratio: float = 0.2) -> pd.DataFrame:
        """Create test data with missing values."""
        np.random.seed(42)
        
        data = {
            'numeric_col': np.random.normal(50, 15, n_rows),
            'text_col': [f'text_{i}' for i in range(n_rows)],
            'category_col': np.random.choice(['A', 'B', 'C', 'D'], n_rows)
        }
        
        df = pd.DataFrame(data)
        
        # Introduce missing values
        n_missing = int(n_rows * missing_ratio)
        for col in df.columns:
            missing_indices = np.random.choice(n_rows, n_missing, replace=False)
            df.loc[missing_indices, col] = None
        
        return df
    
    @pytest.mark.performance
    def test_missing_value_handling_strategies(self):
        """Test performance of different missing value strategies."""
        
        data = self.create_missing_value_data(10000, 0.3)  # 30% missing
        handler = MissingValueHandler()
        
        strategies = ['mean', 'median', 'mode', 'forward_fill', 'backward_fill']
        performance_results = {}
        
        for strategy in strategies:
            config = {"strategy": strategy}
            
            metrics = PerformanceMetrics()
            metrics.start_monitoring()
            
            result = handler.process(data.copy(), config)
            
            metrics.end_monitoring()
            perf_metrics = metrics.get_metrics()
            
            performance_results[strategy] = perf_metrics
            
            # Verify successful completion
            assert result.success
            assert result.data.isnull().sum().sum() <= data.isnull().sum().sum()
            
            # Performance assertion
            assert perf_metrics["duration_seconds"] < 10.0  # Should complete in < 10 seconds
        
        # Print performance comparison
        print("Missing value strategy performance comparison:")
        for strategy, metrics in performance_results.items():
            print(f"  {strategy}: {metrics['duration_seconds']:.3f}s, {metrics['memory_delta_mb']:.1f}MB")
    
    @pytest.mark.performance
    def test_knn_imputation_performance(self):
        """Test KNN imputation performance."""
        
        # Create numeric data for KNN
        n_rows = 5000
        data = pd.DataFrame({
            f'col_{i}': np.random.normal(i * 10, 5, n_rows)
            for i in range(10)
        })
        
        # Add missing values
        for col in data.columns:
            missing_indices = np.random.choice(n_rows, n_rows // 10, replace=False)
            data.loc[missing_indices, col] = None
        
        handler = MissingValueHandler()
        config = {"strategy": "knn"}
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        result = handler.process(data, config)
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 30.0  # KNN can be slower
        assert perf_metrics["memory_delta_mb"] < 200
        
        # Functionality assertions
        assert result.success
        
        print(f"KNN imputation performance: {perf_metrics}")


class TestPipelinePerformance:
    """Performance tests for the complete pipeline."""
    
    def create_realistic_dataset(self, n_rows: int) -> pd.DataFrame:
        """Create realistic dataset with various quality issues."""
        np.random.seed(42)
        
        data = {
            # Clean ID column
            'customer_id': range(1, n_rows + 1),
            
            # Names with missing values
            'name': [
                f'Customer_{i}' if np.random.random() > 0.1 else None
                for i in range(n_rows)
            ],
            
            # Ages with outliers and missing values
            'age': [
                max(18, min(100, np.random.normal(40, 15))) if np.random.random() > 0.05
                else (None if np.random.random() > 0.5 else np.random.choice([5, 150]))
                for _ in range(n_rows)
            ],
            
            # Emails with invalid entries
            'email': [
                f'customer{i}@example.com' if np.random.random() > 0.08
                else ('invalid_email' if np.random.random() > 0.5 else None)
                for i in range(n_rows)
            ],
            
            # Boolean with inconsistent formats
            'is_active': [
                np.random.choice(['true', 'false', 'True', 'False', '1', '0', 'yes', 'no'])
                for _ in range(n_rows)
            ],
            
            # Scores with noise
            'score': [
                max(0, min(100, np.random.normal(75, 15) + np.random.normal(0, 3)))
                for _ in range(n_rows)
            ],
            
            # Categories with inconsistencies
            'category': [
                np.random.choice(['Cat A', 'Category A', 'cat_a', 'CATEGORY_A', 'Cat B', 'Category B'])
                for _ in range(n_rows)
            ]
        }
        
        df = pd.DataFrame(data)
        
        # Add duplicate rows
        n_duplicates = n_rows // 50
        duplicate_indices = np.random.choice(n_rows, n_duplicates, replace=False)
        duplicate_rows = df.iloc[duplicate_indices].copy()
        df = pd.concat([df, duplicate_rows], ignore_index=True)
        
        return df
    
    @pytest.mark.performance
    def test_pipeline_small_dataset_performance(self):
        """Test pipeline performance on small dataset."""
        
        data = self.create_realistic_dataset(1000)
        pipeline = DataCleaningPipeline()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        result = pipeline.clean_data(data, data_id="perf_small")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 10.0  # Should complete in < 10 seconds
        assert perf_metrics["memory_delta_mb"] < 150
        
        # Functionality assertions
        assert result.status == "completed"
        assert result.records_processed > 0
        assert len(result.issues_resolved) > 0
        
        print(f"Small dataset pipeline performance: {perf_metrics}")
    
    @pytest.mark.performance
    def test_pipeline_medium_dataset_performance(self):
        """Test pipeline performance on medium dataset."""
        
        data = self.create_realistic_dataset(10000)
        pipeline = DataCleaningPipeline()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        result = pipeline.clean_data(data, data_id="perf_medium")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 30.0  # Should complete in < 30 seconds
        assert perf_metrics["memory_delta_mb"] < 300
        
        # Functionality assertions
        assert result.status == "completed"
        assert result.records_processed > 0
        
        print(f"Medium dataset pipeline performance: {perf_metrics}")
    
    @pytest.mark.performance
    @pytest.mark.slow
    def test_pipeline_large_dataset_performance(self):
        """Test pipeline performance on large dataset."""
        
        data = self.create_realistic_dataset(50000)
        pipeline = DataCleaningPipeline()
        
        metrics = PerformanceMetrics()
        metrics.start_monitoring()
        
        result = pipeline.clean_data(data, data_id="perf_large")
        
        metrics.end_monitoring()
        perf_metrics = metrics.get_metrics()
        
        # Performance assertions
        assert perf_metrics["duration_seconds"] < 120.0  # Should complete in < 2 minutes
        assert perf_metrics["memory_delta_mb"] < 500
        
        # Functionality assertions
        assert result.status == "completed"
        assert result.records_processed > 0
        
        print(f"Large dataset pipeline performance: {perf_metrics}")
    
    @pytest.mark.performance
    def test_pipeline_memory_efficiency(self):
        """Test pipeline memory efficiency with multiple runs."""
        
        pipeline = DataCleaningPipeline()
        initial_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
        
        # Run multiple pipeline executions
        for i in range(5):
            data = self.create_realistic_dataset(2000)
            result = pipeline.clean_data(data, data_id=f"memory_test_{i}")
            
            assert result.status == "completed"
            
            # Check memory usage doesn't grow excessively
            current_memory = psutil.Process().memory_info().rss / 1024 / 1024
            memory_growth = current_memory - initial_memory
            
            # Memory growth should be reasonable
            assert memory_growth < 200  # Less than 200MB growth
        
        final_memory = psutil.Process().memory_info().rss / 1024 / 1024
        total_growth = final_memory - initial_memory
        
        print(f"Memory efficiency test - Total growth: {total_growth:.1f}MB")
        
        # Total memory growth should be reasonable
        assert total_growth < 300


class TestConcurrentPerformance:
    """Performance tests for concurrent operations."""
    
    @pytest.mark.performance
    def test_multiple_pipeline_instances(self):
        """Test performance with multiple pipeline instances."""
        
        import threading
        import queue
        
        def run_pipeline(data, result_queue, instance_id):
            """Run pipeline in separate thread."""
            try:
                pipeline = DataCleaningPipeline()
                result = pipeline.clean_data(data, data_id=f"concurrent_{instance_id}")
                result_queue.put(("success", result, instance_id))
            except Exception as e:
                result_queue.put(("error", str(e), instance_id))
        
        # Create test data
        base_data = pd.DataFrame({
            'col1': range(1000),
            'col2': [f'text_{i}' for i in range(1000)],
            'col3': np.random.normal(50, 15, 1000)
        })
        
        # Add missing values
        base_data.loc[::10, 'col1'] = None
        base_data.loc[::15, 'col2'] = None
        
        # Run multiple instances concurrently
        n_instances = 3
        threads = []
        result_queue = queue.Queue()
        
        start_time = time.time()
        
        for i in range(n_instances):
            data_copy = base_data.copy()
            thread = threading.Thread(
                target=run_pipeline,
                args=(data_copy, result_queue, i)
            )
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Collect results
        results = []
        while not result_queue.empty():
            results.append(result_queue.get())
        
        # Verify all instances completed successfully
        assert len(results) == n_instances
        for status, result, instance_id in results:
            assert status == "success"
            assert result.status == "completed"
        
        # Performance assertion
        assert total_time < 60.0  # Should complete in reasonable time
        
        print(f"Concurrent pipeline performance: {total_time:.2f}s for {n_instances} instances")


class TestScalabilityBenchmarks:
    """Scalability benchmark tests."""
    
    @pytest.mark.performance
    @pytest.mark.benchmark
    def test_scalability_benchmark(self):
        """Benchmark pipeline scalability across different data sizes."""
        
        sizes = [1000, 5000, 10000, 25000]
        results = []
        
        for size in sizes:
            # Create test data
            data = pd.DataFrame({
                'id': range(size),
                'value': np.random.normal(50, 15, size),
                'category': np.random.choice(['A', 'B', 'C'], size),
                'text': [f'item_{i}' for i in range(size)]
            })
            
            # Add missing values
            data.loc[::10, 'value'] = None
            data.loc[::20, 'category'] = None
            
            # Benchmark pipeline
            pipeline = DataCleaningPipeline()
            
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 / 1024
            
            result = pipeline.clean_data(data, data_id=f"benchmark_{size}")
            
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 / 1024
            
            # Record metrics
            metrics = {
                'size': size,
                'duration': end_time - start_time,
                'memory_delta': end_memory - start_memory,
                'throughput': size / (end_time - start_time),  # records per second
                'success': result.status == "completed"
            }
            
            results.append(metrics)
            
            assert result.status == "completed"
        
        # Print benchmark results
        print("\nScalability Benchmark Results:")
        print("Size\tDuration(s)\tMemory(MB)\tThroughput(rec/s)")
        for metrics in results:
            print(f"{metrics['size']}\t{metrics['duration']:.2f}\t\t{metrics['memory_delta']:.1f}\t\t{metrics['throughput']:.0f}")
        
        # Verify reasonable scalability
        # Throughput shouldn't degrade too much with size
        throughputs = [m['throughput'] for m in results]
        min_throughput = min(throughputs)
        max_throughput = max(throughputs)
        
        # Throughput degradation should be reasonable
        assert min_throughput > max_throughput * 0.1  # At least 10% of max throughput


if __name__ == "__main__":
    # Run performance tests
    pytest.main([
        __file__,
        "-v",
        "-m", "performance",
        "--tb=short"
    ])
