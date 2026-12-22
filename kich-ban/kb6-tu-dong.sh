#!/bin/bash
# Chay: sudo /home/an/kb6-tu-dong.sh
export KUBECONFIG=/home/an/.kube/config
MOC=/home/an/ket-qua/kb6b-moc.txt
CHO_TRUOC=120
CHO_SAU_XOA=30
TOI_DA=450
EDGES="192.168.74.11 192.168.74.12"
moc(){ echo "$(TZ=Asia/Ho_Chi_Minh date +%T) $*" | tee -a "$MOC"; }
ngat(){ for ip in $EDGES; do
  iptables -C INPUT -s $ip -j DROP 2>/dev/null || iptables -I INPUT -s $ip -j DROP
  iptables -C OUTPUT -d $ip -j DROP 2>/dev/null || iptables -I OUTPUT -d $ip -j DROP; done; }
noi(){ for ip in $EDGES; do
  while iptables -D INPUT -s $ip -j DROP 2>/dev/null; do :; done
  while iptables -D OUTPUT -d $ip -j DROP 2>/dev/null; do :; done; done; }
so_luat(){ iptables -S 2>/dev/null | grep -cE '192\.168\.74\.1[12]'; }
so_xoa(){ kubectl get pods -l app=php-apache -o jsonpath='{range .items[*]}{.metadata.deletionTimestamp}{"\n"}{end}' 2>/dev/null | grep -c . ; }
ready(){ kubectl get node $1 -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}' 2>/dev/null; }
ep(){ kubectl get endpoints php-apache -o jsonpath='{.subsets[*].addresses[*].ip}' 2>/dev/null | wc -w; }
trap 'noi; moc "DUNG GIUA CHUNG - da noi lai mang (luat con: $(so_luat))"; exit 1' INT TERM HUP
moc "BAT DAU - chay binh thuong ${CHO_TRUOC}s roi ngat"
sleep $CHO_TRUOC
ngat; moc "NGAT (so luat DROP: $(so_luat))"
t0=$SECONDS; tx=""
while true; do
  d=$((SECONDS-t0)); x=$(so_xoa)
  echo "   da ngat ${d}s | edge1=$(ready edge1) edge2=$(ready edge2) ep_cloud=$(ep) pod_danh_dau_xoa=$x"
  if [ -z "$tx" ] && [ "$x" -ge 4 ]; then tx=$SECONDS; moc "CLOUD DANH DAU XOA du 4 pod (sau ${d}s ngat)"; fi
  if [ -n "$tx" ] && [ $((SECONDS-tx)) -ge $CHO_SAU_XOA ]; then break; fi
  if [ $d -ge $TOI_DA ]; then moc "HET THOI GIAN TOI DA (pod danh dau xoa: $x)"; break; fi
  sleep 5
done
noi; moc "NOI LAI (so luat con lai: $(so_luat))"
t1=$SECONDS; r1=""; r2=""
while [ $((SECONDS-t1)) -lt 300 ]; do
  [ -z "$r1" ] && [ "$(ready edge1)" = "True" ] && r1=1 && moc "edge1 Ready lai"
  [ -z "$r2" ] && [ "$(ready edge2)" = "True" ] && r2=1 && moc "edge2 Ready lai"
  if [ -n "$r1" ] && [ -n "$r2" ] && [ "$(ep)" -ge 4 ]; then moc "Cloud thay du 4 endpoint"; break; fi
  sleep 2
done
moc "KET THUC script"
