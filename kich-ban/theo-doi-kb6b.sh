#!/bin/bash
out=$1
while true; do
  t=$(TZ=Asia/Ho_Chi_Minh date +%T)
  n1=$(kubectl get node edge1 --no-headers 2>/dev/null | awk '{print $2}')
  n2=$(kubectl get node edge2 --no-headers 2>/dev/null | awk '{print $2}')
  ep=$(kubectl get endpoints php-apache -o jsonpath='{.subsets[*].addresses[*].ip}' 2>/dev/null | wc -w)
  pods=$(kubectl get pods -l app=php-apache --no-headers \
    -o custom-columns=N:.metadata.name,NODE:.spec.nodeName,P:.status.phase,D:.metadata.deletionTimestamp 2>/dev/null \
    | awk '{d=($4=="<none>")?"":"*xoa"; printf "%s@%s:%s%s ", substr($1,length($1)-4), $2, $3, d}')
  gw=$(kubectl get pods -n kubeedge -l kubeedge=edgemesh-gateway --no-headers \
    -o custom-columns=N:.metadata.name,P:.status.phase,D:.metadata.deletionTimestamp 2>/dev/null \
    | awk '{d=($3=="<none>")?"":"*xoa"; printf "%s:%s%s ", substr($1,length($1)-4), $2, d}')
  echo "$t edge1=$n1 edge2=$n2 ep=$ep $pods| gw: $gw" >> "$out"
  sleep 2
done
