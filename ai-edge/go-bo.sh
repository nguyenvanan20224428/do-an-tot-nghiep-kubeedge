#!/bin/bash
# cloud: go toan bo phan nay va bat lai lich cua KB7. Image trong Model repo va so lieu ~/ket-qua/kb8 van giu.
kubectl delete namespace ai-edge --ignore-not-found
kubectl label nodes --all ai-edge- >/dev/null
if kubectl get cronjob yolo-lich >/dev/null 2>&1; then kubectl patch cronjob yolo-lich -p '{"spec":{"suspend":false}}' >/dev/null; echo "Da bat lai lich KB7. Den gio hen YOLO11 se tu len lai edge2 (hoac: cd ~/yolo11-edge && ./hen-gio.sh +3)"; fi
