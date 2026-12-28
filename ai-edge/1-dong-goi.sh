#!/bin/bash
# cloud: tai cac model da train (danh sach o models/danh-sach.json), dong goi moi model thanh mot image, day len Model repo.
#   ./1-dong-goi.sh        lan dau
#   ./1-dong-goi.sh v4     sau khi sua chuong trinh trong thu muc image/ (phien ban phai moi hon, vi edge khong tai lai phien ban da co)
set -eo pipefail
cd "$(dirname "$0")"; KHO=192.168.74.10:5000; V=${1:-$(cat PHIEN_BAN)}; LOG=$HOME/ket-qua/kb8-dong-goi; mkdir -p $LOG image/models
[[ $V =~ ^v[0-9]+$ ]] || { echo "dung: ./1-dong-goi.sh v4"; exit 1; }
curl -fsS -m 5 http://$KHO/v2/ >/dev/null || { echo "LOI: khong goi duoc kho image $KHO. Xem: kubectl get pods -l app=registry"; exit 1; }
[ -x /usr/local/bin/buildkitd ] || { echo "LOI: chua co BuildKit. Chay ~/yolo11-edge/cai-cloud.sh truoc"; exit 1; }
sudo -v

echo "=== 1/3 Tai model da train va MediaMTX"
tai(){ # duong_dan  ten_file  ma_sha256
  echo "$3  $2" | sha256sum -c --status 2>/dev/null || { wget -q --show-progress -O "$2" "$1"; echo "$3  $2" | sha256sum -c --status || { echo "LOI: file $2 tai ve bi hong, chay lai lenh nay"; exit 1; }; }
  echo "  co $2"; }
DS=$(python3 -c 'import json; print("\n".join(dict.fromkeys(" ".join((m["file"], m["url"], m["sha256"])) for m in json.load(open("models/danh-sach.json")))))')
while read -r F U S; do tai $U image/models/$F.onnx $S; done <<<"$DS"
tai https://github.com/bluenviron/mediamtx/releases/download/v1.19.3/mediamtx_v1.19.3_linux_amd64.tar.gz mediamtx.tgz a7ba21268fccda3ebc43fdad76b87fddb85ce77e725b5cb637bca724b5394fbe
tar -xzf mediamtx.tgz -C image mediamtx

echo "=== 2/3 Bat BuildKit"
B="sudo /usr/local/bin/buildctl"
if ! $B debug workers >/dev/null 2>&1; then
  sudo sh -c 'nohup /usr/local/bin/buildkitd >/tmp/buildkitd.log 2>&1 &'
  for i in $(seq 15); do $B debug workers >/dev/null 2>&1 && break; sleep 2; done
fi
$B debug workers >/dev/null || { sudo tail -20 /tmp/buildkitd.log; exit 1; }

echo "=== 3/3 Dong goi va day len $KHO, phien ban $V"
goi(){ # ten_image  phien_ban  Dockerfile  [them...]
  local T=$1 P=$2 D=$3 A=$(date +%s); shift 3
  $B build --frontend dockerfile.v0 --local context=image --local dockerfile=image --opt filename=$D "$@" \
     --output type=image,name=$KHO/$T:$P,push=true,registry.insecure=true --progress plain >$LOG/$T-$P.log 2>&1 </dev/null || { echo "LOI khi dong goi $T:"; tail -20 $LOG/$T-$P.log; exit 1; }
  printf '  %-26s %4s giay\n' "$T:$P" $(( $(date +%s)-A )); }
if curl -fs http://$KHO/v2/nen/tags/list | grep -q '"v1"'; then echo "  nen:v1 da co trong kho"; else echo "  dang dong goi lop nen, lan dau vai phut..."; goi nen v1 Dockerfile.nen; fi
goi agent-luong $V Dockerfile.agent
for F in $(cut -d' ' -f1 <<<"$DS"); do goi $F $V Dockerfile.model --opt build-arg:FILE=$F; done
echo $V > PHIEN_BAN
echo; echo "XONG. Model repo dang co:"; curl -s http://$KHO/v2/_catalog
