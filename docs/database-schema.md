# Database Schema Design: Universal Data Cleaning Pipeline

## Overview

This document defines the database schema for the Universal Data Cleaning Pipeline, including relational database tables for metadata management and NoSQL collections for flexible data storage.

## Database Architecture

### Primary Database (PostgreSQL)
- **Purpose**: Metadata, configuration, user management, audit logs
- **Features**: ACID compliance, complex queries, referential integrity

### Document Database (MongoDB)
- **Purpose**: Schema metadata, quality reports, flexible data structures
- **Features**: Schema flexibility, horizontal scaling, JSON document storage

### Cache Layer (Redis)
- **Purpose**: Session management, caching, real-time data
- **Features**: In-memory storage, pub/sub, high performance

## PostgreSQL Schema

### Users and Authentication

#### users
```sql
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    organization VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user',
    is_active BOOLEAN DEFAULT true,
    email_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT valid_role CHECK (role IN ('admin', 'user', 'viewer'))
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_organization ON users(organization);
CREATE INDEX idx_users_created_at ON users(created_at);
```

#### api_keys
```sql
CREATE TABLE api_keys (
    key_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    key_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    permissions JSONB DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    expires_at TIMESTAMP WITH TIME ZONE,
    last_used TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, name)
);

CREATE INDEX idx_api_keys_user_id ON api_keys(user_id);
CREATE INDEX idx_api_keys_key_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_is_active ON api_keys(is_active);
```

### Data Management

#### datasets
```sql
CREATE TABLE datasets (
    data_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    original_filename VARCHAR(255),
    file_format VARCHAR(50),
    file_size BIGINT,
    encoding VARCHAR(50),
    delimiter VARCHAR(10),
    has_header BOOLEAN,
    row_count BIGINT,
    column_count INTEGER,
    storage_path VARCHAR(500),
    checksum VARCHAR(64),
    status VARCHAR(50) DEFAULT 'uploaded',
    tags JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_status CHECK (status IN ('uploaded', 'processing', 'processed', 'error', 'deleted')),
    CONSTRAINT valid_format CHECK (file_format IN ('csv', 'json', 'parquet', 'xlsx', 'xml', 'avro'))
);

CREATE INDEX idx_datasets_user_id ON datasets(user_id);
CREATE INDEX idx_datasets_status ON datasets(status);
CREATE INDEX idx_datasets_created_at ON datasets(created_at);
CREATE INDEX idx_datasets_tags ON datasets USING GIN(tags);
CREATE INDEX idx_datasets_name ON datasets(name);
```

#### dataset_versions
```sql
CREATE TABLE dataset_versions (
    version_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_id UUID NOT NULL REFERENCES datasets(data_id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    version_type VARCHAR(50) NOT NULL,
    storage_path VARCHAR(500),
    file_size BIGINT,
    row_count BIGINT,
    checksum VARCHAR(64),
    changes_summary JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(data_id, version_number),
    CONSTRAINT valid_version_type CHECK (version_type IN ('original', 'cleaned', 'validated', 'transformed'))
);

CREATE INDEX idx_dataset_versions_data_id ON dataset_versions(data_id);
CREATE INDEX idx_dataset_versions_type ON dataset_versions(version_type);
```

### Pipeline Management

#### pipelines
```sql
CREATE TABLE pipelines (
    pipeline_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    config JSONB NOT NULL,
    is_active BOOLEAN DEFAULT true,
    is_template BOOLEAN DEFAULT false,
    template_category VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(user_id, name)
);

CREATE INDEX idx_pipelines_user_id ON pipelines(user_id);
CREATE INDEX idx_pipelines_is_active ON pipelines(is_active);
CREATE INDEX idx_pipelines_is_template ON pipelines(is_template);
CREATE INDEX idx_pipelines_category ON pipelines(template_category);
```

