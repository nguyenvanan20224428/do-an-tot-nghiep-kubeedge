#!/bin/bash
# cloud: dung kho image, cong cu dong goi, trang so do va lich trien khai. Chay lai duoc nhieu lan.
set -eo pipefail
cd "$(dirname "$0")"; BK=v0.25.0
buoc(){ echo; echo "=== $*"; }
sudo -v
buoc "Don cac ban thu truoc (neu co)"
kubectl delete cronjob yolo-edge --ignore-not-found
kubectl delete deploy,svc,configmap kb7-collector yolo-web --ignore-not-found
buoc "1/4 Kho image 192.168.74.10:5000"
kubectl apply -f k8s/registry.yaml; kubectl rollout status deploy/registry --timeout=300s
for i in $(seq 20); do curl -fs http://192.168.74.10:5000/v2/ >/dev/null && break; sleep 2; done
curl -fsS http://192.168.74.10:5000/v2/ >/dev/null && echo "kho dang chay"
buoc "2/4 Cong cu dong goi (BuildKit $BK)"
if ! [ -x /usr/local/bin/buildkitd ]; then
  T=$(mktemp -d); wget -q --show-progress -O $T/b.tgz "https://github.com/moby/buildkit/releases/download/$BK/buildkit-$BK.linux-amd64.tar.gz"
  sudo tar -xzf $T/b.tgz -C /usr/local; rm -rf $T
fi
sudo mkdir -p /etc/buildkit
printf '[worker.oci]\n  enabled = true\n[worker.containerd]\n  enabled = false\n[registry."192.168.74.10:5000"]\n  http = true\n  insecure = true\n' | sudo tee /etc/buildkit/buildkitd.toml >/dev/null
/usr/local/bin/buildctl --version
buoc "3/4 Trang so do"
kubectl create configmap yolo-cloud --from-file=cloud/may_chu.py --from-file=cloud/bang.html --dry-run=client -o yaml | kubectl apply -f -
kubectl create configmap yolo-lich --from-file=cloud/trien_khai.py --from-file=k8s/yolo.yaml --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s/cloud.yaml; kubectl rollout restart deploy/yolo-cloud; kubectl rollout status deploy/yolo-cloud --timeout=300s
for i in $(seq 10); do curl -fs http://192.168.74.10:30800/api/gio >/dev/null && break; sleep 2; done
curl -fsS http://192.168.74.10:30800/api/gio >/dev/null && echo "trang so do dang chay"
buoc "4/4 Lich trien khai"
kubectl get cronjob yolo-lich
echo; echo "XONG CLOUD. Trang so do: http://192.168.74.10:30800"
