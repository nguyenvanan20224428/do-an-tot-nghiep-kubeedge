# Bộ cài triển khai mô hình AI theo yêu cầu (KB8)

Khi edge2 nhận một video kèm loại nhận diện và tốc độ cần có, cloud tra danh mục mô hình, chọn mô hình chính xác nhất mà edge2 chạy kịp, rồi triển khai xuống. Video được xử lý ngay trên edge2; cloud chỉ nhận số đếm và số đo mỗi giây một lần.

## Chạy theo thứ tự

Cần cài xong KB7 trước (`cai-cloud.sh` trên cloud và `cai-edge2.sh` trên edge2 trong thư mục [yolo11-edge](../yolo11-edge)), vì bộ này dùng lại kho image và công cụ đóng gói.

```bash
# cloud
cd ~/ai-edge && chmod +x *.sh *.py
./1-dong-goi.sh          # tải mô hình, đóng gói mỗi mô hình thành một image rồi đẩy lên kho
./2-cai-cloud.sh         # dựng danh mục mô hình và bộ chọn mô hình; lịch của KB7 được tạm dừng
./3-cai-edge.sh edge2    # đưa agent nhận video xuống edge2
./4-do-toc-do.sh edge2   # đo tốc độ, RAM của từng mô hình trên edge2 rồi ghi vào danh mục
```

Sau đó mở trên Windows:

| Địa chỉ | Trang |
| --- | --- |
| `http://192.168.74.12:8090` | Tải video lên, chọn loại nhận diện và tốc độ cần có |
| `http://192.168.74.12:8091` | Xem hình đã vẽ khung |
| `http://192.168.74.10:30810` | Mô hình được chọn, lý do loại các mô hình khác, độ trễ, tải số liệu CSV |
| `http://192.168.74.10:30820` | Danh mục mô hình và số đo trên từng nút biên |

Đo độ trễ của cả chuỗi bằng `./5-do-do-tre.py` trên cloud. Gỡ KB8 và bật lại lịch của KB7 bằng `./go-bo.sh`.

## Từng file

| File | Chạy ở đâu | Để làm gì |
| --- | --- | --- |
| `1-dong-goi.sh` đến `4-do-toc-do.sh` | cloud | Bốn bước cài ở trên |
| `5-do-do-tre.py` | cloud | Tự đo độ trễ từ lúc edge2 có video đến lúc cloud nhận kết quả đầu tiên, năm trường hợp |
| `dang-ky.py` | cloud | Ghi các mô hình trong `models/danh-sach.json` vào danh mục, do `2-cai-cloud.sh` gọi |
| `them-model.py` | cloud | Thêm một mô hình mới vào kho và danh mục |
| `go-bo.sh` | cloud | Gỡ KB8, bật lại lịch của KB7 |
| `kho-http.sh` | nút biên chưa cài KB7 | Khai báo kho image cho containerd |
| `xoa-image.sh` | nút biên | Xóa image các mô hình để đo lại từ đầu |
| `registry/may_chu.py` | cloud | Danh mục mô hình, lưu bằng SQLite, cổng 30820 |
| `control/dieu_khien.py` | cloud | Chọn mô hình, ra lệnh triển khai, theo dõi pod, tính độ trễ, cổng 30810 |
| `image/agent.py` | edge2 | Nhận video, đo CPU và RAM còn trống, hỏi cloud hoặc dùng lại mô hình đang chạy |
| `image/mediamtx.yml` | edge2 | Cấu hình MediaMTX, phần nhận luồng RTSP ở cổng 8554 |
| `image/nhan_dang.py` | edge2 | Chạy mô hình trên từng khung hình, vẽ khung, đếm, gửi số đo về cloud |
| `image/don_image.py` | edge2 | Việc phụ khi đo độ trễ: xóa image mô hình, đọc thời gian tải image |
| `image/Dockerfile.nen` | cloud | Lớp nền dùng chung: Python, ONNX Runtime, OpenCV |
| `image/Dockerfile.model`, `image/Dockerfile.agent` | cloud | Công thức đóng gói image của mô hình và của agent |
| `image/mau.mp4` | edge2 | Đoạn video mẫu 10 giây, dùng khi đo tốc độ mô hình |
| `k8s/cloud.yaml` | cloud | Khai báo danh mục, bộ chọn mô hình và quyền truy cập |
| `k8s/agent.yaml` | cloud | Khai báo agent cho các nút biên có nhãn `ai-edge=co` |
| `k8s/do-toc-do.yaml`, `k8s/don-image.yaml` | cloud | Mẫu Job đo tốc độ và dọn image, script tự điền rồi áp dụng |
| `models/danh-sach.json` | cloud | Thông tin, địa chỉ tải và mã SHA-256 của từng mô hình |
| `models/*.yaml` | cloud | Mẫu triển khai của từng mô hình, bộ chọn mô hình tự điền rồi áp dụng |
| `*/trang.html` | cloud, edge2 | Giao diện của các trang web ở trên |
| `windows/phat-luong.bat` | Windows | Giả làm camera, phát một video thành luồng RTSP tới nút biên |

## Mô hình

YOLO11n, YOLO11s, YOLO11n-pose và YOLOv8n do [Ultralytics](https://github.com/ultralytics/ultralytics) phát hành theo giấy phép AGPL-3.0. Các file ONNX không nằm trong kho này; `1-dong-goi.sh` tải chúng và đối chiếu mã SHA-256. Script này cũng tải [MediaMTX](https://github.com/bluenviron/mediamtx) v1.19.3.