#### pipeline_executions
```sql
CREATE TABLE pipeline_executions (
    execution_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pipeline_id UUID NOT NULL REFERENCES pipelines(pipeline_id) ON DELETE CASCADE,
    data_id UUID NOT NULL REFERENCES datasets(data_id) ON DELETE CASCADE,
    status VARCHAR(50) DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration INTERVAL,
    progress JSONB DEFAULT '{}',
    results JSONB DEFAULT '{}',
    error_message TEXT,
    output_data_id UUID REFERENCES datasets(data_id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_execution_status CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled'))
);

CREATE INDEX idx_pipeline_executions_pipeline_id ON pipeline_executions(pipeline_id);
CREATE INDEX idx_pipeline_executions_data_id ON pipeline_executions(data_id);
CREATE INDEX idx_pipeline_executions_status ON pipeline_executions(status);
CREATE INDEX idx_pipeline_executions_started_at ON pipeline_executions(started_at);
```

#### execution_steps
```sql
CREATE TABLE execution_steps (
    step_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    execution_id UUID NOT NULL REFERENCES pipeline_executions(execution_id) ON DELETE CASCADE,
    step_name VARCHAR(100) NOT NULL,
    step_order INTEGER NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    duration INTERVAL,
    input_data JSONB,
    output_data JSONB,
    metrics JSONB DEFAULT '{}',
    error_message TEXT,
    
    UNIQUE(execution_id, step_order),
    CONSTRAINT valid_step_status CHECK (status IN ('pending', 'running', 'completed', 'failed', 'skipped'))
);

CREATE INDEX idx_execution_steps_execution_id ON execution_steps(execution_id);
CREATE INDEX idx_execution_steps_status ON execution_steps(status);
CREATE INDEX idx_execution_steps_step_name ON execution_steps(step_name);
```

### Quality Management

#### quality_reports
```sql
CREATE TABLE quality_reports (
    report_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_id UUID NOT NULL REFERENCES datasets(data_id) ON DELETE CASCADE,
    execution_id UUID REFERENCES pipeline_executions(execution_id) ON DELETE SET NULL,
    overall_score DECIMAL(5,4),
    dimensions JSONB NOT NULL,
    issues JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_overall_score CHECK (overall_score >= 0 AND overall_score <= 1)
);

CREATE INDEX idx_quality_reports_data_id ON quality_reports(data_id);
CREATE INDEX idx_quality_reports_execution_id ON quality_reports(execution_id);
CREATE INDEX idx_quality_reports_overall_score ON quality_reports(overall_score);
CREATE INDEX idx_quality_reports_generated_at ON quality_reports(generated_at);
```

#### quality_alerts
```sql
CREATE TABLE quality_alerts (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    data_id UUID NOT NULL REFERENCES datasets(data_id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    dimension VARCHAR(50),
    column_name VARCHAR(255),
    current_value DECIMAL(10,6),
    threshold_value DECIMAL(10,6),
    message TEXT NOT NULL,
    is_acknowledged BOOLEAN DEFAULT false,
    acknowledged_at TIMESTAMP WITH TIME ZONE,
    acknowledged_by UUID REFERENCES users(user_id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_severity CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    CONSTRAINT valid_alert_type CHECK (alert_type IN ('completeness', 'accuracy', 'consistency', 'validity', 'uniqueness', 'timeliness'))
);

CREATE INDEX idx_quality_alerts_data_id ON quality_alerts(data_id);
CREATE INDEX idx_quality_alerts_user_id ON quality_alerts(user_id);
CREATE INDEX idx_quality_alerts_severity ON quality_alerts(severity);
CREATE INDEX idx_quality_alerts_is_acknowledged ON quality_alerts(is_acknowledged);
CREATE INDEX idx_quality_alerts_created_at ON quality_alerts(created_at);
```

### System Management

#### audit_logs
```sql
CREATE TABLE audit_logs (
    log_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(user_id) ON DELETE SET NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id UUID,
    details JSONB DEFAULT '{}',
    ip_address INET,
    user_agent TEXT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_resource_type CHECK (resource_type IN ('dataset', 'pipeline', 'execution', 'user', 'api_key', 'system'))
);

CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_resource_type ON audit_logs(resource_type);
CREATE INDEX idx_audit_logs_resource_id ON audit_logs(resource_id);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
```

