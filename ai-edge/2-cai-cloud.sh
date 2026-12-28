#!/bin/bash
# cloud: dung Model registry (30820) va cloud-control (30810), ghi cac model vao registry. Chay lai duoc nhieu lan.
set -eo pipefail
cd "$(dirname "$0")"; C=http://192.168.74.10
echo "=== 1/4 Tam dung KB7 de khoi tranh CPU tren edge2 (go-bo.sh se bat lai)"
if kubectl get cronjob yolo-lich >/dev/null 2>&1; then kubectl patch cronjob yolo-lich -p '{"spec":{"suspend":true}}' >/dev/null; echo "  da tam dung lich yolo-lich"; fi
kubectl delete deployment yolo-edge --ignore-not-found
echo "=== 2/4 Model registry va cloud-control"
kubectl apply -f k8s/cloud.yaml
for t in "model-registry registry" "cloud-control control"; do set -- $t
  kubectl create configmap $1 -n ai-edge --from-file=$2 --dry-run=client -o yaml | kubectl apply -f -
  kubectl rollout restart deployment/$1 -n ai-edge
done
for d in model-registry cloud-control; do kubectl rollout status deployment/$d -n ai-edge --timeout=300s; done
for u in 30820 30810; do for i in $(seq 20); do curl -fs -m 3 $C:$u/healthz >/dev/null && break; sleep 2; done; curl -fsS -m 3 $C:$u/healthz >/dev/null; done
echo "=== 3/4 Ghi model vao registry"
python3 dang-ky.py
echo "=== 4/4 Kiem tra cloud-control doc duoc registry va goi duoc Kubernetes"
for i in $(seq 10); do K=$(curl -s -m 25 $C:30810/api/kiem-tra); case "$K" in *so_model*) break;; esac; sleep 3; done
echo "  $K"
case "$K" in *so_model*) ;; *) echo "CHUA THONG. Xem: kubectl logs -n ai-edge deploy/cloud-control"; exit 1;; esac
echo; echo "XONG CLOUD. Mo tren Windows:"; echo "  Model registry  $C:30820"; echo "  cloud-control   $C:30810"
