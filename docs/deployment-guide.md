# Deployment Guide: Universal Data Cleaning Pipeline

## Overview

This guide provides comprehensive instructions for deploying the Universal Data Cleaning Pipeline in production environments using Docker, Kubernetes, and cloud platforms.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Monitoring and Observability](#monitoring-and-observability)
7. [Security Configuration](#security-configuration)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **CPU**: Minimum 4 cores, Recommended 8+ cores
- **Memory**: Minimum 8GB RAM, Recommended 16GB+ RAM
- **Storage**: Minimum 50GB, Recommended 200GB+ SSD
- **Network**: Stable internet connection with sufficient bandwidth

### Software Requirements

- Docker 20.10+
- Docker Compose 2.0+
- Kubernetes 1.24+ (for K8s deployment)
- kubectl CLI tool
- Helm 3.0+ (optional, for Helm charts)

### Dependencies

- PostgreSQL 15+
- MongoDB 7.0+
- Redis 7.0+
- Apache Kafka 3.0+

## Environment Setup

### 1. Clone Repository

```bash
git clone https://github.com/your-org/universal-cleaning-data-pipeline.git
cd universal-cleaning-data-pipeline
```

### 2. Environment Variables

Create environment files for different environments:

```bash
# Production environment
cp .env.example .env.production

# Staging environment  
cp .env.example .env.staging

# Development environment
cp .env.example .env.development
```

### 3. Configure Environment Variables

Edit the environment files with appropriate values:

```bash
# .env.production
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=your-super-secret-key-change-this
POSTGRES_HOST=postgres-service
POSTGRES_PORT=5432
POSTGRES_USER=ucdp_user
POSTGRES_PASSWORD=secure-password-change-this
POSTGRES_DB=ucdp_db
MONGODB_URL=mongodb://mongo-service:27017
MONGODB_DB=pipeline_db
REDIS_URL=redis://redis-service:6379
KAFKA_BOOTSTRAP_SERVERS=kafka-service:9092
LOG_LEVEL=INFO
MAX_WORKERS=8
CORS_ORIGINS=https://your-domain.com
RATE_LIMIT_REQUESTS=1000
RATE_LIMIT_WINDOW=3600
```

## Docker Deployment

### 1. Build Docker Image

```bash
# Build the application image
docker build -t universal-cleaning-pipeline:latest .

# Or build with specific tag
docker build -t universal-cleaning-pipeline:v1.0.0 .
```

### 2. Deploy with Docker Compose

```bash
# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f api

# Scale API service
docker-compose up -d --scale api=3
```

### 3. Initialize Database

```bash
# Run database migrations
docker-compose exec api python -m alembic upgrade head

# Create initial admin user
docker-compose exec api python scripts/create-admin-user.py
```

### 4. Verify Deployment

```bash
# Health check
curl http://localhost:8000/api/v1/health

# API documentation
open http://localhost:8000/docs
```

## Kubernetes Deployment

### 1. Prepare Kubernetes Cluster

```bash
# Verify cluster access
kubectl cluster-info

# Create namespace
kubectl create namespace ucdp-production
kubectl config set-context --current --namespace=ucdp-production
```

### 2. Create Secrets

```bash
# Create application secrets
kubectl create secret generic ucdp-secrets \
  --from-literal=secret-key="your-super-secret-key" \
  --from-literal=postgres-password="secure-password" \
  --from-literal=redis-password="redis-password"

# Create TLS certificates (if using HTTPS)
kubectl create secret tls ucdp-tls \
  --cert=path/to/tls.crt \
  --key=path/to/tls.key
```

### 3. Deploy Base Resources

```bash
# Apply base Kubernetes manifests
kubectl apply -k k8s/base/

# Wait for deployments to be ready
kubectl wait --for=condition=available --timeout=300s deployment --all
```

### 4. Deploy Environment-Specific Overlays

```bash
# Production deployment
kubectl apply -k k8s/overlays/production/

# Staging deployment
kubectl apply -k k8s/overlays/staging/

# Development deployment
kubectl apply -k k8s/overlays/development/
```

### 5. Configure Ingress

```bash
# Apply ingress configuration
kubectl apply -f k8s/base/ingress.yaml

# Get ingress IP
kubectl get ingress ucdp-ingress
```

### 6. Verify Deployment

```bash
# Check pod status
kubectl get pods

# Check services
kubectl get services

# Check ingress
kubectl get ingress

# View logs
kubectl logs -f deployment/ucdp-api

# Port forward for testing
kubectl port-forward service/ucdp-api-service 8000:80
```

## Cloud Deployment

### AWS Deployment

#### 1. EKS Cluster Setup

```bash
# Create EKS cluster
eksctl create cluster --name ucdp-cluster --region us-west-2 --nodes 3

# Configure kubectl
aws eks update-kubeconfig --region us-west-2 --name ucdp-cluster
```

#### 2. RDS Database Setup

```bash
# Create RDS PostgreSQL instance
aws rds create-db-instance \
  --db-instance-identifier ucdp-postgres \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --master-username ucdp_user \
  --master-user-password secure-password \
  --allocated-storage 100 \
  --vpc-security-group-ids sg-xxxxxxxxx
```

#### 3. ElastiCache Redis Setup

```bash
# Create ElastiCache Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id ucdp-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1
```

### Google Cloud Platform (GCP)

#### 1. GKE Cluster Setup

```bash
# Create GKE cluster
gcloud container clusters create ucdp-cluster \
  --zone us-central1-a \
  --num-nodes 3 \
  --machine-type n1-standard-2

# Get credentials
gcloud container clusters get-credentials ucdp-cluster --zone us-central1-a
```

#### 2. Cloud SQL Setup

```bash
# Create Cloud SQL PostgreSQL instance
gcloud sql instances create ucdp-postgres \
  --database-version POSTGRES_15 \
  --tier db-n1-standard-1 \
  --region us-central1
```

### Azure Deployment

#### 1. AKS Cluster Setup

```bash
# Create resource group
az group create --name ucdp-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group ucdp-rg \
  --name ucdp-cluster \
  --node-count 3 \
  --node-vm-size Standard_D2s_v3

# Get credentials
az aks get-credentials --resource-group ucdp-rg --name ucdp-cluster
```

## Monitoring and Observability

### 1. Prometheus Setup

```bash
# Deploy Prometheus
kubectl apply -f monitoring/prometheus/

# Access Prometheus UI
kubectl port-forward service/prometheus 9090:9090
```

### 2. Grafana Setup

```bash
# Deploy Grafana
kubectl apply -f monitoring/grafana/

# Get Grafana admin password
kubectl get secret grafana-admin-secret -o jsonpath="{.data.password}" | base64 -d

# Access Grafana UI
kubectl port-forward service/grafana 3000:3000
```

### 3. Logging with ELK Stack

```bash
# Deploy Elasticsearch
kubectl apply -f monitoring/elasticsearch/

# Deploy Logstash
kubectl apply -f monitoring/logstash/

# Deploy Kibana
kubectl apply -f monitoring/kibana/
```

### 4. Application Metrics

The application exposes metrics at `/metrics` endpoint:

- **Request metrics**: HTTP request count, duration, status codes
- **Pipeline metrics**: Processing time, success rate, data volume
- **System metrics**: CPU, memory, disk usage
- **Database metrics**: Connection pool, query performance

### 5. Alerting Rules

Configure alerting rules in Prometheus:

```yaml
# alerts.yml
groups:
- name: ucdp-alerts
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
    for: 5m
    labels:
      severity: critical
    annotations:
      summary: High error rate detected
      
  - alert: HighMemoryUsage
    expr: container_memory_usage_bytes / container_spec_memory_limit_bytes > 0.9
    for: 5m
    labels:
      severity: warning
    annotations:
      summary: High memory usage detected
```

## Security Configuration

### 1. Network Security

```bash
# Create network policies
kubectl apply -f security/network-policies.yaml

# Configure firewall rules (cloud-specific)
# AWS: Security Groups
# GCP: Firewall Rules  
# Azure: Network Security Groups
```

### 2. RBAC Configuration

```bash
# Create service accounts
kubectl apply -f security/service-accounts.yaml

# Create roles and role bindings
kubectl apply -f security/rbac.yaml
```

### 3. Pod Security Standards

```bash
# Apply pod security policies
kubectl apply -f security/pod-security-policies.yaml

# Configure admission controllers
kubectl apply -f security/admission-controllers.yaml
```

### 4. Secrets Management

```bash
# Use external secrets operator
kubectl apply -f security/external-secrets.yaml

# Configure secret rotation
kubectl apply -f security/secret-rotation.yaml
```

### 5. TLS/SSL Configuration

```bash
# Generate certificates
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout tls.key -out tls.crt -subj "/CN=api.yourdomain.com"

# Create TLS secret
kubectl create secret tls ucdp-tls --key tls.key --cert tls.crt
```

## Performance Tuning

### 1. Resource Optimization

```yaml
# Deployment resource configuration
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "4Gi"
    cpu: "2000m"
```

### 2. Horizontal Pod Autoscaling

```bash
# Create HPA
kubectl autoscale deployment ucdp-api --cpu-percent=70 --min=3 --max=10

# Check HPA status
kubectl get hpa
```

### 3. Database Optimization

```sql
-- PostgreSQL optimization
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
```

### 4. Caching Strategy

```yaml
# Redis configuration
redis:
  maxmemory: 1gb
  maxmemory-policy: allkeys-lru
  save: "900 1 300 10 60 10000"
```

## Backup and Disaster Recovery

### 1. Database Backup

```bash
# PostgreSQL backup
kubectl exec -it postgres-pod -- pg_dump -U ucdp_user ucdp_db > backup.sql

# MongoDB backup
kubectl exec -it mongo-pod -- mongodump --out /backup/

# Automated backup with CronJob
kubectl apply -f backup/cronjob-backup.yaml
```

### 2. Persistent Volume Backup

```bash
# Create volume snapshots
kubectl apply -f backup/volume-snapshots.yaml

# Schedule regular snapshots
kubectl apply -f backup/snapshot-schedule.yaml
```

### 3. Disaster Recovery Plan

1. **RTO (Recovery Time Objective)**: 4 hours
2. **RPO (Recovery Point Objective)**: 1 hour
3. **Backup frequency**: Every 6 hours
4. **Cross-region replication**: Enabled
5. **Automated failover**: Configured

## Troubleshooting

### Common Issues

#### 1. Pod Startup Issues

```bash
# Check pod status
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name> --previous

# Check events
kubectl get events --sort-by=.metadata.creationTimestamp
```

#### 2. Database Connection Issues

```bash
# Test database connectivity
kubectl exec -it <api-pod> -- python -c "
import psycopg2
conn = psycopg2.connect(host='postgres-service', port=5432, user='ucdp_user', password='password', database='ucdp_db')
print('Database connection successful')
"
```

#### 3. Performance Issues

```bash
# Check resource usage
kubectl top pods
kubectl top nodes

# Check HPA status
kubectl get hpa

# Check metrics
kubectl port-forward service/prometheus 9090:9090
```

#### 4. Network Issues

```bash
# Test service connectivity
kubectl exec -it <pod-name> -- nslookup <service-name>

# Check network policies
kubectl get networkpolicies

# Test external connectivity
kubectl exec -it <pod-name> -- curl -I https://google.com
```

### Debugging Commands

```bash
# Get cluster information
kubectl cluster-info dump

# Check resource quotas
kubectl describe resourcequota

# Check persistent volumes
kubectl get pv,pvc

# Check ingress
kubectl describe ingress

# Check secrets
kubectl get secrets

# Check configmaps
kubectl get configmaps
```

### Log Analysis

```bash
# Application logs
kubectl logs -f deployment/ucdp-api --tail=100

# Database logs
kubectl logs -f deployment/postgres --tail=100

# System logs
journalctl -u kubelet -f

# Container logs
docker logs <container-id> --tail=100 -f
```

## Maintenance

### 1. Regular Updates

```bash
# Update application
kubectl set image deployment/ucdp-api api=universal-cleaning-pipeline:v1.1.0

# Rolling update
kubectl rollout status deployment/ucdp-api

# Rollback if needed
kubectl rollout undo deployment/ucdp-api
```

### 2. Certificate Renewal

```bash
# Renew TLS certificates
kubectl delete secret ucdp-tls
kubectl create secret tls ucdp-tls --key new-tls.key --cert new-tls.crt

# Restart pods to pick up new certificates
kubectl rollout restart deployment/ucdp-api
```

### 3. Database Maintenance

```bash
# PostgreSQL maintenance
kubectl exec -it postgres-pod -- psql -U ucdp_user -d ucdp_db -c "VACUUM ANALYZE;"

# MongoDB maintenance
kubectl exec -it mongo-pod -- mongo --eval "db.runCommand({compact: 'collection_name'})"
```

## Support and Documentation

- **API Documentation**: `https://your-domain.com/docs`
- **Monitoring Dashboard**: `https://your-domain.com/grafana`
- **Issue Tracking**: GitHub Issues
- **Support Email**: support@your-domain.com
- **Documentation**: `https://docs.your-domain.com`

## Conclusion

This deployment guide provides comprehensive instructions for deploying the Universal Data Cleaning Pipeline in production environments. Follow the security best practices, monitor system performance, and maintain regular backups to ensure reliable operation.

For additional support or questions, please refer to the documentation or contact the support team.
