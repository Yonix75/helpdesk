# Portail self-service help desk

Objectif : résoudre les demandes fréquentes sans ticket, et le mesurer. Données fictives uniquement.

    push -> tests -> build Docker -> scan Trivy -> image sur GHCR
    application -> /metrics -> Prometheus -> Grafana

## Lancer
    docker compose up --build
App : http://localhost:8000, Prometheus : :9090, Grafana : :3000 (admin/admin).
Dans Grafana, ajouter la source Prometheus `http://prometheus:9090`, puis des panneaux avec
`helpdesk_tickets_total`, `helpdesk_solved_total`, `helpdesk_guides_total`.

## Kubernetes (kind)
    kind create cluster
    docker build -t helpdesk:local .
    kind load docker-image helpdesk:local
    kubectl apply -f k8s/deploy.yaml
    kubectl port-forward svc/helpdesk 8080:80

## Limites et suite
Démo sans authentification. Un seul réplica et SQLite (données perdues si le pod redémarre).
Le déploiement Kubernetes est manuel. Suite : PostgreSQL, déploiement automatique, Terraform sur AWS.