#### system_metrics
```sql
CREATE TABLE system_metrics (
    metric_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,6) NOT NULL,
    metric_unit VARCHAR(20),
    dimensions JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(metric_name, timestamp, dimensions)
);

CREATE INDEX idx_system_metrics_name ON system_metrics(metric_name);
CREATE INDEX idx_system_metrics_timestamp ON system_metrics(timestamp);
CREATE INDEX idx_system_metrics_dimensions ON system_metrics USING GIN(dimensions);
```

## MongoDB Collections

### Schema Metadata

#### schemas
```javascript
{
  _id: ObjectId,
  data_id: "uuid-4-data-id",
  schema_version: 1,
  detected_at: ISODate,
  confidence: 0.95,
  columns: [
    {
      name: "customer_id",
      type: "integer",
      nullable: false,
      unique: true,
      constraints: [
        { type: "not_null" },
        { type: "unique" },
        { type: "range", min: 1, max: 999999 }
      ],
      statistics: {
        min: 1,
        max: 10000,
        mean: 5000.5,
        std: 2886.9,
        null_count: 0,
        unique_count: 10000
      },
      patterns: [
        { pattern: "^\\d{1,6}$", frequency: 1.0 }
      ]
    }
  ],
  relationships: [
    {
      type: "foreign_key",
      column: "customer_id",
      references: {
        table: "orders",
        column: "customer_id"
      },
      confidence: 0.9
    }
  ],
  data_profile: {
    row_count: 10000,
    column_count: 15,
    memory_usage: "2.1 MB",
    data_types: {
      integer: 5,
      string: 7,
      datetime: 2,
      boolean: 1
    }
  }
}
```

### Quality Assessment

#### quality_assessments
```javascript
{
  _id: ObjectId,
  data_id: "uuid-4-data-id",
  execution_id: "uuid-4-execution-id",
  assessment_type: "comprehensive",
  generated_at: ISODate,
  overall_score: 0.85,
  dimensions: {
    completeness: {
      score: 0.92,
      weight: 0.2,
      column_scores: {
        "customer_id": 1.0,
        "email": 0.95,
        "phone": 0.85
      },
      issues: [
        {
          column: "phone",
          issue_type: "missing_values",
          count: 150,
          percentage: 1.5,
          severity: "medium"
        }
      ]
    },
    accuracy: {
      score: 0.88,
      weight: 0.25,
      column_scores: {
        "email": 0.75,
        "age": 0.95
      },
      issues: [
        {
          column: "email",
          issue_type: "invalid_format",
          count: 25,
          percentage: 0.25,
          examples: ["invalid@", "not-an-email"],
          severity: "high"
        }
      ]
    },
    consistency: {
      score: 0.90,
      weight: 0.2,
      issues: [
        {
          columns: ["country"],
          issue_type: "inconsistent_format",
          variations: ["USA", "US", "United States"],
          count: 45,
          severity: "medium"
        }
      ]
    },
    validity: {
      score: 0.85,
      weight: 0.15,
      validation_rules: [
        {
          column: "age",
          rule: "range",
          min: 0,
          max: 120,
          violations: 5
        }
      ]
    },
    uniqueness: {
      score: 0.95,
      weight: 0.1,
      duplicate_analysis: {
        exact_duplicates: 2,
        fuzzy_duplicates: 3,
        total_duplicates: 5
      }
    },
    timeliness: {
      score: 0.80,
      weight: 0.1,
      freshness_analysis: {
        last_updated: ISODate,
        staleness_days: 5,
        expected_frequency: "daily"
      }
    }
  },
  recommendations: [
    {
      type: "missing_values",
      column: "phone",
      strategy: "knn_imputation",
      confidence: 0.8,
      expected_improvement: 0.05
    },
    {
      type: "data_validation",
      column: "email",
      strategy: "regex_validation",
      confidence: 0.95,
      expected_improvement: 0.10
    }
  ],
  trends: {
    score_history: [
      { date: ISODate, score: 0.82 },
      { date: ISODate, score: 0.85 }
    ],
    issue_trends: {
      "missing_values": { trend: "decreasing", change: -0.02 },
      "invalid_format": { trend: "stable", change: 0.00 }
    }
  }
}
```

