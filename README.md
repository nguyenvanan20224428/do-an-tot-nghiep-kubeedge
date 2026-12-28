# Cân bằng tải và tự động co giãn dịch vụ trên nút biên với KubeEdge

Code của đồ án tốt nghiệp *Xây dựng giải pháp cân bằng tải và tự động co giãn dịch vụ trên các nút biên trong mô hình cloud – edge sử dụng KubeEdge*.

Hệ thống gồm một máy cloud điều khiển hai nút biên, chạy bằng ba máy ảo trên một laptop. Nó làm năm việc:

- **Cân bằng tải:** EdgeMesh chia request cho các pod trên cả hai nút biên.
- **Tự co giãn:** HPA thêm pod khi CPU tăng, bớt pod khi hết tải, từ 1 đến 4 pod.
- **Tự chủ ở biên:** nút biên vẫn phục vụ khi mất kết nối với cloud.
- **Triển khai theo lịch:** đến giờ hẹn, cloud tự đưa phiên bản mới nhất của mô hình YOLO11 xuống nút biên để nhận diện người và xe trong video.
- **Triển khai theo yêu cầu:** khi nút biên nhận một video, cloud tự chọn mô hình chính xác nhất mà nút biên chạy kịp rồi đưa xuống.

![Sơ đồ khối của hệ thống: máy cloud, hai nút biên và máy thật chạy Windows](huong-dan/anh/so-do-khoi.png)

## Trong kho có gì

| Thư mục | Nội dung |
| --- | --- |
| [huong-dan](huong-dan/cai-dat.md) | Hướng dẫn dựng hệ thống từ đầu: chuẩn bị máy, 12 bước cài, cách chạy 7 kịch bản đo, cách sửa lỗi |
| [k8s](k8s) | File cấu hình đưa cho Kubernetes, bảng theo dõi Grafana và script cài giám sát |
| [kich-ban](kich-ban) | Script ghi số liệu và điều khiển của kịch bản KB1 đến KB6 |
| [jmeter](jmeter) | Kịch bản tạo tải và script tính kết quả |
| [yolo11-edge](yolo11-edge) | Bộ cài của KB7: đóng gói YOLO11, kho image, lịch triển khai, trang đưa video, trang số đo |
| [ai-edge](ai-edge) | Bộ cài của KB8: danh mục mô hình, chương trình chọn mô hình trên cloud, agent và chương trình nhận diện trên nút biên |

### k8s

| File | Dùng để |
| --- | --- |
| `whoami.yaml` | Dịch vụ thử, trả về tên pod, để thấy request được chia thế nào |
| `hpa-demo.yaml` | Dịch vụ php-apache dùng để đo tải, kèm HPA từ 1 đến 4 pod với mục tiêu CPU 50% |
| `gateway.yaml` | Mở cổng 23333 trên edge1 và trỏ vào php-apache |
| `lb-php.yaml` | Cách chia tải: lần lượt (`ROUND_ROBIN`) hoặc ngẫu nhiên (`RANDOM`) |
| `ms-patch.json` | Bản vá để metrics-server đọc được số liệu từ nút biên |
| `monitoring-values.yaml` | Cấu hình Prometheus và Grafana, mọi thành phần chính chạy trên cloud |
| `cai-monitoring.sh` | Cài Prometheus và Grafana bằng một lệnh trên cloud, cùng việc với mục 11.1 và 11.2 của hướng dẫn |
| `kubeedge-dashboard.yaml` | Bảng theo dõi 10 ô trong Grafana: trạng thái nút, số pod, CPU mà HPA thấy, CPU và RAM từng máy |

### kich-ban

| Script | Chạy trên | Kịch bản | Làm gì |
| --- | --- | --- | --- |
| `ghi-tai.sh` | cloud | KB1, KB2, KB3, KB5 | Ghi số pod và tổng CPU mỗi 5 giây |
| `dem-request.sh` | cloud | KB3 | Đếm số request từng pod đã nhận |
| `theo-doi.sh` | cloud | KB4 | Ghi trạng thái edge2 và từng pod mỗi 2 giây |
| `co-gian-nut.sh` | cloud | KB5 | Mở edge2 khi edge1 quá tải, khóa lại khi hết tải |
| `kb6-tu-dong.sh` | cloud, bằng sudo | KB6 | Tự ngắt rồi nối lại mạng giữa cloud và hai nút biên |
| `theo-doi-kb6b.sh` | cloud | KB6 | Ghi trạng thái hai nút, từng pod và gateway mỗi 2 giây |
| `ghi-edge.sh` | edge1, edge2, bằng sudo | KB6 | Ghi số container, CPU và cổng 23333 ngay trên nút biên |

