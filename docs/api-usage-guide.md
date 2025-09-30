# API Usage Guide

## Overview

The Universal Data Cleaning Pipeline REST API provides a comprehensive set of endpoints for data quality assessment, cleaning operations, and pipeline management. Built with FastAPI, it offers automatic documentation, request validation, and high performance.

## Table of Contents

- [Getting Started](#getting-started)
- [Authentication](#authentication)
- [Endpoints](#endpoints)
- [Request/Response Examples](#requestresponse-examples)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Best Practices](#best-practices)

## Getting Started

### Starting the API Server

**Development Mode (with auto-reload):**
```bash
uvicorn universal_cleaning_pipeline.api.main:app --host 0.0.0.0 --port 7777 --reload
```

**Production Mode (with multiple workers):**
```bash
uvicorn universal_cleaning_pipeline.api.main:app --host 0.0.0.0 --port 7777 --workers 4
```

### Interactive Documentation

Once the server is running, access the interactive documentation:
- **Swagger UI**: http://localhost:7777/docs
- **ReDoc**: http://localhost:7777/redoc
- **OpenAPI JSON**: http://localhost:7777/openapi.json

## Authentication

For local development, authentication is simplified. In production environments, include an API key in the header:

```bash
curl -H "X-API-Key: your-api-key" http://localhost:7777/api/v1/data/sample
```

## Endpoints

### Health & Status

#### Root Endpoint
```
GET /
```

**Response:**
```json
{
  "message": "Universal Data Cleaning Pipeline API",
  "version": "0.1.0",
  "docs": "/docs",
  "health": "/api/v1/health"
}
```

#### Health Check
```
GET /api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-09-30T18:05:33.655661",
  "version": "0.1.0",
  "uptime": 0.0
}
```

### Data Operations

#### Upload CSV File
```
POST /api/v1/data/upload
```

**Request:**
```bash
curl -X POST http://localhost:7777/api/v1/data/upload \
  -F "file=@data.csv"
```

**Response:**
```json
{
  "message": "File uploaded successfully",
  "analysis": {
    "filename": "data.csv",
    "rows": 1000,
    "columns": 10,
    "column_names": ["id", "name", "age", "email", ...],
    "data_types": {
      "id": "int64",
      "name": "object",
      "age": "float64",
      "email": "object"
    },
    "missing_values": {
      "id": 0,
      "name": 25,
      "age": 10,
      "email": 5
    },
    "memory_usage": 80000
  }
}
```

#### Get Sample Data
```
GET /api/v1/data/sample
```

**Response:**
```json
{
  "data": [
    {"id": 1, "name": "Item 1", "value": 115.2, "category": "A"},
    {"id": 2, "name": "Item 2", "value": 98.7, "category": "B"},
    ...
  ],
  "shape": [100, 4],
  "columns": ["id", "name", "value", "category"]
}
```

### Pipeline Operations

#### Process Data
```
POST /api/v1/pipeline/process
```

**Request:**
```bash
curl -X POST http://localhost:7777/api/v1/pipeline/process \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {"id": 1, "name": "John", "age": 30, "score": 85.5},
      {"id": 2, "name": null, "age": 25, "score": null}
    ],
    "operations": ["missing_values", "outliers", "duplicates"]
  }'
```

**Response:**
```json
{
  "success": true,
  "processed_data": [
    {"id": 1, "name": "John", "age": 30, "score": 85.5},
    {"id": 2, "name": "Unknown", "age": 25, "score": 85.5}
  ],
  "operations_performed": ["missing_values"],
  "issues_found": 2,
  "issues_resolved": 2,
  "processing_time": 0.023
}
```

#### List Available Operations
```
GET /api/v1/pipeline/operations
```

**Response:**
```json
{
  "operations": [
    {
      "name": "missing_values",
      "description": "Handle missing values using various strategies",
      "parameters": ["strategy"]
    },
    {
      "name": "outliers",
      "description": "Detect and handle outliers",
      "parameters": ["method", "threshold"]
    },
    {
      "name": "duplicates",
      "description": "Remove duplicate rows",
      "parameters": ["subset"]
    },
    {
      "name": "data_types",
      "description": "Convert and validate data types",
      "parameters": ["schema"]
    }
  ]
}
```

### Quality Assessment

#### Assess Data Quality
```
POST /api/v1/quality/assess
```

**Request:**
```bash
curl -X POST http://localhost:7777/api/v1/quality/assess \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {"id": 1, "name": "John", "age": 30, "email": "john@example.com"},
      {"id": 2, "name": "Jane", "age": 25, "email": "jane@example.com"}
    ]
  }'
```

**Response:**
```json
{
  "overall_score": 0.932,
  "dimension_scores": {
    "completeness": 0.966,
    "accuracy": 0.774,
    "consistency": 0.928,
    "validity": 1.000,
    "uniqueness": 1.000,
    "timeliness": 1.000
  },
  "issues_found": [
    {
      "dimension": "accuracy",
      "severity": "medium",
      "description": "Some email formats may be invalid"
    }
  ],
  "recommendations": [
    "Validate email addresses against RFC 5322 standard",
    "Consider adding age range validation"
  ]
}
```

#### Get Quality Dimensions
```
GET /api/v1/quality/dimensions
```

**Response:**
```json
{
  "dimensions": [
    {
      "name": "completeness",
      "description": "Measures the presence of required data values",
      "threshold": 0.9
    },
    {
      "name": "accuracy",
      "description": "Measures how closely data represents real-world values",
      "threshold": 0.85
    },
    {
      "name": "consistency",
      "description": "Measures uniformity of data format and structure",
      "threshold": 0.8
    },
    {
      "name": "validity",
      "description": "Measures conformance to defined formats and constraints",
      "threshold": 0.9
    },
    {
      "name": "uniqueness",
      "description": "Measures absence of duplicate records",
      "threshold": 0.95
    },
    {
      "name": "timeliness",
      "description": "Measures currency and availability of data",
      "threshold": 0.8
    }
  ]
}
```

## Request/Response Examples

### Python Examples

Using `requests` library:

```python
import requests
import json

# Base URL
BASE_URL = "http://localhost:7777"

# Health check
response = requests.get(f"{BASE_URL}/api/v1/health")
print(response.json())

# Upload file
with open("data.csv", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{BASE_URL}/api/v1/data/upload", files=files)
    print(response.json())

# Process data
data = {
    "data": [
        {"id": 1, "name": "John", "age": 30},
        {"id": 2, "name": None, "age": 25}
    ],
    "operations": ["missing_values"]
}
response = requests.post(
    f"{BASE_URL}/api/v1/pipeline/process",
    json=data
)
print(response.json())

# Assess quality
quality_data = {
    "data": [
        {"id": 1, "name": "John", "age": 30},
        {"id": 2, "name": "Jane", "age": 25}
    ]
}
response = requests.post(
    f"{BASE_URL}/api/v1/quality/assess",
    json=quality_data
)
print(response.json())
```

### JavaScript Examples

Using `fetch`:

```javascript
const BASE_URL = "http://localhost:7777";

// Health check
fetch(`${BASE_URL}/api/v1/health`)
  .then(response => response.json())
  .then(data => console.log(data));

// Upload file
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch(`${BASE_URL}/api/v1/data/upload`, {
  method: 'POST',
  body: formData
})
  .then(response => response.json())
  .then(data => console.log(data));

// Process data
const processData = {
  data: [
    {id: 1, name: "John", age: 30},
    {id: 2, name: null, age: 25}
  ],
  operations: ["missing_values"]
};

fetch(`${BASE_URL}/api/v1/pipeline/process`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(processData)
})
  .then(response => response.json())
  .then(data => console.log(data));
```

## Error Handling

The API returns standard HTTP status codes and detailed error messages:

### Common Status Codes

- `200 OK` - Request successful
- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Authentication required
- `404 Not Found` - Endpoint not found
- `422 Unprocessable Entity` - Validation error
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

### Error Response Format

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request parameters",
    "details": "Field 'data' is required"
  }
}
```

### Example Error Handling (Python)

```python
import requests

try:
    response = requests.post(
        "http://localhost:7777/api/v1/pipeline/process",
        json={"invalid": "data"}
    )
    response.raise_for_status()
    data = response.json()
except requests.exceptions.HTTPError as e:
    print(f"HTTP Error: {e}")
    print(f"Response: {e.response.json()}")
except requests.exceptions.RequestException as e:
    print(f"Request Error: {e}")
```

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Default Limit**: 1000 requests per hour per IP
- **Rate Limit Headers**: 
  - `X-RateLimit-Limit`: Maximum requests allowed
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Time when limit resets

When rate limit is exceeded, you'll receive a `429 Too Many Requests` response.

## Best Practices

### 1. Use Batch Processing
Process multiple records in a single request rather than individual requests:

```python
# Good - Batch processing
data = {"data": records_list, "operations": ["missing_values"]}
response = requests.post(f"{BASE_URL}/api/v1/pipeline/process", json=data)

# Avoid - Individual requests
for record in records_list:
    data = {"data": [record], "operations": ["missing_values"]}
    response = requests.post(f"{BASE_URL}/api/v1/pipeline/process", json=data)
```

### 2. Handle Errors Gracefully
Always implement proper error handling and retry logic:

```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry = Retry(total=3, backoff_factor=0.3, status_forcelist=[500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retry)
session.mount('http://', adapter)

response = session.get(f"{BASE_URL}/api/v1/health")
```

### 3. Monitor Performance
Check response times and use the `X-Process-Time` header:

```python
response = requests.get(f"{BASE_URL}/api/v1/health")
process_time = response.headers.get('X-Process-Time')
print(f"Request took {process_time} seconds")
```

### 4. Use Appropriate Timeouts
Set reasonable timeouts for your requests:

```python
response = requests.post(
    f"{BASE_URL}/api/v1/pipeline/process",
    json=data,
    timeout=30  # 30 seconds
)
```

### 5. Validate Data Before Sending
Validate your data locally before sending to the API:

```python
def validate_data(data):
    if not isinstance(data, list):
        raise ValueError("Data must be a list")
    if not data:
        raise ValueError("Data cannot be empty")
    return True

if validate_data(my_data):
    response = requests.post(f"{BASE_URL}/api/v1/pipeline/process", json={"data": my_data})
```

## Configuration

### Environment Variables

Configure the API behavior using environment variables:

```bash
# API Settings
API_HOST=0.0.0.0
API_PORT=7777
API_PREFIX=/api/v1
DEBUG=false
LOG_LEVEL=INFO

# CORS
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com

# Security
SECRET_KEY=your-secure-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Processing
MAX_WORKERS=4
CHUNK_SIZE=10000
MAX_FILE_SIZE_MB=100

# Rate Limiting
RATE_LIMIT_REQUESTS=1000
RATE_LIMIT_WINDOW=3600
```

### Using .env File

Create a `.env` file in the project root:

```bash
# .env
API_PORT=7777
DEBUG=true
SECRET_KEY=dev-secret-key
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

The API will automatically load these settings on startup.

## Support

For issues, questions, or contributions:
- **Documentation**: http://localhost:7777/docs
- **GitHub Issues**: [Project Issues](https://github.com/your-org/universal-cleaning-data-pipeline/issues)
- **API Specification**: [API Docs](../docs/api-specification.md)

## Changelog

### Version 0.1.0 (2025-09-30)
- ✅ Initial API implementation
- ✅ Health check endpoints
- ✅ Data upload and sample endpoints
- ✅ Pipeline processing endpoints
- ✅ Quality assessment endpoints
- ✅ Interactive Swagger documentation
- ✅ CORS support
- ✅ Rate limiting middleware
- ✅ Request logging and monitoring

