#!/bin/bash
out=$1
ghi(){ echo "$(TZ=Asia/Ho_Chi_Minh date +%T) $*" >> "$out"; }
while true; do
  cpu=$(kubectl top node edge1 --no-headers 2>/dev/null | awk '{gsub("%","",$3); print $3}')
  khoa=$(kubectl get node edge2 -o jsonpath='{.spec.unschedulable}')
  p1=$(kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge1 --no-headers 2>/dev/null | grep -vc Terminating)
  p2=$(kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge2 --no-headers 2>/dev/null | grep -vc Terminating)
  ghi "cpu_edge1=${cpu}% edge2_khoa=${khoa:-false} pod_edge1=$p1 pod_edge2=$p2"
  if [ "$khoa" = "true" ] && [ "${cpu:-0}" -ge 80 ]; then
    ghi "THEM NUT: mo edge2, chuyen $((p1/2)) pod sang"
    kubectl uncordon edge2 >/dev/null
    kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge1 -o name | head -$((p1/2)) | xargs -r kubectl delete --wait=false >/dev/null
    unset tu
  elif [ "$khoa" != "true" ] && [ $((p1+p2)) -le 2 ] && [ "${cpu:-100}" -lt 50 ]; then
    [ -z "$tu" ] && tu=$SECONDS
    if [ $((SECONDS-tu)) -ge 60 ]; then
      ghi "BOT NUT: khoa edge2, dua $p2 pod ve edge1"
      kubectl cordon edge2 >/dev/null
      kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge2 -o name | xargs -r kubectl delete --wait=false >/dev/null
      unset tu
    fi
  else
    unset tu
  fi
  sleep 5
done
