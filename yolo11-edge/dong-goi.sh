#!/bin/bash
# cloud: ./dong-goi.sh v1  -> dong goi YOLO11 thanh image va day len kho
set -eo pipefail
cd "$(dirname "$0")"; V=$1; KHO=192.168.74.10:5000; KQ=$HOME/ket-qua; mkdir -p $KQ
[[ $V =~ ^v[0-9]+$ ]] || { echo "dung: ./dong-goi.sh v1 (v2, v3...)"; exit 1; }
if curl -fs http://$KHO/v2/yolo11-edge/tags/list | grep -q "\"$V\""; then echo "Kho da co $V. Dung so moi hon, vi edge khong tai lai phien ban da co."; exit 1; fi
sudo -v; B="sudo /usr/local/bin/buildctl"
if ! $B debug workers >/dev/null 2>&1; then
  sudo sh -c 'nohup /usr/local/bin/buildkitd >/tmp/buildkitd.log 2>&1 &'
  for i in $(seq 15); do $B debug workers >/dev/null 2>&1 && break; sleep 2; done
fi
$B debug workers >/dev/null || { sudo tail -20 /tmp/buildkitd.log; exit 1; }
echo "Dang dong goi $V, cho vai phut... (xem chi tiet o cua so khac: tail -f $KQ/kb7-dong-goi-$V.log)"
A=$(date +%s)
if ! $B build --frontend dockerfile.v0 --local context=image --local dockerfile=image --opt build-arg:PHIEN_BAN=$V \
  --output type=image,name=$KHO/yolo11-edge:$V,push=true,registry.insecure=true --progress plain >$KQ/kb7-dong-goi-$V.log 2>&1; then
  echo "DONG GOI LOI:"; tail -20 $KQ/kb7-dong-goi-$V.log; exit 1
fi
python3 - $V $(( $(date +%s)-A )) <<'PY' | tee -a $KQ/kb7-dong-goi.txt
import json, sys, urllib.request
v, giay = sys.argv[1:]
def g(r):
    a = "application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json"
    return json.load(urllib.request.urlopen(urllib.request.Request("http://192.168.74.10:5000/v2/yolo11-edge/manifests/" + r, headers={"Accept": a})))
m = g(v)
if "manifests" in m:
    m = g([x for x in m["manifests"] if x.get("platform", {}).get("os") == "linux"][0]["digest"])
print(f"{v}: dong goi va day len kho {giay} giay, image {sum(l['size'] for l in m['layers'])/1e6:.0f} MB (da nen)")
PY
curl -s http://$KHO/v2/yolo11-edge/tags/list
