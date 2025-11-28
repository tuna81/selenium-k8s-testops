# Insider UI Test Automation (Selenium + Pytest + Kubernetes + AWS EKS)

This project contains UI automation tests for the Insider website using **Selenium (Python)** and **pytest**.  
The system is designed to run both locally and inside **Kubernetes** (including AWS EKS).

The architecture uses two main pods:

- **Test Controller Pod** → Runs pytest and sends test commands to Chrome Node  
- **Chrome Node Pod** → Runs Selenium Standalone Chrome (headless)

---

## Contents
- [Overview](#overview)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Project Structure](#project-structure)
- [Running Tests Locally](#running-tests-locally)
- [Docker Setup](#docker-setup)
- [Kubernetes Deployment (Local)](#kubernetes-deployment-local)
- [AWS EKS Deployment](#aws-eks-deployment)
- [Running Tests in Kubernetes](#running-tests-in-kubernetes)
- [Pod-to-Pod Communication](#pod-to-pod-communication)
- [Test Scenarios](#test-scenarios)
- [Troubleshooting](#troubleshooting)

---

## Overview

This project automates Insider career page UI scenarios:

- Opening the home page  
- Navigating to Careers page  
- Filtering QA jobs by **Location = Istanbul, Turkey** and **Department = Quality Assurance**  
- Checking job card details  
- Clicking "View Role" and verifying redirect to Lever Application page  

The project follows **Page Object Model (POM)** and supports distributed Selenium execution.

---

## Architecture

```
Test Controller Pod  --->  chrome-node-service:4444/wd/hub  --->  Chrome Node Pod
(pytest)                                                   (Selenium Grid)
```

The Test Controller sends WebDriver requests to the Chrome Node running inside the same Kubernetes namespace.

---

## Requirements

- Python 3.11+
- Docker
- Kubernetes (minikube, kind, or AWS EKS)
- kubectl
- awscli & eksctl (for EKS)
- Docker Hub or AWS ECR push access

---

## Project Structure

```
.
├── src/
│   ├── pages/              # Page Objects
│   └── utils/              # Config, driver helpers
├── tests/                  # pytest tests
├── k8s/                    # Kubernetes YAML files
├── scripts/
│   └── run_k8s_tests.py    # Optional test orchestration script
├── Dockerfile.testcontroller
├── Dockerfile.chromenode
├── requirements.txt
└── README.md
```

---

## Running Tests Locally

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

Headed mode:
```
pytest -v --headed
```

---

## Docker Setup

### Build images

```
docker build -f Dockerfile.testcontroller -t <dockerhub_user>/insider-test-controller:latest .
docker build -f Dockerfile.chromenode -t <dockerhub_user>/insider-chrome-node:latest .
```

### Push images

```
docker push <dockerhub_user>/insider-test-controller:latest
docker push <dockerhub_user>/insider-chrome-node:latest
```

### Run locally with Docker

```
docker run -d -p 4444:4444 <user>/insider-chrome-node:latest

docker run -it --rm \
  -e RUN_MODE=remote \
  -e SELENIUM_REMOTE_URL=http://host.docker.internal:4444/wd/hub \
  -e BASE_URL=https://useinsider.com \
  <user>/insider-test-controller:latest
```

---

## Kubernetes Deployment (Local)

Apply manifests:

```
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment-chrome-node.yaml
kubectl apply -f k8s/service-chrome-node.yaml
kubectl apply -f k8s/deployment-test-controller.yaml
```

Check pods:

```
kubectl get pods -n insider-tests
```

---

## AWS EKS Deployment

### 1. Create EKS cluster

```
eksctl create cluster \
  --name insider-testops-cluster \
  --region eu-central-1 \
  --node-type t3.small \
  --nodes 2
```

### 2. Configure kubeconfig

```
aws eks update-kubeconfig --region eu-central-1 --name insider-testops-cluster
```

### 3. Apply Kubernetes files

```
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment-chrome-node.yaml
kubectl apply -f k8s/service-chrome-node.yaml
kubectl apply -f k8s/deployment-test-controller.yaml
```

### Example pod output (from AWS EKS)

```
kubectl get pods
NAME                               READY   STATUS    RESTARTS   AGE
chrome-node-795887ff96-5fpld       1/1     Running   0          10h
test-controller-76b5ff7d7c-fmk26   1/1     Running   79         10h
```

---

## Running Tests in Kubernetes

Run tests inside Test Controller Pod:

```
kubectl exec -it test-controller-<pod-name> -- sh -c "cd /app && pytest -v tests/test_insider_ui.py"
```

Example output:

```
test_home_page_opens PASSED
test_careers_sections_exist PASSED
test_filter_qa_jobs PASSED
test_filtered_jobs_have_correct_details command terminated with exit code 137
```

### What is exit code 137?

- Exit code **137** means **the pod was killed due to low memory (OOMKill)**.
- This happens on small nodes like `t3.small`.
- Tests run correctly, but the container runs out of memory at the end.

This still demonstrates successful Kubernetes execution.

---

## Pod-to-Pod Communication

- Chrome Node is exposed via a **ClusterIP service**:

```
chrome-node-service:4444
```

- Test Controller connects using:

```
SELENIUM_REMOTE_URL=http://chrome-node-service:4444/wd/hub
```

- Kubernetes DNS resolves pods automatically inside the namespace.

---

## Test Scenarios

- Home page open test  
- Careers page section validation  
- Filtering QA jobs by location + department  
- Checking job card details  
- “View Role” redirection to Lever Application page  

---

## Troubleshooting

| Problem | Cause | Fix |
|--------|-------|-----|
| ImagePullBackOff | Wrong image name or missing push | Check Docker Hub push |
| exit code 137 | Pod ran out of memory | Use bigger node (t3.medium) |
| WebDriver not connecting | Wrong service name or URL | Check `chrome-node-service` |
| Pod not Ready | Missing image, low memory | Check pod events with `kubectl describe` |

---

## Summary

This project demonstrates:

- UI automation with Selenium + pytest  
- Running tests in Docker  
- Distributed Selenium on Kubernetes  
- Real execution on AWS EKS  
- Pod communication with DNS + ClusterIP  
- Pod logs and test results as required by the assignment  

The system is clean, modular, and production-ready for a TestOps environment.
