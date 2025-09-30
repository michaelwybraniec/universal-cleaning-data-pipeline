"""Main data cleaning pipeline implementation."""

import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import uuid

import pandas as pd
from pydantic import BaseModel

from ..schema_detection import SchemaDetector
from ..cleaning import (
    MissingValueHandler,
    DuplicateDetector,
    InconsistencyResolver,
    OutlierDetector,
    NoiseReducer,
    BiasMitigator
)
from ..quality import QualityAssessor
from .base import BaseCleaningModule

logger = logging.getLogger(__name__)


class PipelineConfig(BaseModel):
    """Pipeline configuration model."""
    
    missing_values: Dict[str, Any] = {
        "strategy": "auto",
        "numeric_strategy": "median",
        "categorical_strategy": "mode",
        "threshold": 0.5
    }
    duplicates: Dict[str, Any] = {
        "method": "exact",
        "threshold": 0.85,
        "keep": "first"
    }
    inconsistencies: Dict[str, Any] = {
        "standardize_formats": True,
        "normalize_values": True
    }
    outliers: Dict[str, Any] = {
        "method": "isolation_forest",
        "contamination": 0.1,
        "action": "flag"
    }
    noise: Dict[str, Any] = {
        "method": "gaussian_filter",
        "sigma": 1.0
    }
    bias: Dict[str, Any] = {
        "detect_bias": True,
        "mitigation_strategy": "resampling"
    }
    validation: Dict[str, Any] = {
        "enabled": True,
        "strict_mode": False
    }


class PipelineResult(BaseModel):
    """Pipeline execution result model."""
    
    execution_id: str
    pipeline_id: str
    data_id: str
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    records_processed: int
    records_cleaned: int
    records_removed: int
    quality_improvement: float
    issues_resolved: List[Dict[str, Any]]
    output_data_id: Optional[str] = None
    error_message: Optional[str] = None


