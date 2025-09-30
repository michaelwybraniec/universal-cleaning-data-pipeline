# Universal Data Cleaning Pipeline

A comprehensive, scalable data cleaning pipeline that automatically adapts to any data schema and handles common data quality issues including missing values, duplicates, inconsistencies, outliers, noise, and bias.

## 🎯 Project Goals

1. **Develop a universal data cleaning pipeline** that adapts to any data schema
2. **Implement comprehensive data quality standards** and cleaning procedures
3. **Handle common data engineering issues**: missing values, duplicates, inconsistencies, outliers, noise, bias
4. **Ensure data integrity** with no data leaks or losses
5. **Create high-performance, scalable solution** for large datasets
6. **Provide user-friendly API interfaces** for easy integration

## 🏗️ Architecture Overview

### Core Components
- **Schema Detection Engine**: Automatically infers data types, relationships, and constraints
- **Data Quality Assessment**: Comprehensive quality metrics and monitoring
- **Cleaning Pipeline**: Modular, configurable cleaning operations
- **API Gateway**: RESTful interfaces for easy integration
- **Monitoring Dashboard**: Real-time quality metrics and alerting

### Technology Stack
- **Python** (primary language)
- **Pandas & NumPy** (data manipulation)
- **Dask** (parallel computing for large datasets)
- **PySpark** (distributed processing)
- **Great Expectations** (data validation)
- **Pyjanitor** (extended data cleaning functions)
- **PyOD** (outlier detection)
- **AlphaClean** (automated pipeline generation)
- **MongoDB** (NoSQL document storage)
- **Cassandra** (scalable NoSQL database)
- **FastAPI** (high-performance API framework)
- **Apache Kafka** (real-time data streaming)

## 📁 Project Structure

```
universal-cleaning-data-pipeline/
├── agentic-sdlc/           # Agentic SDLC documentation and workflow
│   ├── AWP.md             # Agentic Workflow Protocol
│   ├── ASDLC.md           # Agentic SDLC plan
│   ├── README.md          # SDLC documentation
│   └── tasks/             # Project tasks and backlog
├── src/                   # Source code
│   ├── core/             # Core pipeline components
│   ├── api/              # API endpoints and services
│   ├── utils/            # Utility functions and helpers
│   └── config/           # Configuration files
├── docs/                 # Documentation
│   ├── research-data-cleaning-standards.md
│   ├── requirements-analysis.md
│   └── api/              # API documentation
├── tests/                # Test suites
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── performance/      # Performance tests
├── data/                 # Sample data and test datasets
├── examples/             # Usage examples and tutorials
└── README.md             # This file
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Docker and Docker Compose (optional, for full deployment)
- Git

### Installation
```bash
# Clone the repository
git clone https://github.com/your-org/universal-cleaning-data-pipeline.git
cd universal-cleaning-data-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .

# Run tests
pytest tests/
```

### Quick Start - Python Library
```python
from universal_cleaning_pipeline import DataCleaningPipeline, QualityAssessor
from universal_cleaning_pipeline.cleaning import MissingValueHandler
import pandas as pd

# Load your data
df = pd.read_csv("path/to/your/data.csv")

# Assess data quality
assessor = QualityAssessor()
quality_report = assessor.assess_quality(df, "my_dataset")
print(f"Overall Quality Score: {quality_report.overall_score:.3f}")

# Handle missing values
handler = MissingValueHandler()
result = handler.process(df, {"strategy": "auto"})
cleaned_df = result.data

# Run the complete pipeline
pipeline = DataCleaningPipeline()
cleaned_data = pipeline.clean_data(df)
```

### Quick Start - REST API
```bash
# Start the API server (runs on port 7777 by default)
uvicorn universal_cleaning_pipeline.api.main:app --host 0.0.0.0 --port 7777 --reload

# Or use Python
python -m uvicorn universal_cleaning_pipeline.api.main:app --port 7777 --reload
```

**API Endpoints:**
- 📚 **Interactive Docs**: http://localhost:7777/docs
- 📖 **ReDoc**: http://localhost:7777/redoc
- ✅ **Health Check**: http://localhost:7777/api/v1/health

**Example API Usage:**
```bash
# Check health
curl http://localhost:7777/api/v1/health

# Get sample data
curl http://localhost:7777/api/v1/data/sample

# Upload and analyze a CSV file
curl -X POST http://localhost:7777/api/v1/data/upload \
  -F "file=@your_data.csv"

# Process data through cleaning pipeline
curl -X POST http://localhost:7777/api/v1/pipeline/process \
  -H "Content-Type: application/json" \
  -d '{"data": [...], "operations": ["missing_values", "outliers", "duplicates"]}'
