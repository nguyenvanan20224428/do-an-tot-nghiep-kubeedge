#!/bin/bash
OUT=$1
echo "thoi_gian,so_pod,tong_cpu_m" > "$OUT"
while true; do
  T=$(TZ=Asia/Ho_Chi_Minh date +%H:%M:%S)
  R=$(kubectl get deploy php-apache -o jsonpath='{.status.readyReplicas}')
  C=$(kubectl top pods -l app=php-apache --no-headers 2>/dev/null | awk '{gsub("m","",$2); s+=$2} END {print s+0}')
  echo "$T,$R,$C" | tee -a "$OUT"
  sleep 5
done
