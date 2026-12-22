#!/bin/bash
# edge2: cho containerd tai image tu kho HTTP tren cloud, roi tai thu. Chay lai duoc nhieu lan.
CFG=/etc/containerd/config.toml; R=192.168.74.10:5000; D=/etc/containerd/certs.d; I=$R/yolo11-edge
sudo mkdir -p $D/$R
printf 'server = "http://%s"\n\n[host."http://%s"]\n  capabilities = ["pull", "resolve"]\n' $R $R | sudo tee $D/$R/hosts.toml >/dev/null
[ -f $CFG.truoc-yolo ] || sudo cp $CFG $CFG.truoc-yolo
# containerd 2.2 mac dinh ghi hai thu muc noi bang dau ":", khi do no bo qua hosts.toml -> chi de mot thu muc
sudo sed -i -E "s#^([[:space:]]*config_path = ).*#\1\"$D\"#" $CFG
grep -nE '^ *config_path' $CFG
sudo systemctl restart containerd; sleep 5
echo "containerd: $(systemctl is-active containerd)"
V=$(curl -fsS -m 5 http://$R/v2/yolo11-edge/tags/list | grep -oE '"v[0-9]+"' | tr -d '"' | sort -V | tail -1)
if [ -z "$V" ]; then echo "Kho chua co image (hoac khong goi duoc kho): chua tai thu"
elif ! command -v crictl >/dev/null; then echo "May nay khong co crictl: chua tai thu"
elif echo "Dang tai thu $V..." && sudo crictl pull $I:$V; then
  sudo crictl -t 60s rmi $I:$V && echo "XONG EDGE2: tai duoc $V tu kho, da xoa ban tai thu"
else echo "VAN LOI: xem thong bao cua crictl o tren"; fi
