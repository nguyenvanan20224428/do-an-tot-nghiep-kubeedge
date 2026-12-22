#!/bin/bash
out=$1
while true; do
  t=$(TZ=Asia/Ho_Chi_Minh date +%T)
  nut=$(kubectl get node edge2 --no-headers 2>/dev/null | awk '{print $2}')
  ep=$(kubectl get endpoints php-apache -o jsonpath='{.subsets[*].addresses[*].ip}' 2>/dev/null | wc -w)
  pods=$(kubectl get pods -l app=php-apache --no-headers \
    -o custom-columns=N:.metadata.name,NODE:.spec.nodeName,R:.status.containerStatuses[0].ready,D:.metadata.deletionTimestamp 2>/dev/null \
    | awk '{d=($4=="<none>")?"":"*xoa"; printf "%s@%s:%s%s ", substr($1,length($1)-4), $2, $3, d}')
  echo "$t edge2=$nut ep=$ep $pods" >> "$out"
  sleep 2
done
