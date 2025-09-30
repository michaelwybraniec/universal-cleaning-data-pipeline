# API Specification: Universal Data Cleaning Pipeline

## Overview

This document provides the complete API specification for the Universal Data Cleaning Pipeline, including RESTful endpoints, WebSocket connections, request/response schemas, authentication, and error handling.

## Base Information

- **Base URL**: `https://api.datacleaning.com/v1`
- **Protocol**: HTTPS
- **Content Type**: `application/json`
- **API Version**: `v1`

## Authentication

### API Key Authentication
```http
Authorization: Bearer <api_key>
```

### OAuth 2.0 Authentication
```http
Authorization: Bearer <access_token>
```

## Rate Limiting

- **Rate Limit**: 1000 requests per hour per API key
- **Headers**: 
  - `X-RateLimit-Limit`: Maximum requests per hour
  - `X-RateLimit-Remaining`: Remaining requests in current window
  - `X-RateLimit-Reset`: Time when rate limit resets (Unix timestamp)

## Data Management Endpoints

### Upload Data

Upload a data file for processing.

```http
POST /api/v1/data/upload
```

**Request**:
```http
Content-Type: multipart/form-data

file: <binary_data>
metadata: {
  "name": "customer_data.csv",
  "description": "Customer information dataset",
  "tags": ["customer", "sales", "2024"]
}
```

**Response**:
```json
{
  "data_id": "uuid-4-data-id",
  "name": "customer_data.csv",
  "size": 1048576,
  "format": "csv",
  "columns": 15,
  "rows": 10000,
  "upload_time": "2024-01-15T10:30:00Z",
  "status": "uploaded",
  "schema_detection_status": "pending"
}
```

### Get Data Information

Retrieve information about uploaded data.

```http
GET /api/v1/data/{data_id}
```

**Response**:
```json
{
  "data_id": "uuid-4-data-id",
  "name": "customer_data.csv",
  "description": "Customer information dataset",
  "size": 1048576,
  "format": "csv",
  "columns": 15,
  "rows": 10000,
  "upload_time": "2024-01-15T10:30:00Z",
  "last_modified": "2024-01-15T10:35:00Z",
  "status": "processed",
  "tags": ["customer", "sales", "2024"],
  "metadata": {
    "encoding": "utf-8",
    "delimiter": ",",
    "has_header": true
  }
}
```

### Get Data Schema

Retrieve the detected schema for uploaded data.

```http
GET /api/v1/data/{data_id}/schema
```

**Response**:
```json
{
  "data_id": "uuid-4-data-id",
  "schema": {
    "columns": [
      {
        "name": "customer_id",
        "type": "integer",
        "nullable": false,
        "unique": true,
        "constraints": [
          {"type": "not_null"},
          {"type": "unique"},
          {"type": "range", "min": 1, "max": 999999}
        ]
      },
      {
        "name": "email",
        "type": "email",
        "nullable": false,
        "unique": true,
        "constraints": [
          {"type": "not_null"},
          {"type": "unique"},
          {"type": "pattern", "regex": "^[\\w\\.-]+@[\\w\\.-]+\\.[a-zA-Z]{2,}$"}
        ]
      },
      {
        "name": "age",
        "type": "integer",
        "nullable": true,
        "constraints": [
          {"type": "range", "min": 0, "max": 120}
        ]
      }
    ],
    "relationships": [
      {
        "type": "foreign_key",
        "column": "customer_id",
        "references": "orders.customer_id"
      }
    ],
    "detected_at": "2024-01-15T10:32:00Z",
    "confidence": 0.95
  }
}
```

### Get Data Quality Report

Retrieve comprehensive data quality assessment.

```http
GET /api/v1/data/{data_id}/quality
```

**Response**:
```json
{
  "data_id": "uuid-4-data-id",
  "quality_report": {
    "overall_score": 0.85,
    "dimensions": {
      "completeness": {
        "score": 0.92,
        "issues": [
          {
            "column": "phone",
            "missing_count": 150,
            "missing_percentage": 1.5
          }
        ]
      },
      "accuracy": {
        "score": 0.88,
        "issues": [
          {
            "column": "email",
            "invalid_count": 25,
            "invalid_percentage": 0.25,
            "examples": ["invalid@", "not-an-email"]
          }
        ]
      },
      "consistency": {
        "score": 0.90,
        "issues": [
          {
            "column": "country",
            "inconsistent_formats": ["USA", "US", "United States"],
            "count": 45
          }
        ]
      },
      "uniqueness": {
        "score": 0.95,
        "issues": [
          {
            "column": "customer_id",
            "duplicate_count": 5,
            "duplicate_percentage": 0.05
          }
        ]
      }
    },
    "recommendations": [
      {
        "type": "missing_values",
        "column": "phone",
        "strategy": "knn_imputation",
        "confidence": 0.8
      },
      {
        "type": "data_validation",
        "column": "email",
        "strategy": "regex_validation",
        "confidence": 0.95
      }
    ],
    "generated_at": "2024-01-15T10:33:00Z"
  }
}
```