```

### Demo Script
```bash
# Run the comprehensive demo
python demo.py
```

This will demonstrate:
- Creating messy data with various quality issues
- Quality assessment across 6 dimensions
- Missing value analysis and handling
- Before/after comparison with quality improvement metrics

## 📊 Features

### Data Quality Issues Handled
- ✅ **Missing Values**: Multiple imputation strategies (mean, median, mode, regression, KNN, ML-based)
- ✅ **Duplicates**: Exact and fuzzy duplicate detection with configurable similarity thresholds
- ✅ **Inconsistencies**: Format, value, and structural inconsistency detection and correction
- ✅ **Outliers**: Statistical and ML-based outlier detection (Z-score, IQR, Isolation Forest, LOF)
- ✅ **Noise**: Filtering and smoothing techniques for noise reduction
- ✅ **Bias**: Bias detection and mitigation using fairness metrics

### Key Capabilities
- 🔍 **Automatic Schema Detection**: No manual configuration required
- ⚡ **High Performance**: Parallel and distributed processing for large datasets
- 🔒 **Data Integrity**: Zero data loss with comprehensive audit trails
- 📈 **Scalability**: Horizontal and vertical scaling capabilities
- 🛡️ **Security**: Encryption, access control, and compliance features
- 📚 **Documentation**: Comprehensive API documentation and tutorials
- 🌐 **REST API**: FastAPI-based API with automatic OpenAPI documentation

## 🌐 REST API

The pipeline includes a production-ready REST API built with FastAPI.

### API Features
- ✅ Interactive API documentation (Swagger UI)
- ✅ Alternative documentation (ReDoc)
- ✅ Automatic request/response validation
- ✅ CORS support for cross-origin requests
- ✅ Rate limiting and security middleware
- ✅ Health check endpoints
- ✅ File upload support for CSV data

### API Endpoints

#### Health & Status
- `GET /` - Root endpoint with API information
- `GET /api/v1/health` - Health check with timestamp and version

#### Data Operations
- `POST /api/v1/data/upload` - Upload CSV file for analysis
- `GET /api/v1/data/sample` - Get sample data for testing

#### Pipeline Operations
- `POST /api/v1/pipeline/process` - Process data through cleaning pipeline
- `GET /api/v1/pipeline/operations` - List available cleaning operations

#### Quality Assessment
- `POST /api/v1/quality/assess` - Assess data quality
- `GET /api/v1/quality/dimensions` - Get quality assessment dimensions

### Starting the API

**Development Mode:**
```bash
uvicorn universal_cleaning_pipeline.api.main:app --port 7777 --reload
```

**Production Mode:**
```bash
uvicorn universal_cleaning_pipeline.api.main:app --host 0.0.0.0 --port 7777 --workers 4
```

**Using Docker:**
```bash
docker-compose up api
```

### API Configuration

Configure the API using environment variables or a `.env` file:

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=7777
DEBUG=true
LOG_LEVEL=INFO

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Security
SECRET_KEY=your-secret-key-here

# Processing Limits
MAX_WORKERS=4
CHUNK_SIZE=10000
MAX_FILE_SIZE_MB=100

# Database (optional for advanced features)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=pipeline_db

MONGODB_URL=mongodb://localhost:27017
REDIS_URL=redis://localhost:6379
```

## 🎯 Success Criteria

- **Schema Adaptability**: Process any data structure without manual configuration
- **Data Quality**: Eliminate duplicates, missing values, inconsistencies, outliers, noise, and bias
- **Performance**: Handle large datasets efficiently with parallel and distributed processing
- **Data Integrity**: Zero data loss or leakage during cleaning operations
- **Usability**: Intuitive API with comprehensive documentation
- **Scalability**: Maintain performance as data volume increases
- **Security**: Ensure data privacy and prevent unauthorized access

## 📈 Performance Metrics

- **Processing Speed**: 1M+ records per minute
- **API Response Time**: < 100ms for simple operations, < 1s for complex operations
- **Availability**: 99.9% uptime with < 5 minute recovery time
- **Scalability**: Support 1000+ concurrent users
- **Data Volume**: Handle datasets up to 100GB efficiently

## 🔧 Development

### Project Workflow
This project follows the **Agentic Workflow Protocol (AWP)** for human-AI collaboration. See `agentic-sdlc/AWP.md` for detailed workflow procedures.

### Current Status
- ✅ **Task 1**: Research & Analysis - Comprehensive research on data cleaning standards and common quality issues completed
- ✅ **Task 2**: Design - Modular architecture with automatic schema detection designed and documented
- ✅ **Task 3**: Implementation - Core pipeline with Python, schema detection, cleaning modules, and API endpoints implemented
- ✅ **Task 4**: Testing - Comprehensive test suite with unit, integration, performance, and edge case tests completed
- ✅ **Task 5**: Deployment - Production-ready Docker, Kubernetes, CI/CD, monitoring, and security configurations completed
- 🔄 **Task 6**: Maintenance - Ongoing updates and support for new data formats and quality issues

### Contributing
1. Read the AWP documentation in `agentic-sdlc/`
2. Follow the commit standard (see `agentic-sdlc/commitStandard.md`)
3. Reference step numbers in commit messages
4. Ensure all changes are validated before proceeding

## 📚 Documentation

- [Research & Analysis](docs/research-data-cleaning-standards.md) - Comprehensive research on data cleaning standards
- [Requirements Analysis](docs/requirements-analysis.md) - Detailed functional and non-functional requirements
- [Architecture Design](docs/architecture-design.md) - Comprehensive system architecture and component design
- [API Specification](docs/api-specification.md) - Complete API reference with endpoints and examples
- [Database Schema](docs/database-schema.md) - Database design for PostgreSQL, MongoDB, and Redis
- [Agentic Workflow Protocol](agentic-sdlc/AWP.md) - Project workflow and collaboration guidelines

## 🤝 Collaboration

This project is developed using the **Agentic SDLC** approach, where humans and AI agents collaborate throughout the development lifecycle. The workflow is governed by the **Agentic Workflow Protocol (AWP)** to ensure transparency, clarity, and effective collaboration.

### Team Roles
- **Human Developer**: Project oversight and critical decisions
- **AI Agents**: Implementation, testing, documentation, and analysis
- **Approver**: Human-only role for final validation and approval

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OVERVIBING.COM** - Community and resources
- **ONE-FRONT.COM** - Project leadership and authorship
- **Agentic SDLC** - Collaborative development methodology

---

**Status**: 🚧 In Development  
**Version**: 0.1.0  
**Last Updated**: 2024-01-XX
