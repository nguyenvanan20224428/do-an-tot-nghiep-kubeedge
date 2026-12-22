# Image YOLO11 cho nut bien: mo hinh (ONNX) + chuong trinh nhan dien. KHONG co video.
FROM python:3.13-slim
RUN pip install --no-cache-dir onnxruntime==1.32.0 numpy==2.5.5 opencv-python-headless==5.1.0.95 imageio-ffmpeg==0.6.0
WORKDIR /app
COPY yolo11n-640.onnx yolo11n-320.onnx /app/
COPY dich_vu.py trang.html /app/
ARG PHIEN_BAN=v1
ENV PHIEN_BAN=$PHIEN_BAN PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "/app/dich_vu.py"]
