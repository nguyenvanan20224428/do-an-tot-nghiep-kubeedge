#!/bin/bash
# cloud: chay tung model tren edge, do toc do va RAM that, ghi vao Model registry.
#   ./4-do-toc-do.sh edge2                do het        ./4-do-toc-do.sh edge2 yolo11n-640     do mot model
# Moi model khoang 30 giay, lan dau them thoi gian tai image. Dung video va tat JMeter truoc khi do.
set -eo pipefail
cd "$(dirname "$0")"; EDGE=${1:-edge2}; REG=http://192.168.74.10:30820; CTL=http://192.168.74.10:30810
go_model_ranh(){                       # edge co the dang giu san mot model cho video sau: khong co video thi go luon, co video thi thoi
  curl -fsS -m 10 $CTL/api/trang-thai | python3 -c "import json,sys; y=[y for y in json.load(sys.stdin)['yeu_cau'] if y['edge']=='$EDGE' and y['trang_thai'] in ('trien_khai','dang_chay')]; sys.exit(1 if y and (y[0]['trang_thai']=='trien_khai' or (y[0].get('cuoi') or {}).get('fps')) else 0)" \
    && curl -fsS -m 20 -X POST -d "{\"edge\":\"$EDGE\",\"luong\":\"*\"}" $CTL/api/het-luong >/dev/null; }
for i in $(seq 10); do
  kubectl get deployment -n ai-edge nhan-dang-$EDGE >/dev/null 2>&1 || break
  [ $i = 10 ] && { echo "Van con model dang nhan dang video tren $EDGE. Bam Dung o trang cong 8090 cua $EDGE (hoac tat camera) roi chay lai."; exit 1; }
  go_model_ranh && echo "Da go model $EDGE dang giu san" || echo "Dang cho video tren $EDGE dung..."
  sleep 3
done
lay(){ curl -fsS -m 10 $REG/api/models/$1 | python3 -c "import json,sys; d=json.load(sys.stdin); print($2)"; }       # lay mot thong tin cua model trong registry
luc="d['do_tren_edge'].get('$EDGE',{}).get('luc',0)"; HONG=0
printf '%-14s %12s %12s %8s %8s\n' model khung/giay suy_luan_ms RAM_MB CPU_%
for M in ${2:-$(curl -fsS -m 10 $REG/api/models | python3 -c 'import json,sys; print(*[m["id"] for m in json.load(sys.stdin)])')}; do
  CU=$(lay $M "$luc"); IMAGE=$(lay $M "d['image']"); Z=$(lay $M "d['dau_vao']"); XONG=
  kubectl delete job -n ai-edge do-$M --ignore-not-found >/dev/null
  sed -e "s|{{MODEL}}|$M|g" -e "s|{{EDGE}}|$EDGE|g" -e "s|{{IMAGE}}|$IMAGE|" -e "s|{{DAU_VAO}}|$Z|" k8s/do-toc-do.yaml | kubectl apply -f - >/dev/null
  for i in $(seq 130); do sleep 3; MOI=$(lay $M "$luc" 2>/dev/null) || continue
    if [ "$MOI" != "$CU" ]; then XONG=1; break; fi
    if kubectl get pods -n ai-edge -l job-name=do-$M --no-headers 2>/dev/null | grep -q -E 'Error|OOMKilled'; then break; fi
  done
  if [ -n "$XONG" ]; then lay $M "'%-14s %12.1f %12.0f %8d %8d' % (d['id'], *[d['do_tren_edge']['$EDGE'][k] for k in ('fps','suy_luan_ms','ram_mb','cpu')])"; kubectl delete job -n ai-edge do-$M >/dev/null
  else HONG=1; echo "$M: CHUA DO DUOC. Xem: kubectl logs -n ai-edge job/do-$M ; kubectl describe pod -n ai-edge -l job-name=do-$M | tail -15"; fi
  sleep 5
done
[ $HONG = 0 ] && echo && echo "Da ghi vao Model registry: $REG"