### Download Data

Download processed or original data.

```http
GET /api/v1/data/{data_id}/download?version=cleaned&format=csv
```

**Query Parameters**:
- `version`: `original` | `cleaned` | `validated` (default: `cleaned`)
- `format`: `csv` | `json` | `parquet` | `xlsx` (default: original format)

**Response**:
```http
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="customer_data_cleaned.csv"

<binary_data>
```

## Pipeline Management Endpoints

### Create Pipeline

Create a new data cleaning pipeline.

```http
POST /api/v1/pipeline/create
```

**Request**:
```json
{
  "name": "Customer Data Cleaning Pipeline",
  "description": "Pipeline for cleaning customer information",
  "data_id": "uuid-4-data-id",
  "config": {
    "missing_values": {
      "strategy": "auto",
      "columns": {
        "age": "median",
        "phone": "drop"
      }
    },
    "duplicates": {
      "method": "fuzzy",
      "threshold": 0.85,
      "keep": "first"
    },
    "outliers": {
      "method": "isolation_forest",
      "contamination": 0.1
    },
    "validation": {
      "email": {
        "regex": "^[\\w\\.-]+@[\\w\\.-]+\\.[a-zA-Z]{2,}$"
      },
      "age": {
        "min": 0,
        "max": 120
      }
    }
  },
  "schedule": {
    "type": "manual"
  }
}
```

**Response**:
```json
{
  "pipeline_id": "uuid-4-pipeline-id",
  "name": "Customer Data Cleaning Pipeline",
  "status": "created",
  "created_at": "2024-01-15T10:35:00Z",
  "estimated_duration": "00:05:30",
  "steps": [
    "schema_validation",
    "missing_value_handling",
    "duplicate_detection",
    "outlier_detection",
    "data_validation",
    "quality_assessment"
  ]
}
```

### Execute Pipeline

Execute a cleaning pipeline on data.

```http
POST /api/v1/pipeline/{pipeline_id}/execute
```

**Request**:
```json
{
  "data_id": "uuid-4-data-id",
  "options": {
    "async": true,
    "notify_webhook": "https://your-app.com/webhook/pipeline-complete",
    "save_intermediate": false
  }
}
```

**Response**:
```json
{
  "execution_id": "uuid-4-execution-id",
  "pipeline_id": "uuid-4-pipeline-id",
  "data_id": "uuid-4-data-id",
  "status": "running",
  "started_at": "2024-01-15T10:40:00Z",
  "estimated_completion": "2024-01-15T10:45:30Z",
  "progress": {
    "current_step": "missing_value_handling",
    "completed_steps": 1,
    "total_steps": 6,
    "percentage": 16.67
  }
}
```

### Get Pipeline Status

Get the current status of a pipeline execution.

```http
GET /api/v1/pipeline/{pipeline_id}/status
```

**Response**:
```json
{
  "pipeline_id": "uuid-4-pipeline-id",
  "execution_id": "uuid-4-execution-id",
  "status": "completed",
  "started_at": "2024-01-15T10:40:00Z",
  "completed_at": "2024-01-15T10:44:15Z",
  "duration": "00:04:15",
  "progress": {
    "current_step": "completed",
    "completed_steps": 6,
    "total_steps": 6,
    "percentage": 100
  },
  "results": {
    "records_processed": 10000,
    "records_cleaned": 9875,
    "records_removed": 125,
    "quality_improvement": 0.15,
    "issues_resolved": [
      {
        "type": "missing_values",
        "count": 150,
        "strategy": "knn_imputation"
      },
      {
        "type": "duplicates",
        "count": 5,
        "strategy": "fuzzy_matching"
      }
    ]
  },
  "output_data_id": "uuid-4-cleaned-data-id"
}
```

### List Pipelines

List all pipelines for the authenticated user.

```http
GET /api/v1/pipeline/list?page=1&limit=20&status=active
```

**Query Parameters**:
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)
- `status`: `active` | `inactive` | `all` (default: `all`)
- `sort`: `created_at` | `name` | `last_executed` (default: `created_at`)
- `order`: `asc` | `desc` (default: `desc`)

