# AccuKnox QA Trainee Practical Assessment

Candidate: **Sahil Khanande** — QA Automation Engineer

## Problem Statement 1: Containerisation & Deployment of Wisecow on Kubernetes

Wisecow is a small bash web server (fortune + cowsay) serving wisdom on port **4499**.

### What is included

| Artifact | Path |
|---|---|
| Application source | `wisecow.sh` |
| Dockerfile | `Dockerfile` |
| Kubernetes Deployment (2 replicas, probes, resource limits, non-root) | `k8s/deployment.yaml` |
| Kubernetes Service (ClusterIP 80 → 4499) | `k8s/service.yaml` |
| TLS Ingress (ingress-nginx + cert-manager / Let's Encrypt) | `k8s/ingress-tls.yaml` |
| Kustomize bundle | `k8s/kustomization.yaml` |
| GitHub Actions CI/CD (build + push to GHCR; CD step included) | `.github/workflows/ci-cd.yaml` |

### Run locally with Docker

```bash
docker build -t wisecow .
docker run -p 4499:4499 wisecow
# open http://localhost:4499
```

### Deploy on Kubernetes

```bash
#    (or let the CI pipeline tag the image as ghcr.io/<owner>/wisecow)
kubectl apply -k k8s/
kubectl get pods,svc,ingress
kubectl port-forward svc/wisecow 8080:80   # http://localhost:8080
```

### CI/CD

Every push to `main` triggers GitHub Actions, which builds the image and
pushes it to GitHub Container Registry as `latest` and `:<commit-sha>`.
The Continuous Deployment step (kubectl apply + rollout check) is included
in the workflow and can be enabled by adding a `KUBECONFIG` secret.

### TLS (Challenge Goal)

`k8s/ingress-tls.yaml` terminates TLS at ingress-nginx with a Let's Encrypt
certificate issued automatically by cert-manager, and forces HTTP → HTTPS
redirect. Prerequisites: ingress-nginx + cert-manager with a
`letsencrypt-prod` ClusterIssuer, and DNS pointing to the ingress LB.

## Problem Statement 2: Python Scripts (2 objectives chosen)

### 1. System Health Monitoring Script — `scripts/system_health_monitor.py`

Checks CPU, memory, disk usage and running process count; alerts to console
and a log file when thresholds are exceeded. No third-party packages.

```bash
python3 scripts/system_health_monitor.py                 # one check
python3 scripts/system_health_monitor.py --cpu 80 --memory 85 --disk 90 --watch 60
```

### 4. Application Health Checker — `scripts/app_health_checker.py`

Reports an application as UP/DOWN based on HTTP status codes, with retries
and watch mode. Exit code 0 = up, 1 = down.

```bash
python3 scripts/app_health_checker.py http://localhost:4499
python3 scripts/app_health_checker.py https://example.com --watch 30 --retries 3
```

## Test Cases

Manual test cases for the app, Docker image, Kubernetes deployment, CI/CD,
TLS and both scripts are in [`docs/test-cases.csv`](docs/test-cases.csv)
(also shared as a Google Sheet with the submission form).
