#!/bin/bash
# cloud: dua agent nhan luong xuong edge.   ./3-cai-edge.sh edge2     (edge1: chay kho-http.sh tren edge1 truoc)
set -eo pipefail
cd "$(dirname "$0")"; EDGE=${1:-edge2}; V=$(cat PHIEN_BAN)
kubectl get node "$EDGE" --no-headers | grep -qw Ready || { echo "$EDGE chua Ready. Tren $EDGE chay: sudo systemctl restart edgecore, cho 1 phut roi chay lai"; exit 1; }
kubectl label node "$EDGE" ai-edge=co --overwrite
sed "s/{{V}}/$V/" k8s/agent.yaml | kubectl apply -f -
echo "Cho $EDGE tai image va chay agent (lan dau co the vai phut)..."
IP=$(kubectl get node "$EDGE" -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}')
for i in $(seq 100); do     # chi tinh pod cua dung phien ban nay, bo qua pod cu dang tat
  S=$(kubectl get pods -n ai-edge -l app=agent-luong --field-selector spec.nodeName=$EDGE -o jsonpath='{range .items[*]}{.metadata.deletionTimestamp}|{.spec.containers[0].image}|{.status.containerStatuses[0].ready}{"\n"}{end}' 2>/dev/null | grep "^|.*:$V|" | cut -d'|' -f3 | tail -1 || true)
  [ "$S" = true ] && break; [ $((i % 5)) = 0 ] && kubectl get pods -n ai-edge -l app=agent-luong --field-selector spec.nodeName=$EDGE --no-headers | sed 's/^/  /'
  sleep 3
done
kubectl get pods -n ai-edge -o wide
[ "$S" = true ] || { echo "CHUA XONG. Trang thai pod va log:"; kubectl describe pod -n ai-edge -l app=agent-luong | tail -15; kubectl logs -n ai-edge -l app=agent-luong --tail=15; exit 1; }
echo; echo "XONG. Mo tren Windows de tai video len $EDGE:  http://$IP:8090"
