"""
Universal Data Cleaning Pipeline

A comprehensive, scalable data cleaning pipeline that automatically adapts to any data schema
and handles common data quality issues including missing values, duplicates, inconsistencies,
outliers, noise, and bias.
"""

__version__ = "0.1.0"
__author__ = "Michael Wybraniec"
__email__ = "michael@one-front.com"

from .core.pipeline import DataCleaningPipeline
from .core.manager import PipelineManager
from .schema_detection.detector import SchemaDetector
from .quality.assessor import QualityAssessor
from .api.client import DataCleaningClient

__all__ = [
    "DataCleaningPipeline",
    "PipelineManager", 
    "SchemaDetector",
    "QualityAssessor",
    "DataCleaningClient",
]
