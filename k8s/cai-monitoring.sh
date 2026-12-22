#!/bin/bash
echo "===== 1. Kiem tra cum ====="
free -h
kubectl get nodes
if kubectl get nodes --no-headers | grep -qv " Ready"; then
  echo ">>> Co node chua Ready. Chay 'sudo systemctl restart edgecore' tren edge do roi chay lai script."
  exit 1
fi

echo "===== 2. Mo cong metrics cua control-plane ====="
sudo sed -i 's/--bind-address=127.0.0.1/--bind-address=0.0.0.0/' /etc/kubernetes/manifests/kube-controller-manager.yaml /etc/kubernetes/manifests/kube-scheduler.yaml
sudo sed -i 's#--listen-metrics-urls=http://127.0.0.1:2381#--listen-metrics-urls=http://0.0.0.0:2381#' /etc/kubernetes/manifests/etcd.yaml
kubectl get cm kube-proxy -n kube-system -o yaml | sed 's/metricsBindAddress: ""/metricsBindAddress: 0.0.0.0:10249/' | kubectl apply -f -
kubectl rollout restart ds kube-proxy -n kube-system
echo "Cho control-plane khoi dong lai (60 giay)..."
sleep 60
kubectl get pods -n kube-system

echo "===== 3. Cai Prometheus + Grafana (ban day du) ====="
cat <<'EOF' > ~/monitoring-values.yaml
alertmanager:
  service:
    type: NodePort
    nodePort: 30903
  alertmanagerSpec:
    nodeSelector: {kubernetes.io/hostname: cloud}
prometheusOperator:
  nodeSelector: {kubernetes.io/hostname: cloud}
  admissionWebhooks:
    patch:
      nodeSelector: {kubernetes.io/hostname: cloud}
kube-state-metrics:
  nodeSelector: {kubernetes.io/hostname: cloud}
kubeControllerManager:
  serviceMonitor:
    insecureSkipVerify: true
kubeScheduler:
  serviceMonitor:
    insecureSkipVerify: true
prometheus:
  service:
    type: NodePort
    nodePort: 30090
  prometheusSpec:
    nodeSelector: {kubernetes.io/hostname: cloud}
    retention: 7d
    scrapeInterval: 15s
    resources:
      requests: {memory: 512Mi}
      limits: {memory: 1536Mi}
    serviceMonitorSelectorNilUsesHelmValues: false
    podMonitorSelectorNilUsesHelmValues: false
grafana:
  nodeSelector: {kubernetes.io/hostname: cloud}
  service:
    type: NodePort
    nodePort: 30300
EOF
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts 2>/dev/null
helm repo update
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring -f ~/monitoring-values.yaml
echo "Cho tai image va khoi dong (3 phut)..."
sleep 180

echo "===== 4. Ket qua ====="
kubectl get pods -n monitoring -o wide
free -h
