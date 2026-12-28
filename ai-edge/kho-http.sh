#!/bin/bash
# edge1 (hoac edge chua lam KB7): cho containerd tai image tu kho HTTP tren cloud
CFG=/etc/containerd/config.toml; R=192.168.74.10:5000; D=/etc/containerd/certs.d
sudo mkdir -p $D/$R
printf 'server = "http://%s"\n\n[host."http://%s"]\n  capabilities = ["pull", "resolve"]\n' $R $R | sudo tee $D/$R/hosts.toml >/dev/null
[ -f $CFG.truoc-yolo ] || sudo cp $CFG $CFG.truoc-yolo
sudo sed -i -E "s#^([[:space:]]*config_path = ).*#\1\"$D\"#" $CFG       # chi mot thu muc, hai thu muc thi containerd bo qua hosts.toml
grep -nE '^ *config_path' $CFG
sudo systemctl restart containerd; sleep 5
echo "containerd: $(systemctl is-active containerd)"
curl -fsS -m 5 http://$R/v2/_catalog && echo "goi duoc Model repo"