### Processing Logs

#### processing_logs
```javascript
{
  _id: ObjectId,
  execution_id: "uuid-4-execution-id",
  pipeline_id: "uuid-4-pipeline-id",
  data_id: "uuid-4-data-id",
  step_logs: [
    {
      step_name: "schema_detection",
      step_order: 1,
      started_at: ISODate,
      completed_at: ISODate,
      duration_ms: 1500,
      status: "completed",
      input_stats: {
        rows: 10000,
        columns: 15,
        size_mb: 2.1
      },
      output_stats: {
        schema_confidence: 0.95,
        columns_detected: 15,
        constraints_found: 25
      },
      performance_metrics: {
        memory_usage_mb: 45,
        cpu_usage_percent: 15,
        io_operations: 150
      },
      logs: [
        {
          timestamp: ISODate,
          level: "INFO",
          message: "Starting schema detection for dataset uuid-4-data-id"
        },
        {
          timestamp: ISODate,
          level: "INFO",
          message: "Detected 15 columns with 95% confidence"
        }
      ]
    }
  ],
  summary: {
    total_duration_ms: 245000,
    total_steps: 6,
    successful_steps: 6,
    failed_steps: 0,
    data_quality_improvement: 0.15,
    records_processed: 10000,
    records_cleaned: 9875,
    records_removed: 125
  }
}
```

## Redis Schema

### Session Management
```
Key: session:{session_id}
Value: {
  user_id: "uuid-4-user-id",
  created_at: "2024-01-15T10:00:00Z",
  last_accessed: "2024-01-15T10:30:00Z",
  permissions: ["read", "write"],
  metadata: {}
}
TTL: 3600 seconds
```

### Cache Keys
```
# Schema cache
Key: schema:{data_id}
Value: {compressed_schema_json}
TTL: 1800 seconds

# Quality report cache
Key: quality:{data_id}
Value: {compressed_quality_report_json}
TTL: 900 seconds

# Pipeline configuration cache
Key: pipeline_config:{pipeline_id}
Value: {compressed_config_json}
TTL: 3600 seconds

# User permissions cache
Key: permissions:{user_id}
Value: {compressed_permissions_json}
TTL: 1800 seconds
```

### Real-time Data
```
# Pipeline execution status
Key: execution_status:{execution_id}
Value: {
  status: "running",
  progress: 45.5,
  current_step: "outlier_detection",
  updated_at: "2024-01-15T10:30:00Z"
}
TTL: 7200 seconds

# Quality alerts
Key: quality_alerts:{data_id}
Value: [
  {
    alert_id: "uuid-4-alert-id",
    severity: "high",
    message: "Data quality below threshold",
    created_at: "2024-01-15T10:25:00Z"
  }
]
TTL: 3600 seconds
```

### Pub/Sub Channels
```
# Pipeline updates
Channel: pipeline_updates:{pipeline_id}
Message: {
  type: "progress_update",
  execution_id: "uuid-4-execution-id",
  progress: 45.5,
  message: "Processing outlier detection"
}

# Quality alerts
Channel: quality_alerts:{user_id}
Message: {
  type: "quality_alert",
  data_id: "uuid-4-data-id",
  severity: "high",
  message: "Data quality below threshold"
}

# System notifications
Channel: system_notifications
Message: {
  type: "maintenance",
  message: "System maintenance scheduled",
  scheduled_at: "2024-01-15T12:00:00Z"
}
```

## Database Optimization

### Indexing Strategy

#### PostgreSQL Indexes
```sql
-- Composite indexes for common queries
CREATE INDEX idx_datasets_user_status ON datasets(user_id, status);
CREATE INDEX idx_executions_pipeline_status ON pipeline_executions(pipeline_id, status);
CREATE INDEX idx_quality_reports_data_generated ON quality_reports(data_id, generated_at DESC);

-- Partial indexes for active records
CREATE INDEX idx_active_pipelines ON pipelines(user_id) WHERE is_active = true;
CREATE INDEX idx_unacknowledged_alerts ON quality_alerts(user_id, created_at) WHERE is_acknowledged = false;

-- Expression indexes
CREATE INDEX idx_datasets_name_lower ON datasets(LOWER(name));
CREATE INDEX idx_audit_logs_date ON audit_logs(DATE(timestamp));
```

