#!/bin/bash
# cloud: tai mo hinh YOLO11n (ONNX) cua Ultralytics vao thu muc image/. Chay lai duoc nhieu lan.
# Mot file nhan duoc ca hai co anh vao 640 va 320, nen chep thanh hai ten ma Dockerfile can.
set -eo pipefail
cd "$(dirname "$0")/image"
wget -O yolo11n-640.onnx https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo11n.onnx
cp yolo11n-640.onnx yolo11n-320.onnx
sha256sum -c <<'EOF'
634279b40c07c6391472c51ad45b81ebc48706a9a1fe72dd3396322acd0c053b  yolo11n-640.onnx
634279b40c07c6391472c51ad45b81ebc48706a9a1fe72dd3396322acd0c053b  yolo11n-320.onnx
EOF
