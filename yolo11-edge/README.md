# Bộ cài YOLO11 cho nút biên (KB7)

Bộ này đóng gói mô hình YOLO11n thành image, cất vào kho trên cloud, rồi tự triển khai xuống edge2 đúng giờ hẹn. Video được đưa thẳng vào edge2; cloud chỉ nhận số đếm và số đo.

![Đường đi của YOLO11: đóng gói, cất kho, triển khai theo lịch, nhận video, gửi số đo](../huong-dan/anh/duong-di-yolo11.png)

## Chạy theo thứ tự

Phần giải thích từng lệnh và màn hình cần thấy nằm ở bước 12 của [hướng dẫn](../huong-dan/cai-dat.md).

```bash
# cloud
cd ~/yolo11-edge && chmod +x *.sh
./tai-mo-hinh.sh     # tải mô hình, làm một lần
./cai-cloud.sh       # dựng kho image, công cụ đóng gói, trang số đo và lịch
./dong-goi.sh v1     # đóng gói rồi đẩy lên kho; lần sau dùng v2, v3...
scp -r ~/yolo11-edge an@192.168.74.12:~/
```

```bash
# edge2
cd ~/yolo11-edge && ./cai-edge2.sh
python3 do-edge2.py truoc     # đo CPU, RAM khi chưa có YOLO11
```

```bash
# cloud
cd ~/yolo11-edge && ./hen-gio.sh +3     # 3 phút nữa tự triển khai
```

Khi pod đã chạy, mở `http://192.168.74.12:8090` để đưa video vào và `http://192.168.74.10:30800` để xem số đo.

## Từng file

| File | Chạy ở đâu | Để làm gì |
| --- | --- | --- |
| `tai-mo-hinh.sh` | cloud | Tải mô hình YOLO11n và kiểm tra tải đúng file |
| `cai-cloud.sh` | cloud | Dựng kho image, công cụ đóng gói, trang số đo và lịch |
| `dong-goi.sh` | cloud | Đóng gói mô hình thành image rồi đẩy lên kho |
| `cai-edge2.sh` | edge2 | Khai báo kho image cho containerd |
| `hen-gio.sh` | cloud | Đặt giờ triển khai |
| `go-yolo.sh` | cloud | Gỡ YOLO11 khỏi edge2 để làm lại từ đầu |
| `do-edge2.py` | edge2 | Đo CPU, RAM khi chưa có YOLO11, và lấy thời gian tải image |
| `k8s/registry.yaml` | cloud | Khai báo kho image, cổng 5000 |
| `k8s/cloud.yaml` | cloud | Khai báo trang số đo (cổng 30800), quyền hạn và lịch triển khai |
| `k8s/yolo.yaml` | edge2 | Khai báo pod YOLO11. Lịch điền phiên bản mới nhất vào rồi áp dụng, không áp dụng bằng tay. |
| `cloud/trien_khai.py` | cloud | Chương trình mà lịch chạy: hỏi kho bản mới nhất rồi ra lệnh triển khai |
| `cloud/may_chu.py` | cloud | Nhận số đo từ edge2, tính độ trễ, xuất CSV |
| `cloud/bang.html` | cloud | Giao diện của trang số đo |
| `image/Dockerfile` | cloud | Công thức đóng gói: bắt đầu từ Python, thêm thư viện, mô hình và chương trình |
| `image/dich_vu.py` | edge2 | Chương trình nhận diện: nhận video, vẽ khung, đếm, gửi số đo về cloud |
| `image/trang.html` | edge2 | Trang web để đưa video vào |

## Mô hình

YOLO11n do [Ultralytics](https://github.com/ultralytics/ultralytics) phát hành theo giấy phép AGPL-3.0. File ONNX nhận được nhiều cỡ ảnh vào, nên `tai-mo-hinh.sh` tải một lần rồi chép thành hai tên `yolo11n-640.onnx` và `yolo11n-320.onnx` cho hai lựa chọn trên trang đưa video.
