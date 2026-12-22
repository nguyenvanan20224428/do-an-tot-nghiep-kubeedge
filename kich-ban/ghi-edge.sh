#!/bin/bash
# chay bang sudo: sudo ~/ghi-edge.sh /home/an/ket-qua/kb6b-edgeX.log
out=$1
echo "thoi_gian,container_php,endpoint_edge_thay,cpu_nut_pct,cong_23333" > "$out"
read -r _ u n s i w x y z _ < /proc/stat; t0=$((u+n+s+i+w+x+y+z)); i0=$((i+w))
while true; do
  sleep 2
  t=$(TZ=Asia/Ho_Chi_Minh date +%T)
  c=$(crictl ps --name php-apache -q 2>/dev/null | wc -l)
  ep=$(curl -s --max-time 12 127.0.0.1:10550/api/v1/namespaces/default/endpoints/php-apache \
     | python3 -c 'import sys,json; d=json.load(sys.stdin); print(sum(len(s.get("addresses",[])) for s in d.get("subsets",[])))' 2>/dev/null || echo "?")
  g=$(ss -lnt 2>/dev/null | grep -c ':23333 ')
  read -r _ u n s i w x y z _ < /proc/stat; t1=$((u+n+s+i+w+x+y+z)); i1=$((i+w))
  cpu=$(( 100*((t1-t0)-(i1-i0)) / (t1-t0) )); t0=$t1; i0=$i1
  echo "$t,$c,$ep,$cpu,$g" | tee -a "$out"
done