Trừ `dem-request.sh` và `kb6-tu-dong.sh`, các script đều cần tên file kết quả, ví dụ `./ghi-tai.sh ~/ket-qua/kb1-lan1.csv`. Bấm Ctrl + C để dừng.

### jmeter

| File | Dùng để |
| --- | --- |
| `kb-test.jmx` | Người dùng giả lập gọi liên tục vào cổng 23333 của edge1. Số người và thời gian chạy đặt bằng tham số `-J`. |
| `phan_tich.py` | Tính thông lượng, thời gian phản hồi và tỷ lệ lỗi từ file `.jtl` mà JMeter ghi ra |

## Cách dùng

1. Dựng ba máy ảo và cài hệ thống theo [hướng dẫn](huong-dan/cai-dat.md), từ phần B đến hết phần C.
2. Chạy từng kịch bản theo phần D của hướng dẫn đó.

Hướng dẫn có sẵn khối lệnh tạo từng file, nên làm theo nó thì chỉ cần chép thư mục `yolo11-edge` và file `k8s/kubeedge-dashboard.yaml`. Nếu muốn dùng thẳng các file trong kho, mở PowerShell ở thư mục kho và chép sang ba máy:

```powershell
# Windows
scp -r k8s kich-ban yolo11-edge an@192.168.74.10:~/
scp -r kich-ban an@192.168.74.11:~/
scp -r kich-ban an@192.168.74.12:~/
```

Rồi đưa các file về đúng chỗ mà hướng dẫn gọi tới:

```bash
# cloud
cp ~/k8s/* ~/kich-ban/*.sh ~/
chmod +x ~/*.sh ~/yolo11-edge/*.sh
mkdir -p ~/ket-qua
```

### Ghi thêm số liệu trên nút biên cho KB6

Script `ghi-edge.sh` cho thấy dịch vụ vẫn chạy trên nút biên trong lúc cloud không nhìn thấy nó. Script cần công cụ crictl, cài một lần trên edge1 và edge2:

```bash
# edge1 và edge2
VER=v1.32.0
wget https://github.com/kubernetes-sigs/cri-tools/releases/download/$VER/crictl-$VER-linux-amd64.tar.gz
sudo tar -xzf crictl-$VER-linux-amd64.tar.gz -C /usr/local/bin
printf 'runtime-endpoint: unix:///run/containerd/containerd.sock\nimage-endpoint: unix:///run/containerd/containerd.sock\n' | sudo tee /etc/crictl.yaml
mkdir -p ~/ket-qua && chmod +x ~/kich-ban/ghi-edge.sh
```

Mỗi lần đo, bật script trên cả hai nút trước khi chạy JMeter:

```bash
# edge1 và edge2
sudo ~/kich-ban/ghi-edge.sh ~/ket-qua/kb6-$(hostname).log
```

## Lưu ý

- **Địa chỉ cố định.** Các file ghi sẵn địa chỉ 192.168.74.10 (cloud), .11 (edge1), .12 (edge2) và tài khoản `an`. Dùng địa chỉ khác thì phải sửa trong `kb6-tu-dong.sh`, `kb-test.jmx` và hai thư mục `yolo11-edge`, `ai-edge`.
- **Không có thông tin bí mật.** Token vào cụm, khóa PSK của EdgeMesh và mật khẩu Grafana được sinh ra lúc cài, không nằm trong kho này. Đừng đưa chúng lên.
- **Mô hình YOLO11n không nằm trong kho.** Script `yolo11-edge/tai-mo-hinh.sh` tải nó từ trang của Ultralytics. Các mô hình của KB8 do `ai-edge/1-dong-goi.sh` tải về. Mô hình theo giấy phép AGPL-3.0.
- **Phiên bản đã dùng:** Ubuntu Server 24.04.3, containerd 2.2.1, Kubernetes v1.32.13, KubeEdge v1.23.1, JMeter 5.6.3. Danh sách đầy đủ ở mục E5 của hướng dẫn.