**Response**:
```json
{
  "pipelines": [
    {
      "pipeline_id": "uuid-4-pipeline-id",
      "name": "Customer Data Cleaning Pipeline",
      "status": "active",
      "created_at": "2024-01-15T10:35:00Z",
      "last_executed": "2024-01-15T10:40:00Z",
      "executions_count": 5,
      "success_rate": 1.0
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 1,
    "pages": 1
  }
}
```

## Configuration Endpoints

### Get Default Configuration

Get default cleaning configuration for a data type.

```http
GET /api/v1/config/default?data_type=tabular&format=csv
```

**Response**:
```json
{
  "config": {
    "missing_values": {
      "strategy": "auto",
      "numeric_strategy": "median",
      "categorical_strategy": "mode",
      "threshold": 0.5
    },
    "duplicates": {
      "method": "exact",
      "threshold": 1.0,
      "keep": "first"
    },
    "outliers": {
      "method": "iqr",
      "threshold": 1.5,
      "action": "flag"
    },
    "validation": {
      "enabled": true,
      "strict_mode": false
    }
  }
}
```

### Validate Configuration

Validate a pipeline configuration.

```http
POST /api/v1/config/validate
```

**Request**:
```json
{
  "config": {
    "missing_values": {
      "strategy": "custom",
      "columns": {
        "age": "median",
        "invalid_column": "mean"
      }
    }
  },
  "data_id": "uuid-4-data-id"
}
```

**Response**:
```json
{
  "valid": false,
  "errors": [
    {
      "field": "config.missing_values.columns.invalid_column",
      "message": "Column 'invalid_column' does not exist in the dataset",
      "code": "INVALID_COLUMN"
    }
  ],
  "warnings": [
    {
      "field": "config.missing_values.strategy",
      "message": "Custom strategy may require additional configuration",
      "code": "CUSTOM_STRATEGY_WARNING"
    }
  ]
}
```

## Monitoring Endpoints

### Get System Health

Check system health and status.

```http
GET /api/v1/health
```

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:45:00Z",
  "version": "1.0.0",
  "services": {
    "api": {
      "status": "healthy",
      "response_time": 15
    },
    "database": {
      "status": "healthy",
      "response_time": 5
    },
    "cache": {
      "status": "healthy",
      "response_time": 2
    },
    "queue": {
      "status": "healthy",
      "pending_jobs": 3
    }
  },
  "metrics": {
    "active_pipelines": 12,
    "processed_datasets": 1543,
    "avg_processing_time": "00:03:45"
  }
}
```

### Get Usage Statistics

Get usage statistics for the authenticated user.

```http
GET /api/v1/stats/usage?period=30d
```

**Query Parameters**:
- `period`: `1d` | `7d` | `30d` | `90d` | `1y` (default: `30d`)

**Response**:
```json
{
  "period": "30d",
  "usage": {
    "datasets_uploaded": 25,
    "pipelines_executed": 45,
    "data_processed_gb": 12.5,
    "api_requests": 1250,
    "processing_time_hours": 2.5
  },
  "limits": {
    "datasets_per_month": 100,
    "data_per_month_gb": 50,
    "api_requests_per_hour": 1000
  },
  "trends": {
    "datasets_uploaded": [1, 2, 3, 2, 4, 3, 2, 1, 2, 3],
    "processing_time": [0.1, 0.2, 0.3, 0.2, 0.4, 0.3, 0.2, 0.1, 0.2, 0.3]
  }
}
```

## WebSocket Endpoints

### Pipeline Execution Updates

Real-time updates for pipeline execution.

```javascript
const ws = new WebSocket('wss://api.datacleaning.com/ws/pipeline/uuid-4-pipeline-id');

ws.onmessage = function(event) {
  const update = JSON.parse(event.data);
  console.log('Pipeline update:', update);
};
```

**Message Format**:
```json
{
  "type": "pipeline_update",
  "pipeline_id": "uuid-4-pipeline-id",
  "execution_id": "uuid-4-execution-id",
  "timestamp": "2024-01-15T10:42:30Z",
  "status": "running",
  "progress": {
    "current_step": "outlier_detection",
    "completed_steps": 3,
    "total_steps": 6,
    "percentage": 50.0
  },
  "message": "Processing outlier detection using Isolation Forest"
}
```

### Quality Monitoring

Real-time data quality monitoring.

```javascript
const ws = new WebSocket('wss://api.datacleaning.com/ws/quality/uuid-4-data-id');
```

**Message Format**:
```json
{
  "type": "quality_alert",
  "data_id": "uuid-4-data-id",
  "timestamp": "2024-01-15T10:43:00Z",
  "alert": {
    "level": "warning",
    "dimension": "completeness",
    "column": "email",
    "current_value": 0.85,
    "threshold": 0.90,
    "message": "Email completeness below threshold"
  }
}
```

## Error Handling

### Error Response Format

All errors follow a consistent format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request contains invalid parameters",
    "details": [
      {
        "field": "data_id",
        "message": "Data ID is required",
        "code": "REQUIRED_FIELD"
      }
    ],
    "request_id": "uuid-4-request-id",
    "timestamp": "2024-01-15T10:45:00Z"
  }
}
```

### HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict
- `422 Unprocessable Entity`: Validation error
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service temporarily unavailable

### Common Error Codes

- `INVALID_API_KEY`: API key is invalid or expired
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `DATA_NOT_FOUND`: Requested data does not exist
- `PIPELINE_NOT_FOUND`: Requested pipeline does not exist
- `VALIDATION_ERROR`: Request validation failed
- `PROCESSING_ERROR`: Error during data processing
- `INSUFFICIENT_PERMISSIONS`: User lacks required permissions
- `SERVICE_UNAVAILABLE`: Service is temporarily unavailable

## SDK Examples

### Python SDK

```python
from universal_cleaning_pipeline import DataCleaningClient

# Initialize client
client = DataCleaningClient(api_key="your-api-key")

# Upload data
data_info = client.upload_data("customer_data.csv")
data_id = data_info["data_id"]

# Get quality report
quality_report = client.get_quality_report(data_id)

# Create and execute pipeline
pipeline = client.create_pipeline(
    name="Customer Cleaning",
    data_id=data_id,
    config={
        "missing_values": {"strategy": "auto"},
        "duplicates": {"method": "fuzzy", "threshold": 0.85}
    }
)

execution = client.execute_pipeline(pipeline["pipeline_id"], data_id)

# Monitor progress
for update in client.monitor_pipeline(execution["execution_id"]):
    print(f"Progress: {update['progress']['percentage']}%")
    if update["status"] == "completed":
        break

# Download cleaned data
cleaned_data = client.download_data(execution["output_data_id"])
```

### JavaScript SDK

```javascript
import { DataCleaningClient } from '@datacleaning/sdk';

// Initialize client
const client = new DataCleaningClient({ apiKey: 'your-api-key' });

// Upload data
const dataInfo = await client.uploadData('customer_data.csv');
const dataId = dataInfo.data_id;

// Get quality report
const qualityReport = await client.getQualityReport(dataId);

// Create and execute pipeline
const pipeline = await client.createPipeline({
  name: 'Customer Cleaning',
  data_id: dataId,
  config: {
    missing_values: { strategy: 'auto' },
    duplicates: { method: 'fuzzy', threshold: 0.85 }
  }
});

const execution = await client.executePipeline(pipeline.pipeline_id, dataId);

// Monitor progress with WebSocket
client.monitorPipeline(execution.execution_id, (update) => {
  console.log(`Progress: ${update.progress.percentage}%`);
  
  if (update.status === 'completed') {
    console.log('Pipeline completed successfully!');
  }
});
```

## Webhooks

### Pipeline Completion Webhook

When a pipeline execution completes, a POST request is sent to the configured webhook URL.

**Request**:
```http
POST https://your-app.com/webhook/pipeline-complete
Content-Type: application/json
X-Webhook-Signature: sha256=<signature>

{
  "event": "pipeline.completed",
  "timestamp": "2024-01-15T10:45:00Z",
  "data": {
    "pipeline_id": "uuid-4-pipeline-id",
    "execution_id": "uuid-4-execution-id",
    "status": "completed",
    "duration": "00:04:15",
    "results": {
      "records_processed": 10000,
      "records_cleaned": 9875,
      "quality_improvement": 0.15
    },
    "output_data_id": "uuid-4-cleaned-data-id"
  }
}
```

### Quality Alert Webhook

When data quality falls below configured thresholds.

**Request**:
```http
POST https://your-app.com/webhook/quality-alert
Content-Type: application/json
X-Webhook-Signature: sha256=<signature>

{
  "event": "quality.alert",
  "timestamp": "2024-01-15T10:43:00Z",
  "data": {
    "data_id": "uuid-4-data-id",
    "alert": {
      "level": "warning",
      "dimension": "completeness",
      "column": "email",
      "current_value": 0.85,
      "threshold": 0.90,
      "message": "Email completeness below threshold"
    }
  }
}
```

## Conclusion

This API specification provides a comprehensive interface for the Universal Data Cleaning Pipeline, supporting both synchronous and asynchronous operations, real-time monitoring, and flexible configuration options. The API is designed to be RESTful, well-documented, and easy to integrate with existing systems.