class DataCleaningPipeline:
    """Main data cleaning pipeline orchestrator."""
    
    def __init__(self, config: Optional[PipelineConfig] = None):
        """
        Initialize the data cleaning pipeline.
        
        Args:
            config: Pipeline configuration, uses defaults if not provided
        """
        self.config = config or PipelineConfig()
        self.pipeline_id = str(uuid.uuid4())
        
        # Initialize components
        self.schema_detector = SchemaDetector()
        self.quality_assessor = QualityAssessor()
        
        # Initialize cleaning modules
        self.cleaning_modules = {
            "missing_values": MissingValueHandler(),
            "duplicates": DuplicateDetector(),
            "inconsistencies": InconsistencyResolver(),
            "outliers": OutlierDetector(),
            "noise": NoiseReducer(),
            "bias": BiasMitigator()
        }
        
        logger.info(f"Initialized DataCleaningPipeline with ID: {self.pipeline_id}")
    
    def clean_data(
        self,
        data: Union[pd.DataFrame, str],
        data_id: Optional[str] = None,
        custom_config: Optional[Dict[str, Any]] = None
    ) -> PipelineResult:
        """
        Clean the provided data using the configured pipeline.
        
        Args:
            data: DataFrame to clean or path to data file
            data_id: Unique identifier for the data
            custom_config: Optional configuration overrides
            
        Returns:
            PipelineResult with cleaning results and metadata
        """
        execution_id = str(uuid.uuid4())
        data_id = data_id or str(uuid.uuid4())
        started_at = datetime.utcnow()
        
        logger.info(f"Starting pipeline execution {execution_id} for data {data_id}")
        
        try:
            # Load data if path provided
            if isinstance(data, str):
                data = self._load_data(data)
            
            original_shape = data.shape
            
            # Detect schema
            logger.info("Detecting data schema...")
            schema_info = self.schema_detector.detect_schema(data, data_id)
            
            # Initial quality assessment
            logger.info("Performing initial quality assessment...")
            initial_quality = self.quality_assessor.assess_quality(data, schema_info)
            
            # Create optimal pipeline configuration
            if custom_config:
                effective_config = self._merge_config(custom_config)
            else:
                effective_config = self._create_optimal_config(data, schema_info, initial_quality)
            
            # Execute cleaning pipeline
            cleaned_data, issues_resolved = self._execute_cleaning_pipeline(
                data, schema_info, effective_config
            )
            
            # Final quality assessment
            logger.info("Performing final quality assessment...")
            final_quality = self.quality_assessor.assess_quality(cleaned_data, schema_info)
            
            # Calculate results
            completed_at = datetime.utcnow()
            duration = (completed_at - started_at).total_seconds()
            quality_improvement = final_quality.overall_score - initial_quality.overall_score
            
            result = PipelineResult(
                execution_id=execution_id,
                pipeline_id=self.pipeline_id,
                data_id=data_id,
                status="completed",
                started_at=started_at,
                completed_at=completed_at,
                duration_seconds=duration,
                records_processed=original_shape[0],
                records_cleaned=cleaned_data.shape[0],
                records_removed=original_shape[0] - cleaned_data.shape[0],
                quality_improvement=quality_improvement,
                issues_resolved=issues_resolved,
                output_data_id=f"{data_id}_cleaned"
            )
            
            logger.info(f"Pipeline execution completed successfully in {duration:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {str(e)}")
            
            result = PipelineResult(
                execution_id=execution_id,
                pipeline_id=self.pipeline_id,
                data_id=data_id,
                status="failed",
                started_at=started_at,
                completed_at=datetime.utcnow(),
                records_processed=0,
                records_cleaned=0,
                records_removed=0,
                quality_improvement=0.0,
                issues_resolved=[],
                error_message=str(e)
            )
            
            return result
    
    def _load_data(self, file_path: str) -> pd.DataFrame:
        """Load data from file path."""
        if file_path.endswith('.csv'):
            return pd.read_csv(file_path)
        elif file_path.endswith('.json'):
            return pd.read_json(file_path)
        elif file_path.endswith('.parquet'):
            return pd.read_parquet(file_path)
        elif file_path.endswith(('.xlsx', '.xls')):
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path}")
    
    def _merge_config(self, custom_config: Dict[str, Any]) -> PipelineConfig:
        """Merge custom configuration with default configuration."""
        config_dict = self.config.dict()
        
        # Deep merge custom config
        for key, value in custom_config.items():
            if key in config_dict and isinstance(config_dict[key], dict) and isinstance(value, dict):
                config_dict[key].update(value)
            else:
                config_dict[key] = value
        
        return PipelineConfig(**config_dict)
    
    def _create_optimal_config(
        self,
        data: pd.DataFrame,
        schema_info: Any,
        quality_report: Any
    ) -> PipelineConfig:
        """Create optimal configuration based on data characteristics."""
        config_dict = self.config.dict()
        
        # Adjust missing value strategy based on data
        missing_percentage = data.isnull().sum().sum() / (data.shape[0] * data.shape[1])
        if missing_percentage > 0.3:
            config_dict["missing_values"]["strategy"] = "advanced"
        
        # Adjust duplicate detection based on data size
        if data.shape[0] > 100000:
            config_dict["duplicates"]["method"] = "fuzzy"
            config_dict["duplicates"]["threshold"] = 0.9
        
        # Adjust outlier detection based on numeric columns
        numeric_cols = data.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 5:
            config_dict["outliers"]["method"] = "isolation_forest"
        else:
            config_dict["outliers"]["method"] = "iqr"
        
        return PipelineConfig(**config_dict)
    
    def _execute_cleaning_pipeline(
        self,
        data: pd.DataFrame,
        schema_info: Any,
        config: PipelineConfig
    ) -> tuple[pd.DataFrame, List[Dict[str, Any]]]:
        """Execute the cleaning pipeline steps."""
        
        cleaned_data = data.copy()
        issues_resolved = []
        
        # Define pipeline steps in order
        pipeline_steps = [
            ("missing_values", "Missing Value Handling"),
            ("duplicates", "Duplicate Detection"),
            ("inconsistencies", "Inconsistency Resolution"),
            ("outliers", "Outlier Detection"),
            ("noise", "Noise Reduction"),
            ("bias", "Bias Mitigation")
        ]
        
        for step_name, step_description in pipeline_steps:
            logger.info(f"Executing step: {step_description}")
            
            try:
                module = self.cleaning_modules[step_name]
                step_config = getattr(config, step_name)
                
                # Execute cleaning step
                step_result = module.process(cleaned_data, step_config, schema_info)
                
                if step_result.data is not None:
                    cleaned_data = step_result.data
                
                # Record issues resolved
                if step_result.issues_resolved:
                    issues_resolved.extend([
                        {
                            "step": step_name,
                            "type": issue["type"],
                            "count": issue["count"],
                            "strategy": issue.get("strategy", "unknown")
                        }
                        for issue in step_result.issues_resolved
                    ])
                
                logger.info(f"Step {step_description} completed successfully")
                
            except Exception as e:
                logger.warning(f"Step {step_description} failed: {str(e)}")
                # Continue with next step
                continue
        
        return cleaned_data, issues_resolved
    
    def get_pipeline_info(self) -> Dict[str, Any]:
        """Get information about the pipeline configuration."""
        return {
            "pipeline_id": self.pipeline_id,
            "config": self.config.dict(),
            "available_modules": list(self.cleaning_modules.keys()),
            "created_at": datetime.utcnow().isoformat()
        }
    
    def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate pipeline configuration."""
        try:
            PipelineConfig(**config)
            return {"valid": True, "errors": []}
        except Exception as e:
            return {"valid": False, "errors": [str(e)]}
    
    def estimate_processing_time(self, data_shape: tuple) -> float:
        """Estimate processing time based on data size."""
        rows, cols = data_shape
        
        # Base time per million cells (in seconds)
        base_time_per_million = 2.0
        
        # Calculate total cells
        total_cells = rows * cols
        
        # Estimate time
        estimated_time = (total_cells / 1_000_000) * base_time_per_million
        
        # Add overhead for pipeline steps
        step_overhead = len(self.cleaning_modules) * 0.5
        
        return estimated_time + step_overhead