#### MongoDB Indexes
```javascript
// Compound indexes
db.schemas.createIndex({ "data_id": 1, "schema_version": -1 });
db.quality_assessments.createIndex({ "data_id": 1, "generated_at": -1 });
db.processing_logs.createIndex({ "execution_id": 1, "step_logs.step_order": 1 });

// Text indexes for search
db.schemas.createIndex({ 
  "columns.name": "text", 
  "columns.type": "text" 
});

// Sparse indexes for optional fields
db.quality_assessments.createIndex({ "execution_id": 1 }, { sparse: true });

// TTL indexes for automatic cleanup
db.processing_logs.createIndex({ "created_at": 1 }, { expireAfterSeconds: 2592000 }); // 30 days
```

### Partitioning Strategy

#### PostgreSQL Partitioning
```sql
-- Partition audit_logs by month
CREATE TABLE audit_logs_2024_01 PARTITION OF audit_logs
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

-- Partition system_metrics by day
CREATE TABLE system_metrics_2024_01_15 PARTITION OF system_metrics
FOR VALUES FROM ('2024-01-15') TO ('2024-01-16');
```

#### MongoDB Sharding
```javascript
// Shard quality_assessments by data_id
sh.shardCollection("pipeline_db.quality_assessments", { "data_id": "hashed" });

// Shard processing_logs by execution_id
sh.shardCollection("pipeline_db.processing_logs", { "execution_id": "hashed" });
```

## Data Retention Policies

### PostgreSQL Retention
```sql
-- Delete old audit logs (older than 1 year)
DELETE FROM audit_logs WHERE timestamp < NOW() - INTERVAL '1 year';

-- Archive old system metrics (older than 90 days)
INSERT INTO system_metrics_archive 
SELECT * FROM system_metrics WHERE timestamp < NOW() - INTERVAL '90 days';
DELETE FROM system_metrics WHERE timestamp < NOW() - INTERVAL '90 days';
```

### MongoDB Retention
```javascript
// TTL for processing logs (30 days)
db.processing_logs.createIndex({ "created_at": 1 }, { expireAfterSeconds: 2592000 });

// Manual cleanup for old quality assessments
db.quality_assessments.deleteMany({
  "generated_at": { $lt: new Date(Date.now() - 90 * 24 * 60 * 60 * 1000) }
});
```

## Backup and Recovery

### PostgreSQL Backup
```bash
# Full database backup
pg_dump -h localhost -U postgres -d pipeline_db > backup_$(date +%Y%m%d).sql

# Incremental backup using WAL-E
wal-e backup-push /var/lib/postgresql/data
```

### MongoDB Backup
```bash
# Full database backup
mongodump --host localhost:27017 --db pipeline_db --out /backup/$(date +%Y%m%d)

# Incremental backup using oplog
mongodump --host localhost:27017 --oplog --out /backup/oplog_$(date +%Y%m%d)
```

### Redis Backup
```bash
# RDB snapshot
redis-cli BGSAVE

# AOF backup
cp /var/lib/redis/appendonly.aof /backup/redis_$(date +%Y%m%d).aof
```

## Conclusion

This database schema design provides a comprehensive foundation for the Universal Data Cleaning Pipeline, supporting:

1. **Scalability**: Partitioning and sharding strategies for handling large datasets
2. **Performance**: Optimized indexing and caching strategies
3. **Flexibility**: MongoDB for schema-less data and PostgreSQL for structured data
4. **Reliability**: Backup and recovery procedures
5. **Monitoring**: Comprehensive audit logging and metrics collection
6. **Security**: User management and access control

The schema supports all functional requirements while maintaining data integrity and providing excellent query performance.
