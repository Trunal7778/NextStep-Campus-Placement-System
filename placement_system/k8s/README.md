# Kubernetes Deployment Configuration

This directory contains Kubernetes manifests for deploying the Placement Management System.

## Prerequisites

- Kubernetes cluster (1.20+)
- kubectl configured
- Helm 3 (optional, for easier deployment)

## Quick Start

1. **Create namespace**
```bash
kubectl create namespace placement-system
```

2. **Create secrets**
```bash
kubectl create secret generic placement-secrets \
  --from-literal=SECRET_KEY='your-secret-key' \
  --from-literal=DB_PASSWORD='your-db-password' \
  --from-literal=ADMIN_PASSWORD='admin-password' \
  -n placement-system
```

3. **Deploy PostgreSQL**
```bash
kubectl apply -f postgres-deployment.yaml
```

4. **Deploy Redis**
```bash
kubectl apply -f redis-deployment.yaml
```

5. **Deploy Application**
```bash
kubectl apply -f app-deployment.yaml
```

6. **Deploy Ingress**
```bash
kubectl apply -f ingress.yaml
```

## Scaling

```bash
# Scale web pods
kubectl scale deployment placement-web --replicas=5 -n placement-system

# Autoscaling
kubectl autoscale deployment placement-web \
  --min=3 --max=10 \
  --cpu-percent=70 \
  -n placement-system
```

## Monitoring

```bash
# Check pod status
kubectl get pods -n placement-system

# View logs
kubectl logs -f deployment/placement-web -n placement-system

# Get service details
kubectl get svc -n placement-system
```
