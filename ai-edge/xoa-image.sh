#!/bin/bash
# edge: xoa image cac model, de do lai truong hop edge chua co model. Lop nen van con vi agent dang dung.
# Truoc khi chay: o trang cong 8090 bam Dung roi bam Go model.
C="sudo ctr -n k8s.io images"
MA=$($C ls | awk '$1 ~ /^192\.168\.74\.10:5000\// && $1 !~ /\/(agent-luong|yolo11-edge)[:@]/ {print $3}' | sort -u)
[ -n "$MA" ] || { echo "Khong co image model nao tren may nay"; exit 0; }
for d in $MA; do for i in $($C ls | awk -v d=$d '$3 == d {print $1}'); do $C rm --sync "$i" >/dev/null && echo "da xoa $i"; done; done
echo "Con lai:"; $C ls -q | grep '192\.168\.74\.10:5000/'
echo "Cho 15 giay cho may ranh roi hay bam nhan dang lai"
