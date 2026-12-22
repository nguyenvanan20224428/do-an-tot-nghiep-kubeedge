# Hướng dẫn cài đặt hệ thống KubeEdge từ A đến Z

Cập nhật ngày 23/12/2026

Tài liệu này viết cho người chưa từng dùng Linux hay Kubernetes. Làm lần lượt từ trên xuống, bạn sẽ dựng được trên một chiếc laptop một hệ thống gồm một máy cloud điều khiển hai nút biên. Hệ thống tự chia khách cho hai nút, tự thêm bớt bản chạy theo lượng khách, vẫn phục vụ khi mất mạng với cloud, và tự đưa mô hình AI xuống biên theo giờ hẹn.

- **Chỉ muốn hiểu đề tài làm gì:** đọc phần A.
- **Muốn tự dựng:** làm phần B để chuẩn bị, rồi làm 12 bước ở phần C. Mỗi bước cho biết gõ lệnh trên máy nào, lệnh đó làm gì, màn hình phải hiện gì, và làm sao khi không hiện như vậy.
- **Đã dựng xong:** phần D chạy 7 kịch bản đo của đề tài, phần E dùng hằng ngày và sửa lỗi.

* [Phần A. Hình dung cả hệ thống](#phần-a-hình-dung-cả-hệ-thống)
  * [A1. Đề tài làm gì](#a1-đề-tài-làm-gì)
  * [A2. Những từ cần biết](#a2-những-từ-cần-biết)
  * [A3. Sơ đồ khối: máy nào chạy cái gì](#a3-sơ-đồ-khối-máy-nào-chạy-cái-gì)
  * [A4. Khi chạy, các khối phối hợp thế nào](#a4-khi-chạy-các-khối-phối-hợp-thế-nào)
  * [A5. Mỗi thành phần để làm gì, thiếu nó thì sao](#a5-mỗi-thành-phần-để-làm-gì-thiếu-nó-thì-sao)
  * [A6. Thứ tự cài và vì sao](#a6-thứ-tự-cài-và-vì-sao)
* [Phần B. Chuẩn bị](#phần-b-chuẩn-bị)
  * [B1. Máy tính cần có gì](#b1-máy-tính-cần-có-gì)
  * [B2. Tải hai thứ về Windows](#b2-tải-hai-thứ-về-windows)
  * [B3. Cài VMware và đặt mạng cho máy ảo](#b3-cài-vmware-và-đặt-mạng-cho-máy-ảo)
  * [B4. Cách gõ lệnh, cho người chưa dùng bao giờ](#b4-cách-gõ-lệnh-cho-người-chưa-dùng-bao-giờ)
* [Phần C. Cài đặt 12 bước](#phần-c-cài-đặt-12-bước)
  * [Bước 1. Tạo máy cloud](#bước-1-tạo-máy-cloud)
  * [Bước 2. Chuẩn bị Linux và cài containerd](#bước-2-chuẩn-bị-linux-và-cài-containerd)
  * [Bước 3. Nhân bản ra edge1 và edge2](#bước-3-nhân-bản-ra-edge1-và-edge2)
  * [Bước 4. Kubernetes và Flannel trên cloud](#bước-4-kubernetes-và-flannel-trên-cloud)
  * [Bước 5. KubeEdge: nối hai nút biên vào cloud](#bước-5-kubeedge-nối-hai-nút-biên-vào-cloud)
  * [Bước 6. EdgeMesh: cân bằng tải](#bước-6-edgemesh-cân-bằng-tải)
  * [Bước 7. Đường hầm số liệu và metrics-server](#bước-7-đường-hầm-số-liệu-và-metrics-server)
  * [Bước 8. php-apache và HPA: tự co giãn](#bước-8-php-apache-và-hpa-tự-co-giãn)
  * [Bước 9. EdgeMesh Gateway: cửa vào từ bên ngoài](#bước-9-edgemesh-gateway-cửa-vào-từ-bên-ngoài)
  * [Bước 10. JMeter: người dùng giả lập](#bước-10-jmeter-người-dùng-giả-lập)
  * [Bước 11. Prometheus và Grafana: giám sát](#bước-11-prometheus-và-grafana-giám-sát)
  * [Bước 12. Kho image, YOLO11 và lịch triển khai](#bước-12-kho-image-yolo11-và-lịch-triển-khai)
* [Phần D. Chạy 7 kịch bản của đề tài](#phần-d-chạy-7-kịch-bản-của-đề-tài)
  * [D1. Chuẩn bị chung cho KB1 đến KB6](#d1-chuẩn-bị-chung-cho-kb1-đến-kb6)
  * [D2. KB1: một pod cố định](#d2-kb1-một-pod-cố-định)
  * [D3. KB2: bật tự co giãn](#d3-kb2-bật-tự-co-giãn)
  * [D4. KB3: chia lần lượt so với chia ngẫu nhiên](#d4-kb3-chia-lần-lượt-so-với-chia-ngẫu-nhiên)
  * [D5. KB4: mất một pod, mất một nút biên](#d5-kb4-mất-một-pod-mất-một-nút-biên)
  * [D6. KB5: thêm, bớt nút biên theo tải](#d6-kb5-thêm-bớt-nút-biên-theo-tải)
  * [D7. KB6: nút biên mất kết nối với cloud](#d7-kb6-nút-biên-mất-kết-nối-với-cloud)
  * [D8. KB7: triển khai YOLO11 theo lịch và nhận diện video](#d8-kb7-triển-khai-yolo11-theo-lịch-và-nhận-diện-video)
  * [D9. Trả hệ thống về bình thường](#d9-trả-hệ-thống-về-bình-thường)
* [Phần E. Dùng hằng ngày và sửa lỗi](#phần-e-dùng-hằng-ngày-và-sửa-lỗi)
  * [E1. Kiểm tra cả hệ thống](#e1-kiểm-tra-cả-hệ-thống)
  * [E2. Bật, tắt và sao lưu](#e2-bật-tắt-và-sao-lưu)
  * [E3. Tự tìm lỗi theo bốn câu hỏi](#e3-tự-tìm-lỗi-theo-bốn-câu-hỏi)
  * [E4. Cổng và địa chỉ](#e4-cổng-và-địa-chỉ)
  * [E5. Phiên bản đã dùng](#e5-phiên-bản-đã-dùng)

## Phần A. Hình dung cả hệ thống

### A1. Đề tài làm gì

Bình thường, dịch vụ trên mạng chạy trong một trung tâm máy chủ ở xa, gọi là **cloud**. Điện toán biên đặt thêm những máy nhỏ ngay gần người dùng, gọi là **nút biên**: trong cửa hàng, nhà máy, hay ở ngã tư có camera. Phục vụ ngay tại chỗ thì nhanh hơn, và không phải gửi mọi thứ về trung tâm.

Đặt máy ở biên lại sinh ra bốn vấn đề. Đề tài giải quyết từng vấn đề như sau:

| Vấn đề ở nút biên | Cách giải quyết | Thành phần làm việc đó |
| --- | --- | --- |
| Khách dồn vào một máy trong khi máy bên cạnh rảnh | **Cân bằng tải:** chia lượt khách cho cả hai nút biên | EdgeMesh (bước 6) |
| Lúc đông thì quá tải, lúc vắng thì lãng phí | **Tự co giãn:** đông thì chạy thêm bản sao của dịch vụ, vắng thì bớt | metrics-server và HPA (bước 7, 8) |
| Mạng về cloud hay đứt | **Tự chủ:** nút biên nhớ lệnh và chạy tiếp khi mất cloud | KubeEdge (bước 5) |
| Phải đến tận nơi mới cập nhật được mô hình AI | **Triển khai theo lịch:** đến giờ hẹn, cloud tự đưa bản mới xuống biên | Kho image và CronJob (bước 12) |

Làm xong cả 12 bước, bạn xem tận mắt được bốn việc:

1. Gọi dịch vụ 10 lần, thấy lượt gọi rơi xen kẽ vào hai nút biên, mỗi nút 5 lần (cuối bước 6).
2. Cho 10 người dùng giả lập truy cập liên tục, thấy số bản chạy tự tăng từ 1 lên 4, hết khách thì tự về 1 (kịch bản KB2).
3. Cắt mạng giữa cloud và hai nút biên, thấy khách vẫn được phục vụ (kịch bản KB6).
4. Đến giờ hẹn, mô hình YOLO11 tự chạy trên edge2. Đưa một video giao thông vào thì nhận lại video đã khoanh người và xe (bước 12).

### A2. Những từ cần biết

Để dễ nhớ, tài liệu so sánh hệ thống với một chuỗi cửa hàng: cloud là trụ sở, hai nút biên là hai cửa hàng.

| Từ | Nghĩa | Trong chuỗi cửa hàng |
| --- | --- | --- |
| Máy ảo | Một máy tính chạy bên trong máy tính khác. Laptop này chạy ba máy ảo. | Ba mặt bằng trong cùng một tòa nhà |
| Cloud | Máy trung tâm, ra lệnh và theo dõi | Trụ sở |
| Nút biên (edge) | Máy nhỏ đặt gần người dùng, nơi dịch vụ thật sự chạy | Cửa hàng |
| Image | Gói đóng sẵn một chương trình cùng mọi thứ nó cần để chạy | Bộ quy trình và dụng cụ của một quầy |
| Container | Một chương trình đang chạy từ image | Quầy đang hoạt động |
| Pod | Đơn vị nhỏ nhất mà Kubernetes quản lý, thường chứa đúng một container. “Thêm pod” nghĩa là chạy thêm một bản sao của dịch vụ. | Một quầy phục vụ |
| Cụm (cluster) | Tất cả các máy do Kubernetes quản lý chung | Cả chuỗi |
| Nút (node) | Một máy trong cụm: cloud, edge1 hoặc edge2 | Một địa điểm của chuỗi |
| Deployment | Tờ khai “cần chạy mấy pod, từ image nào”. Thiếu pod thì Kubernetes tự tạo bù. | Bảng phân ca: lúc nào cũng phải đủ quầy |
| Service | Một địa chỉ cố định đứng trước nhóm pod, vì pod sinh ra, mất đi và đổi địa chỉ liên tục | Số tổng đài chung |
| Request | Một lần người dùng gọi tới dịch vụ | Một lượt khách |
| Tải (load) | Lượng request dịch vụ đang phải xử lý | Độ đông khách |
| Namespace | Ngăn để xếp pod theo nhóm, ví dụ kube-system, kubeedge, monitoring | Phòng ban |
| File YAML | File chữ ghi “tôi muốn có những gì”, đưa cho Kubernetes bằng lệnh `kubectl apply` | Tờ yêu cầu gửi trụ sở |

### A3. Sơ đồ khối: máy nào chạy cái gì

Cả hệ thống nằm trên một laptop. VMware chạy ba máy ảo: một máy đóng vai cloud và hai máy đóng vai nút biên. Cloud chỉ ra quyết định, còn dịch vụ thật chạy trên hai nút biên.

![Sơ đồ khối của hệ thống: máy cloud, hai nút biên và máy thật chạy Windows](anh/so-do-khoi.png)

Cách đọc: mỗi khung lớn là một máy, mỗi ô là một chương trình. Số ở góc ô là bước cài chương trình đó ở phần C. Màu cho biết ô thuộc phần nào của đề tài.

Theo cách ví von ở trên: trụ sở (cloud) ra lệnh và xem báo cáo. Khách (JMeter) luôn vào cửa edge1, rồi EdgeMesh chia khách cho cả hai cửa hàng. Khi quá đông, trụ sở cho mở thêm quầy (pod); hết khách thì đóng bớt.

### A4. Khi chạy, các khối phối hợp thế nào

Ba luồng lặp đi lặp lại và khép thành một vòng: khách đông lên, CPU tăng, cloud thêm pod, rồi request được chia cho cả pod mới.

![Ba luồng khi hệ thống chạy: request, số liệu và lệnh điều khiển](anh/luong-chay.png)

1. **Luồng request (chia tải).** JMeter gọi `192.168.74.11:23333`. EdgeMesh Gateway trên edge1 nhận, rồi EdgeMesh chọn một pod php-apache trên edge1 hoặc edge2.
2. **Luồng số liệu (co giãn).** Cứ 15 giây, metrics-server lấy mức dùng CPU của từng pod qua đường hầm. HPA so với mức 50% rồi tính số pod cần chạy, từ 1 đến 4.
3. **Luồng điều khiển.** Kubernetes chọn nút cho pod mới, CloudCore đưa lệnh xuống EdgeCore, EdgeCore nhờ containerd chạy container.

Với KubeEdge, cloud không gọi thẳng xuống nút biên; nút biên luôn là bên mở kết nối lên trước. Khi mất kết nối với cloud, luồng request vẫn chạy, chỉ co giãn tạm dừng (đo ở KB6).

### A5. Mỗi thành phần để làm gì, thiếu nó thì sao

Bảng này trả lời nhanh câu “cài cái đó để làm gì”. Số bước trùng với số trên sơ đồ khối. Bước 3 không có trong bảng vì chỉ nhân bản máy, không cài thêm gì.

| Bước | Thành phần | Cài trên | Có tác dụng gì | Thiếu nó thì |
| --- | --- | --- | --- | --- |
| 1 | VMware, 3 máy ảo | Laptop | Tạo một cloud và hai nút biên trên một máy thật | Không có nhiều nút để chia tải |
| 2 | containerd | Cả 3 máy ảo | Tải image và chạy container | Có lệnh nhưng không gì chạy được |
| 4 | Kubernetes | cloud | Giữ số pod đúng như khai báo, xếp pod vào nút, tạo lại pod khi pod chết | Phải bật, tắt từng container bằng tay |
| 4 | Flannel | cloud | Cấp mạng cho pod trên cloud | Máy cloud kẹt ở NotReady |
| 5 | CloudCore | cloud | Đưa lệnh của Kubernetes xuống nút biên | Kubernetes không điều khiển được nút biên |
| 5 | EdgeCore | edge1, edge2 | Nhận lệnh, chạy pod, nhớ lệnh khi mất mạng | Máy đó không vào được cụm |
| 5 | CNI bridge | edge1, edge2 | Cấp địa chỉ IP cho pod trên từng nút biên | Pod trên nút biên không có mạng |
| 6 | EdgeMesh | Cả 3 máy ảo | Tìm dịch vụ và chia request giữa hai nút biên | Không chia được tải, vì pod ở hai nút không gọi được nhau |
| 7 | EdgeStream | edge1, edge2 | Đường hầm để cloud đọc log và CPU của pod trên nút biên | `kubectl logs` báo lỗi, HPA không có số liệu |
| 7 | metrics-server | cloud | Gom số liệu CPU, RAM của mọi pod | HPA báo `<unknown>`, không co giãn |
| 8 | php-apache | edge1, edge2 | Dịch vụ mẫu tốn CPU, để tạo ra tình huống quá tải | Không có gì để đo |
| 8 | HPA | cloud | Tự thêm, bớt pod theo CPU | Số pod cố định, đông khách thì chậm |
| 9 | EdgeMesh Gateway | edge1 | Mở một cổng cho máy bên ngoài gọi vào | Chỉ gọi được dịch vụ từ bên trong cụm |
| 10 | JMeter | Windows | Giả lập nhiều người dùng, đo thời gian phản hồi | Không có số để so sánh các kịch bản |
| 11 | Prometheus | cloud | Thu và lưu số liệu theo thời gian | Không xem lại được diễn biến |
| 11 | Grafana | cloud | Vẽ biểu đồ từ số liệu của Prometheus | Không có hình cho báo cáo |
| 12 | BuildKit, kho image | cloud | Đóng gói YOLO11 và giữ các phiên bản | edge2 không có chỗ để tải mô hình |
| 12 | CronJob | cloud | Đến giờ hẹn tự triển khai phiên bản mới nhất | Phải triển khai bằng tay |
| 12 | YOLO11 | edge2 | Nhận diện vật thể trong video ngay tại biên | Không có dịch vụ AI để thử |

### A6. Thứ tự cài và vì sao

Mỗi bước dựa vào bước trước nó, nên làm sai thứ tự thì bước sau không chạy. Năm bước đầu dựng nền và cụm; từ bước 6 mới là phần chính của đề tài.

![Thứ tự cài 12 bước, cái nào cần có trước](anh/thu-tu-cai.png)

- HPA (bước 8) tính số pod theo CPU, nên phải có metrics-server (bước 7) đo CPU trước.
- Gateway (bước 9) nhận khách rồi nhờ EdgeMesh (bước 6) chuyển vào php-apache (bước 8), nên đứng sau cả hai.
- Giám sát và YOLO11 (bước 11, 12) chỉ cần cụm đã đủ ba máy, không phụ thuộc vào chia tải hay co giãn.

## Phần B. Chuẩn bị

### B1. Máy tính cần có gì

| Cần có | Vì sao | Xem ở đâu |
| --- | --- | --- |
| RAM 16 GB | Ba máy ảo dùng 9 GB (5 + 2 + 2), phần còn lại cho Windows và JMeter | Bấm Ctrl + Shift + Esc, mở thẻ Performance, chọn Memory |
| CPU từ 4 nhân, đã bật ảo hóa | Ba máy ảo được cấp tổng cộng 6 CPU ảo. Không bật ảo hóa thì VMware không chạy được máy ảo. | Cùng cửa sổ đó, chọn CPU: dòng Cores, và dòng Virtualization phải ghi Enabled |
| Ổ SSD nên còn trống khoảng 100 GB | Chứa ba máy ảo và các bản sao lưu | Mở This PC |
| Windows 10 hoặc 11, 64-bit | VMware và JMeter chạy trên Windows | Settings → System → About |
| Internet | Mỗi bước đều tải phần mềm hoặc image | Mở thử một trang web bất kỳ |

Nếu dòng Virtualization ghi **Disabled**: khởi động lại máy, vào BIOS (thường bấm F2, F10 hoặc Del ngay khi máy vừa bật), tìm mục Intel Virtualization Technology (máy AMD ghi là SVM Mode), chuyển sang Enabled, rồi lưu và thoát.

### B2. Tải hai thứ về Windows

1. **VMware Workstation Pro**, phần mềm tạo máy ảo. Bản này miễn phí và không cần khóa bản quyền, nhưng phải tạo tài khoản Broadcom mới tải được. Làm theo [trang hướng dẫn của Broadcom](https://knowledge.broadcom.com/external/article/368667). Khi đăng ký, khai đúng họ tên và địa chỉ, vì hồ sơ phải được duyệt rồi mới cho tải.
2. **Ubuntu Server 24.04.3**, hệ điều hành cho ba máy ảo: [ubuntu-24.04.3-live-server-amd64.iso](https://releases.ubuntu.com/24.04/ubuntu-24.04.3-live-server-amd64.iso), khoảng 3,1 GB. Trang tải còn có bản 24.04.4 và 24.04.5; chọn đúng 24.04.3 để các màn hình giống tài liệu.

Mọi phần mềm khác được tải bằng lệnh, ngay trong từng bước.

### B3. Cài VMware và đặt mạng cho máy ảo

**Cài VMware:** chạy file vừa tải, bấm Next đến hết. Nếu trình cài hỏi khóa bản quyền thì để trống rồi chọn Finish.

**Đặt dải địa chỉ mạng là 192.168.74.0.** VMware tự chọn dải địa chỉ khác nhau cho mỗi máy tính. Mọi lệnh trong tài liệu dùng địa chỉ 192.168.74.x, nên đặt cho giống thì không phải sửa lệnh nào.

1. Mở VMware, vào menu Edit → Virtual Network Editor…
2. Bấm Change Settings, chọn Yes để cho phép.
3. Trong danh sách phía trên, bấm chọn dòng VMnet8 (loại NAT).
4. Ở ô Subnet IP gõ `192.168.74.0`, ô Subnet mask gõ `255.255.255.0`.
5. Bấm NAT Settings…, ô Gateway IP gõ `192.168.74.2`, bấm OK.
6. Bấm Apply rồi OK.

VMnet8 là mạng riêng nối Windows với các máy ảo. Kiểu NAT nghĩa là các máy ảo dùng chung đường Internet của laptop.

**Kiểm tra:** mở PowerShell (bấm phím Windows, gõ `powershell`, bấm Enter), dán lệnh sau rồi bấm Enter:

```powershell
# Windows
ipconfig
```

**Cần thấy** mục VMnet8 có địa chỉ 192.168.74.1. Đó là địa chỉ của laptop trong mạng riêng này.

```plain
Ethernet adapter VMware Network Adapter VMnet8:
   IPv4 Address. . . . . . . . . . . : 192.168.74.1
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
```

### B4. Cách gõ lệnh, cho người chưa dùng bao giờ

Mọi máy ảo đều không có chuột và cửa sổ đồ họa. Bạn điều khiển chúng bằng cách gõ lệnh từ PowerShell trên Windows, qua một chương trình tên là SSH. Dòng nhắc ở đầu mỗi dòng cho biết bạn đang ở máy nào.

![Đọc dòng nhắc lệnh để biết đang ở máy nào, và bốn cửa sổ dùng trong tài liệu](anh/cua-so-lenh.png)

**Cách chạy một khối lệnh trong tài liệu:**

1. Xem dòng đầu của khối, ví dụ `# cloud`, để biết phải gõ trên máy nào. Nhìn dòng nhắc để chắc đang ở đúng cửa sổ.
2. Chép cả khối, kể cả các dòng ghi chú.
3. Bấm chuột phải vào cửa sổ lệnh để dán. Nếu Windows hỏi về việc dán nhiều dòng, chọn Paste anyway.
4. Bấm Enter, rồi chờ đến khi dòng nhắc hiện lại.

**Mỗi khi vừa vào một máy ảo, gõ `sudo -v` rồi nhập mật khẩu trước.** Máy sẽ không hỏi lại trong 15 phút, nhờ vậy khối lệnh dài không bị ngắt giữa chừng. Lúc gõ mật khẩu màn hình không hiện gì cả; cứ gõ đúng rồi bấm Enter.

**Ý nghĩa các ký hiệu hay gặp:**

| Trong lệnh | Nghĩa |
| --- | --- |
| Dòng bắt đầu bằng `#` | Ghi chú cho người đọc, máy bỏ qua |
| `sudo` đứng đầu | Chạy với quyền quản trị |
| `cat <<'EOF' > ten-file` | Tạo một file. Nội dung file là các dòng phía dưới, cho đến dòng chỉ có chữ EOF. |
| Dấu `\|` giữa hai lệnh | Đưa kết quả của lệnh bên trái cho lệnh bên phải xử lý tiếp |
| Dấu `\` ở cuối dòng | Lệnh còn tiếp ở dòng dưới |
| Dấu `~` | Thư mục riêng của bạn, tức là /home/an |
| `sleep 60` | Chờ 60 giây. Màn hình đứng im là bình thường. |
| Ctrl + C | Dừng lệnh đang chạy |

**Bảy lệnh kubectl đủ dùng cho cả tài liệu.** kubectl là lệnh để hỏi và ra yêu cầu cho Kubernetes, có từ bước 4 và chỉ gõ trên máy cloud.

| Lệnh | Dùng khi muốn biết hoặc muốn làm |
| --- | --- |
| `kubectl get nodes` | Các máy trong cụm có khỏe không? |
| `kubectl get pods -A` | Đang chạy những pod nào, ở mọi namespace? |
| `kubectl get pods -o wide` | Pod nào nằm trên máy nào, địa chỉ gì? |
| `kubectl logs TEN_POD` | Pod đang in ra những gì? |
| `kubectl describe pod TEN_POD` | Vì sao pod chưa chạy? Đọc phần Events ở cuối. |
| `kubectl apply -f FILE` | Đưa một file khai báo cho Kubernetes thực hiện |
| `kubectl delete pod TEN_POD` | Xóa một pod. Deployment sẽ tự tạo pod khác thay thế. |

**Đọc bảng pod.** Ví dụ một dòng kết quả của `kubectl get pods -o wide`:

```text
NAME                     READY  STATUS   RESTARTS  AGE  IP         NODE
whoami-657c67f5fd-2w8dd  1/1    Running  0         40s  10.88.1.3  edge1
```

| Cột | Nghĩa |
| --- | --- |
| NAME | Tên pod: tên dịch vụ cộng một đoạn chữ ngẫu nhiên. Trên máy bạn đoạn này sẽ khác. |
| READY | 1/1 nghĩa là 1 trong 1 container đã sẵn sàng. 0/1 là chưa. |
| STATUS | Running: đang chạy. ContainerCreating: đang tải image. Pending: chưa có máy nhận. ErrImagePull: không tải được image. CrashLoopBackOff: chương trình cứ bật lên rồi tắt. |
| RESTARTS | Số lần phải khởi động lại |
| AGE | Pod đã chạy được bao lâu |
| IP, NODE | Địa chỉ của pod và máy đang chạy pod đó |

## Phần C. Cài đặt 12 bước

Mỗi bước trình bày giống nhau: hình hệ thống sau bước đó, trước và sau khác nhau chỗ nào, vì sao phải làm, các lệnh, rồi phần kiểm tra. Chỉ sang bước sau khi mọi ô ở phần kiểm tra đều đúng.

> Flannel, EdgeMesh, metrics-server và bộ giám sát được tải bản mới nhất tại lúc cài. Cài lại sau này có thể ra phiên bản khác với lần đã chạy. Bảng phiên bản đã dùng nằm ở mục E5.

### Bước 1. Tạo máy cloud

![Hệ thống sau bước 1](anh/buoc-01.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Laptop chỉ có Windows | Có một máy Ubuntu tên cloud, địa chỉ cố định 192.168.74.10, điều khiển được từ PowerShell |

**Bước này làm gì:** tạo một máy tính ảo bên trong laptop, cài hệ điều hành Ubuntu cho nó, rồi đặt cho nó một địa chỉ không đổi. Hai nút biên sẽ được nhân bản từ máy này ở bước 3.

**Vì sao phải làm:**

- **Dùng máy ảo:** đề tài cần một cloud và ít nhất hai nút biên thì mới có chỗ để chia tải, trong khi chỉ có một laptop.
- **Dùng Ubuntu Server:** bản này không có màn hình đồ họa nên nhẹ, và là hệ điều hành mà Kubernetes, KubeEdge đều hỗ trợ.
- **Đặt IP cố định:** chứng chỉ của Kubernetes và cấu hình của hai nút biên đều ghi sẵn địa chỉ 192.168.74.10. Nếu địa chỉ đổi thì cả cụm hỏng.

#### 1.1. Tạo máy ảo trong VMware

1. Mở VMware, chọn File → New Virtual Machine…, chọn Typical, bấm Next.
2. Chọn “I will install the operating system later”, bấm Next. Chọn như vậy để VMware không tự cài theo kiểu riêng của nó.
3. Chọn Linux, ô Version chọn Ubuntu 64-bit, bấm Next.
4. Ô Virtual machine name gõ `cloud`, bấm Next.
5. Ô Maximum disk size gõ `40`, chọn Store virtual disk as a single file, bấm Next. File này chỉ lớn dần theo dữ liệu thật, không chiếm ngay 40 GB.
6. Bấm Customize Hardware… và đặt bốn mục như bảng dưới, rồi bấm Close, Finish.

| Mục | Đặt là | Vì sao |
| --- | --- | --- |
| Memory | 5120 MB (5 GB) | Máy cloud gánh cả bộ điều khiển và bộ giám sát |
| Processors | 1 processor, 2 cores | Kubernetes cần ít nhất 2 CPU |
| New CD/DVD | Use ISO image file, chọn file Ubuntu đã tải | Giống như bỏ đĩa cài vào máy |
| Network Adapter | NAT | Dùng mạng 192.168.74.0 đã đặt ở mục B3 |

#### 1.2. Cài Ubuntu

Bấm Power on this virtual machine, rồi bấm chuột vào trong màn hình máy ảo. Trình cài chỉ dùng bàn phím: phím mũi tên để di chuyển, phím cách để tích ô, Enter để chọn. Muốn đưa chuột ra ngoài thì bấm Ctrl + Alt.

| Màn hình hiện ra | Chọn |
| --- | --- |
| Menu đầu tiên | Try or Install Ubuntu Server |
| Chọn ngôn ngữ | English |
| Installer update available (có thể hiện) | Continue without updating |
| Keyboard configuration | Giữ English (US), chọn Done |
| Choose the type of installation | Ubuntu Server. Không tích Search for third-party drivers. |
| Network configuration | Chờ card ens33 hiện địa chỉ 192.168.74.…, rồi Done |
| Proxy configuration | Để trống, Done |
| Ubuntu archive mirror | Chờ kiểm tra xong, Done |
| Guided storage configuration | Giữ nguyên, Done |
| Storage configuration | Done, rồi Continue. Lệnh xóa ổ đĩa ở đây chỉ xóa ổ của máy ảo. |
| Profile configuration | Your name: `an`. Your server’s name: `cloud`. Username: `an`. Tự đặt mật khẩu và nhớ kỹ. |
| Upgrade to Ubuntu Pro | Skip for now |
| SSH configuration | Tích Install OpenSSH server, rồi Done |
| Featured server snaps | Không tích gì, Done |
| Khi báo Installation complete | Reboot Now. Nếu máy nhắc lấy đĩa ra thì bấm Enter. |

Dùng đúng tên tài khoản `an` và tên máy `cloud`, vì các lệnh sau đều ghi sẵn hai tên này. Tích Install OpenSSH server để điều khiển được máy từ PowerShell.

#### 1.3. Vào máy cloud từ PowerShell

Trong màn hình máy ảo, đăng nhập bằng `an` và mật khẩu, rồi gõ lệnh sau để xem địa chỉ tạm của máy:

```bash
# cloud, gõ trong cửa sổ VMware
ip -4 addr show
```

Tìm dòng `inet 192.168.74.…`, ví dụ 192.168.74.128. Từ đây dùng PowerShell trên Windows, vì ở đó dán lệnh được, còn trong cửa sổ VMware thì không. Mở PowerShell và gõ (thay 128 bằng số bạn vừa thấy):

```powershell
# Windows
ssh an@192.168.74.128
```

Lần đầu máy hỏi có tin máy này không: gõ `yes`, Enter, rồi nhập mật khẩu. Dòng nhắc đổi thành `an@cloud:~$` là đã vào được.

#### 1.4. Cho Ubuntu dùng hết ổ đĩa và đặt tên các máy

Gõ `sudo -v` và nhập mật khẩu, rồi dán khối này:

```bash
# cloud
# trình cài chỉ dùng một nửa ổ đĩa ảo; lệnh này cho Ubuntu dùng hết
sudo lvextend -r -l +100%FREE /dev/ubuntu-vg/ubuntu-lv
df -h /
# ghi tên ba máy vào /etc/hosts, để gọi nhau bằng tên thay cho địa chỉ số
sudo sed -i '/^127\.0\.1\.1/d' /etc/hosts
printf '192.168.74.10 cloud\n192.168.74.11 edge1\n192.168.74.12 edge2\n' | sudo tee -a /etc/hosts
```

**Cần thấy** dòng ổ đĩa có Size khoảng 38G, rồi ba dòng địa chỉ của cloud, edge1, edge2.

#### 1.5. Đặt địa chỉ cố định

```bash
# cloud
# lấy tên card mạng của máy (thường là ens33)
CARD=$(ip -o route show default | awk '{print $5; exit}')
echo "Card mang: $CARD"
# ghi file cấu hình: địa chỉ .10, cổng ra Internet là .2 của VMware
sudo tee /etc/netplan/01-static.yaml > /dev/null <<EOF
network:
  version: 2
  ethernets:
    $CARD:
      dhcp4: false
      addresses: [192.168.74.10/24]
      routes:
        - to: default
          via: 192.168.74.2
      nameservers:
        addresses: [192.168.74.2, 8.8.8.8]
EOF
sudo chmod 600 /etc/netplan/01-static.yaml
# cất cấu hình tự động cũ đi, để nó không ghi đè lên địa chỉ mới
echo 'network: {config: disabled}' | sudo tee /etc/cloud/cloud.cfg.d/99-disable-network-config.cfg
sudo mv /etc/netplan/50-cloud-init.yaml ~/50-cloud-init.yaml.bak
# áp dụng: sau dòng này cửa sổ sẽ đứng im
sudo netplan apply
```

Cửa sổ đứng im là đúng, vì địa chỉ của máy vừa đổi. Đóng cửa sổ đó, mở PowerShell mới và vào lại bằng địa chỉ mới:

```powershell
# Windows
ssh an@192.168.74.10
```

#### Kiểm tra trước khi sang bước 2

```bash
# cloud
ip -4 addr show | grep 192.168.74
ping -c 3 google.com
df -h /
```

- [ ] Dòng địa chỉ có `192.168.74.10/24`.
- [ ] Lệnh ping báo `0% packet loss`, tức là máy ra được Internet.
- [ ] `df -h /` cho thấy ổ đĩa khoảng 38G.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| VMware báo VT-x hoặc AMD-V bị tắt | Bật ảo hóa trong BIOS (mục B1) |
| Trình cài không hiện địa chỉ mạng | Chờ khoảng 30 giây. Vẫn không có thì kiểm tra Network Adapter đã chọn NAT chưa. |
| `ssh` báo Connection refused | Chưa tích Install OpenSSH server. Trong cửa sổ VMware gõ `sudo apt install -y openssh-server`. |
| `ssh` báo Connection timed out | Gõ sai địa chỉ, hoặc mạng VMnet8 chưa đặt đúng (mục B3) |
| `ssh` báo Permission denied | Sai mật khẩu, gõ lại |
| `lvextend` báo không còn chỗ trống | Ubuntu đã dùng hết ổ đĩa sẵn rồi, bỏ qua |
| `mv` báo không có file 50-cloud-init.yaml | Gõ `ls /etc/netplan` để xem tên thật, rồi chạy lại lệnh `mv` với tên đó |

### Bước 2. Chuẩn bị Linux và cài containerd

![Hệ thống sau bước 2](anh/buoc-02.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Ubuntu vừa cài, chưa chạy được container | Máy tải được image và chạy được container, sẵn sàng cho Kubernetes |

**Bước này làm gì:** chỉnh vài thiết lập của Linux mà Kubernetes yêu cầu, rồi cài **containerd**. Đây là chương trình thật sự tải image và chạy container; Kubernetes trên cloud và EdgeCore trên nút biên chỉ ra lệnh cho nó. Làm trên cloud trước khi nhân bản, để hai nút biên có sẵn.

**Vì sao phải làm:**

- **Tắt swap:** swap là phần ổ đĩa dùng thay RAM khi thiếu. Mặc định Kubernetes không chạy khi máy còn dùng swap, vì khi đó mức RAM cấp cho từng pod không còn đúng.
- **Bật overlay, br\_netfilter và chuyển tiếp gói tin:** overlay để Linux ghép được các lớp của image. Hai thứ còn lại để gói tin giữa các container đi qua được bộ lọc mạng của Linux.
- **Đặt SystemdCgroup = true:** để containerd và Kubernetes dùng chung một cách quản lý CPU và RAM. Lệch nhau thì cụm chạy không ổn định.

#### 2.1. Tắt swap

```bash
# cloud
# tắt ngay bây giờ
sudo swapoff -a
# và không bật lại khi khởi động
sudo sed -i '/swap/ s/^/#/' /etc/fstab
sudo rm -f /swap.img
free -h
```

**Cần thấy** dòng Swap toàn số 0:

```plain
Swap:             0B          0B          0B
```

#### 2.2. Bật các thiết lập mạng

```bash
# cloud
# nạp hai module mỗi lần máy khởi động
cat <<'EOF' | sudo tee /etc/modules-load.d/k8s.conf
overlay
br_netfilter
EOF
sudo modprobe overlay && sudo modprobe br_netfilter
# cho gói tin của container đi qua bộ lọc mạng và chuyển tiếp giữa các card
cat <<'EOF' | sudo tee /etc/sysctl.d/k8s.conf
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward = 1
EOF
sudo sysctl --system
```

Màn hình in ra nhiều dòng thiết lập; không cần đọc hết.

#### 2.3. Cài containerd

```bash
# cloud
sudo apt update && sudo apt install -y containerd
# tạo file cấu hình mặc định, rồi sửa đúng một dòng SystemdCgroup
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
sudo systemctl restart containerd
```

#### Kiểm tra trước khi sang bước 3

```bash
# cloud
grep SystemdCgroup /etc/containerd/config.toml
systemctl is-active containerd
```

- [ ] Lệnh đầu ra `SystemdCgroup = true`.
- [ ] Lệnh sau ra `active`.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| `Could not get lock /var/lib/dpkg/lock-frontend` | Ubuntu đang tự cập nhật ngầm. Chờ vài phút rồi chạy lại lệnh `sudo apt …`. |
| `Temporary failure resolving` | Máy chưa ra được Internet. Làm lại phần kiểm tra của bước 1. |

### Bước 3. Nhân bản ra edge1 và edge2

![Hệ thống sau bước 3](anh/buoc-03.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Chỉ có một máy cloud | Có đủ ba máy cloud, edge1, edge2, gọi được nhau bằng tên |

**Bước này làm gì:** chép nguyên máy cloud thành hai máy nữa, rồi sửa những thứ phải khác nhau: tên máy, địa chỉ, mã nhận dạng và khóa SSH.

**Vì sao phải làm:**

- **Nhân bản thay vì cài lại từ đầu:** nhanh hơn, và bảo đảm ba máy có cùng nền.
- **Đổi tên, địa chỉ, mã máy và khóa SSH:** lúc mới nhân bản, ba máy giống hệt nhau. Không đổi thì Kubernetes và mạng sẽ nhầm chúng là một.

#### 3.1. Nhân bản trong VMware

1. Trong cửa sổ cloud gõ `sudo poweroff`, chờ máy tắt hẳn.
2. Trong VMware, bấm chuột phải vào máy cloud, chọn Manage → Clone…, bấm Next.
3. Chọn The current state in the virtual machine, bấm Next.
4. Chọn **Create a full clone**, bấm Next. Full clone là bản sao đầy đủ, không phụ thuộc máy gốc.
5. Đặt tên `edge1`, bấm Finish.
6. Bấm chuột phải vào edge1, chọn Settings, đổi Memory xuống `2048` MB, bấm OK.
7. Làm lại từ bước 2 để có `edge2`.

#### 3.2. Đổi danh tính cho edge1

Để cloud tắt. Chỉ bật edge1, chờ khoảng 1 phút. Lúc này edge1 vẫn mang tên và địa chỉ của cloud, nên vào bằng địa chỉ cũ:

```powershell
# Windows
ssh an@192.168.74.10
```

Dòng nhắc vẫn ghi `an@cloud` là đúng. Gõ `sudo -v`, rồi dán:

```bash
# edge1 (dòng nhắc còn ghi cloud)
TEN=edge1; IP=192.168.74.11
# đổi tên máy
sudo hostnamectl set-hostname $TEN
# tạo mã nhận dạng mới, vì bản sao đang trùng mã với cloud
sudo rm -f /etc/machine-id /var/lib/dbus/machine-id
sudo systemd-machine-id-setup
sudo ln -sf /etc/machine-id /var/lib/dbus/machine-id
# tạo khóa SSH mới
sudo rm -f /etc/ssh/ssh_host_*
sudo ssh-keygen -A
# đổi địa chỉ, rồi khởi động lại để mọi thứ có hiệu lực
sudo sed -i "s#192.168.74.10/24#$IP/24#" /etc/netplan/01-static.yaml
sudo reboot
```

Kết nối bị ngắt là đúng. Chờ khoảng 1 phút rồi vào bằng địa chỉ mới:

```powershell
# Windows
ssh an@192.168.74.11
```

Gõ `yes` khi được hỏi. Dòng nhắc phải là `an@edge1:~$`.

#### 3.3. Đổi danh tính cho edge2

Bật edge2 (cloud vẫn tắt), vào bằng `ssh an@192.168.74.10`, gõ `sudo -v`, rồi dán:

```bash
# edge2 (dòng nhắc còn ghi cloud)
TEN=edge2; IP=192.168.74.12
sudo hostnamectl set-hostname $TEN
sudo rm -f /etc/machine-id /var/lib/dbus/machine-id
sudo systemd-machine-id-setup
sudo ln -sf /etc/machine-id /var/lib/dbus/machine-id
sudo rm -f /etc/ssh/ssh_host_*
sudo ssh-keygen -A
sudo sed -i "s#192.168.74.10/24#$IP/24#" /etc/netplan/01-static.yaml
sudo reboot
```

Chờ khoảng 1 phút, vào lại bằng `ssh an@192.168.74.12`. Sau đó bật máy cloud.

#### Kiểm tra trước khi sang bước 4

Mở ba cửa sổ PowerShell, mỗi cửa sổ vào một máy, rồi chạy khối này trên **cả ba máy**:

```bash
# cloud, edge1 và edge2
hostname; cat /etc/machine-id
for m in cloud edge1 edge2; do ping -c 1 -W 2 $m > /dev/null && echo "goi duoc $m"; done
```

- [ ] Ba máy có ba tên khác nhau và ba mã máy khác nhau.
- [ ] Máy nào cũng in đủ ba dòng `goi duoc cloud`, `goi duoc edge1`, `goi duoc edge2`.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Hai máy trùng mã | Chạy lại ba dòng về machine-id trên edge1 hoặc edge2, rồi `sudo reboot` |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | Windows còn nhớ khóa cũ của địa chỉ đó. Gõ `ssh-keygen -R 192.168.74.11` (thay đúng địa chỉ) rồi vào lại. |
| Không gọi được một máy | Máy đó chưa bật xong, hoặc chưa đổi địa chỉ. Gõ `ip -4 addr show` trên máy đó để xem. |

> Nên lưu lại ở đây. Tắt cả ba máy bằng `sudo poweroff`, rồi trong VMware bấm chuột phải từng máy, chọn Snapshot → Take Snapshot…, đặt cùng tên `nen-xong`. Làm hỏng bước sau thì quay về được mốc này, không phải cài lại từ đầu.

### Bước 4. Kubernetes và Flannel trên cloud

![Hệ thống sau bước 4](anh/buoc-04.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Muốn chạy container phải vào từng máy bật bằng tay | Chỉ cần khai báo “cần 2 pod”, Kubernetes tự chạy, tự canh và tự tạo lại khi pod chết |

**Bước này làm gì:** cài **Kubernetes**, bộ điều khiển của cả cụm. Bộ cài gồm ba chương trình: kubeadm để dựng cụm, kubelet để chạy pod trên máy cloud, và kubectl để bạn ra yêu cầu. **Flannel** cấp mạng cho các pod trên cloud.

**Vì sao phải làm:**

- **Kubernetes:** KubeEdge, EdgeMesh và HPA đều xây trên nó. Không có Kubernetes thì không có gì để mở rộng ra biên.
- **Khóa phiên bản:** để Ubuntu không tự nâng cấp. Hệ thống đã chạy ổn với Kubernetes v1.32 và KubeEdge v1.23.1.
- **Cho phép chạy pod trên cloud:** mặc định máy điều khiển không nhận pod thường. Gỡ hạn chế này thì metrics-server, Prometheus và kho image mới chạy được ở đây.
- **Không cho kube-proxy và Flannel chạy trên nút biên:** hai thành phần này phải gọi thẳng bộ điều khiển, còn nút biên chỉ nói chuyện với cloud qua CloudCore. Ở biên, CNI bridge và EdgeMesh làm thay.

#### 4.1. Cài kubeadm, kubelet, kubectl

```bash
# cloud
sudo apt install -y apt-transport-https ca-certificates curl gpg
# thêm kho phần mềm chính thức của Kubernetes, bản 1.32
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.32/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.32/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
# cài và khóa phiên bản
sudo apt update && sudo apt install -y kubelet kubeadm kubectl
sudo apt-mark hold kubelet kubeadm kubectl
```

**Cần thấy** ở cuối: `kubelet set on hold.` và hai dòng tương tự cho kubeadm, kubectl.

#### 4.2. Dựng cụm

Lệnh này tải image rồi bật bộ điều khiển, mất vài phút. 10.244.0.0/16 là dải địa chỉ dành cho pod trên cloud.

```bash
# cloud
sudo kubeadm init --apiserver-advertise-address=192.168.74.10 --pod-network-cidr=10.244.0.0/16
```

**Cần thấy** dòng `Your Kubernetes control-plane has initialized successfully!`.

> Cuối màn hình có một lệnh `kubeadm join …`. Bỏ qua lệnh đó: đề tài đưa nút biên vào cụm bằng `keadm join` của KubeEdge ở bước 5. Các cảnh báo WARNING về sandbox image cũng vô hại.

#### 4.3. Cho tài khoản an quyền dùng kubectl

```bash
# cloud
# chép chìa khóa vào cụm về thư mục riêng của bạn
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
kubectl get nodes
```

**Cần thấy** một dòng cloud, trạng thái NotReady. Chưa Ready vì chưa có mạng cho pod; mục 4.4 sẽ cài.

#### 4.4. Cài Flannel và phân chia việc giữa cloud và biên

```bash
# cloud
# mạng cho pod trên cloud
kubectl apply -f https://github.com/flannel-io/flannel/releases/latest/download/kube-flannel.yml
# cho phép pod thường chạy trên máy cloud
kubectl taint nodes cloud node-role.kubernetes.io/control-plane:NoSchedule-
# dặn trước: kube-proxy và Flannel chỉ chạy trên máy KHÔNG có nhãn edge
PATCH='{"spec":{"template":{"spec":{"affinity":{"nodeAffinity":{"requiredDuringSchedulingIgnoredDuringExecution":{"nodeSelectorTerms":[{"matchExpressions":[{"key":"node-role.kubernetes.io/edge","operator":"DoesNotExist"}]}]}}}}}}}'
kubectl patch daemonset kube-proxy -n kube-system -p "$PATCH"
kubectl patch daemonset kube-flannel-ds -n kube-flannel -p "$PATCH"
sleep 60
```

#### Kiểm tra trước khi sang bước 5

```bash
# cloud
kubectl get nodes
kubectl get pods -A
```

**Cần thấy** cloud ở trạng thái Ready và 8 pod đều Running:

```text
NAME   STATUS  ROLES          AGE  VERSION
cloud  Ready   control-plane  3m   v1.32.13

NAMESPACE     NAME                           READY  STATUS   RESTARTS  AGE
kube-flannel  kube-flannel-ds-...            1/1    Running  0         60s
kube-system   coredns-...                    1/1    Running  0         3m
kube-system   coredns-...                    1/1    Running  0         3m
kube-system   etcd-cloud                     1/1    Running  0         3m
kube-system   kube-apiserver-cloud           1/1    Running  0         3m
kube-system   kube-controller-manager-cloud  1/1    Running  0         3m
kube-system   kube-proxy-...                 1/1    Running  0         60s
kube-system   kube-scheduler-cloud           1/1    Running  0         3m
```

Tám pod này là bộ não của cụm. etcd giữ sổ ghi trạng thái, apiserver nhận yêu cầu, scheduler chọn máy cho pod, controller-manager giữ số pod đúng như khai báo, coredns tra tên dịch vụ, kube-proxy và Flannel lo mạng trên cloud.

- [ ] cloud là Ready.
- [ ] Mọi pod Running, cột READY đủ 1/1.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| `kubeadm init` báo lỗi có chữ swap | Làm lại mục 2.1 |
| `kubeadm init` báo thiếu CPU (NumCPU) | Tắt máy, vào Settings đặt lại 2 cores |
| `connection to the server … was refused` | Bộ điều khiển chưa lên hẳn, chờ 1 phút. Nếu địa chỉ báo lỗi là localhost:8080 thì làm lại mục 4.3. |
| cloud vẫn NotReady sau vài phút | Gõ `kubectl get pods -n kube-flannel`. Pod Flannel chưa Running thì chờ nó tải xong image. |

### Bước 5. KubeEdge: nối hai nút biên vào cloud

![Hệ thống sau bước 5](anh/buoc-05.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Kubernetes chỉ quản lý được máy cloud | Đứng ở cloud ra lệnh, pod chạy trên edge1 và edge2 |

**Bước này làm gì:** **KubeEdge** kéo dài Kubernetes ra tới nút biên. Nó gồm hai nửa. **CloudCore** chạy trên cloud, đưa lệnh của Kubernetes xuống biên. **EdgeCore** chạy trên mỗi nút biên thay cho kubelet: nhận lệnh, nhờ containerd chạy pod, và lưu lệnh ngay trên máy để dùng khi mất mạng.

**Vì sao phải làm:**

- **KubeEdge thay vì Kubernetes thường:** Kubernetes thường cần cloud gọi thẳng được vào từng nút và kết nối phải ổn định. Nút biên thường nằm sau mạng riêng và hay mất mạng. Với KubeEdge, nút biên tự mở kết nối lên cloud (cổng 10000) và vẫn chạy tiếp khi mất kết nối, như đã đo ở KB6.
- **CNI bridge:** cấp địa chỉ IP cho pod trên nút biên, vì Flannel không chạy ở đây. Mỗi nút một dải riêng để pod không trùng địa chỉ: edge1 dùng 10.88.1.x, edge2 dùng 10.88.2.x.
- **Token:** giống mật khẩu để nút biên được vào cụm, hết hạn sau 24 giờ. Không chép token vào tài liệu hay gửi cho ai.
- **Kiểu khởi động lại Recreate:** CloudCore giữ cố định các cổng 10000, 10002… trên máy cloud. Phải tắt bản cũ trước thì bản mới mới có cổng để chạy.

#### 5.1. Cài CloudCore trên cloud

keadm là trình cài của KubeEdge.

```bash
# cloud
cd ~
# tải keadm và chép vào chỗ gọi được từ mọi thư mục
wget https://github.com/kubeedge/kubeedge/releases/download/v1.23.1/keadm-v1.23.1-linux-amd64.tar.gz
tar -xzf keadm-v1.23.1-linux-amd64.tar.gz
sudo cp keadm-v1.23.1-linux-amd64/keadm/keadm /usr/local/bin/
# cài CloudCore vào cụm; dòng --set bật sẵn dynamicController, thứ EdgeMesh cần ở bước 6
sudo keadm init --advertise-address=192.168.74.10 --kubeedge-version=v1.23.1 --kube-config=/home/an/.kube/config \
  --set cloudCore.modules.dynamicController.enable=true
# dặn CloudCore: khi khởi động lại thì tắt bản cũ trước, bật bản mới sau
kubectl patch deployment cloudcore -n kubeedge -p '{"spec":{"strategy":{"type":"Recreate","rollingUpdate":null}}}'
sleep 30
kubectl get pods -n kubeedge
```

**Cần thấy** dòng `CLOUDCORE started`, và cuối cùng là hai pod Running:

```plain
NAME                          READY   STATUS    RESTARTS   AGE
cloud-iptables-manager-...    1/1     Running   0          45s
cloudcore-...                 1/1     Running   0          40s
```

#### 5.2. Chuẩn bị mạng cho pod trên edge1 và edge2

Chạy khối này trên **cả hai nút biên**, không phải sửa gì. Máy tự lấy số 1 hoặc 2 từ tên của nó.

```bash
# edge1 và edge2
cd ~
SO=$(hostname | tr -dc 0-9); echo "Nut bien so $SO, pod dung dai 10.88.$SO.0/24"
# tải bộ công cụ tạo mạng cho container (CNI)
wget https://github.com/containernetworking/plugins/releases/download/v1.9.1/cni-plugins-linux-amd64-v1.9.1.tgz
sudo mkdir -p /opt/cni/bin /etc/cni/net.d
sudo tar -xzf cni-plugins-linux-amd64-v1.9.1.tgz -C /opt/cni/bin
# khai báo: nối các pod vào một cầu mạng tên cni0, cấp địa chỉ trong dải ở trên
cat <<EOF | sudo tee /etc/cni/net.d/10-containerd-net.conflist
{
  "cniVersion": "1.0.0",
  "name": "containerd-net",
  "plugins": [
    {
      "type": "bridge",
      "bridge": "cni0",
      "isGateway": true,
      "ipMasq": true,
      "promiscMode": true,
      "ipam": {
        "type": "host-local",
        "ranges": [[{"subnet": "10.88.$SO.0/24"}]],
        "routes": [{"dst": "0.0.0.0/0"}]
      }
    },
    { "type": "portmap", "capabilities": {"portMappings": true} }
  ]
}
EOF
# tải keadm cho nút biên
wget https://github.com/kubeedge/kubeedge/releases/download/v1.23.1/keadm-v1.23.1-linux-amd64.tar.gz
tar -xzf keadm-v1.23.1-linux-amd64.tar.gz
sudo cp keadm-v1.23.1-linux-amd64/keadm/keadm /usr/local/bin/
```

**Cần thấy** dòng subnet là `10.88.1.0/24` trên edge1 và `10.88.2.0/24` trên edge2.

#### 5.3. Đưa edge1 và edge2 vào cụm

Làm trên **từng nút biên**. Trước hết lấy token từ cloud. Máy hỏi `yes`, rồi hỏi mật khẩu của máy cloud:

```bash
# edge1 và edge2
TOKEN=$(ssh an@192.168.74.10 'keadm gettoken --kube-config=$HOME/.kube/config')
```

Tiếp theo, **vẫn trong cửa sổ đó**, xin vào cụm. Lệnh tự điền tên máy vào `--edgenode-name`:

```bash
# edge1 và edge2
echo "Token dai ${#TOKEN} ky tu"
sudo keadm join --cloudcore-ipport=192.168.74.10:10000 --token=$TOKEN \
  --edgenode-name=$(hostname) --kubeedge-version=v1.23.1 \
  --remote-runtime-endpoint=unix:///run/containerd/containerd.sock \
  --cgroupdriver=systemd
systemctl is-active edgecore
```

**Cần thấy** token dài hơn 100 ký tự, dòng `KubeEdge edgecore is running`, và cuối cùng là `active`.

#### 5.4. Thử ra lệnh từ cloud xuống biên

Tạo hai pod nginx (một máy chủ web nhỏ) và yêu cầu chỉ chạy trên nút biên:

```bash
# cloud
kubectl get nodes
kubectl create deployment nginx-test --image=nginx:alpine --replicas=2
# nodeSelector = chỉ chọn máy có nhãn edge
kubectl patch deployment nginx-test -p '{"spec":{"template":{"spec":{"nodeSelector":{"node-role.kubernetes.io/edge":""}}}}}'
sleep 60
kubectl get pods -o wide
```

#### Kiểm tra trước khi sang bước 6

**Cần thấy** ba máy Ready, và mỗi nút biên nhận một pod:

```plain
NAME    STATUS   ROLES           AGE   VERSION
cloud   Ready    control-plane   30m   v1.32.13
edge1   Ready    agent,edge      5m    v1.32.10-kubeedge-v1.23.1
edge2   Ready    agent,edge      2m    v1.32.10-kubeedge-v1.23.1

NAME             READY   STATUS    RESTARTS   AGE   IP          NODE
nginx-test-...   1/1     Running   0          60s   10.88.1.2   edge1
nginx-test-...   1/1     Running   0          60s   10.88.2.2   edge2
```

- [ ] Đủ ba máy Ready; edge1 và edge2 có vai trò `agent,edge`.
- [ ] Một pod nginx-test nằm trên edge1, một pod nằm trên edge2.

Nếu gõ `kubectl get pods -A`, bạn sẽ thấy thêm một pod edge-eclipse-mosquitto trên mỗi nút biên. KubeEdge tự thêm chúng; cứ để nguyên.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Token dài 0 ký tự | Lệnh lấy token chưa chạy được, thường do sai mật khẩu của cloud. Chạy lại lệnh `TOKEN=…`. |
| `keadm join` báo máy đã có cấu hình cũ hoặc edgecore đang chạy | Lần trước join dở dang. Gõ `sudo keadm reset edge`, đồng ý, rồi làm lại mục 5.2 và 5.3. |
| Nút biên NotReady | Trên nút đó: `sudo systemctl restart edgecore`, chờ 1 phút |
| Pod kẹt ở ContainerCreating quá 5 phút | Trên cloud: `kubectl describe pod TEN_POD`, đọc phần Events. Thường là đang tải image chậm. |

> Nên chụp snapshot tên `cum-xong` cho cả ba máy (tắt máy trước khi chụp).

### Bước 6. EdgeMesh: cân bằng tải

![Hệ thống sau bước 6](anh/buoc-06.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Pod trên edge1 và pod trên edge2 không gọi được nhau | Gọi một địa chỉ duy nhất, lượt gọi tự chia đều cho pod ở cả hai nút |

**Bước này làm gì:** cài **EdgeMesh**, đặt một chương trình edgemesh-agent trên mỗi máy. Agent biết mỗi dịch vụ đang có những pod nào, chọn một pod cho từng request, và chuyển request sang nút kia qua một đường hầm khi pod nằm ở đó.

**Vì sao phải làm:**

- **EdgeMesh:** đây là phần cân bằng tải của đề tài. Ở Kubernetes thường, kube-proxy làm việc này, nhưng kube-proxy không chạy trên nút biên. Hai nút biên lại có hai mạng pod tách rời, nên cần đường hầm để nối.
- **Cloud làm trạm trung chuyển (relay):** hai nút biên tìm thấy nhau nhờ hỏi một máy mà cả hai đều biết địa chỉ.
- **MetaServer:** giữ bản sao danh sách dịch vụ ngay trên nút biên (cổng 10550), để EdgeMesh đọc mà không phải gọi về cloud. Nhờ vậy khi mất mạng vẫn chia tải được.
- **DynamicController:** phần của CloudCore gửi danh sách dịch vụ đó xuống biên. Đã bật sẵn khi cài CloudCore ở mục 5.1.
- **DNS 169.254.96.16:** để pod trên nút biên gọi được dịch vụ bằng tên.
- **Khóa PSK:** mật khẩu chung, để chỉ các agent của hệ thống này nói chuyện được với nhau.

#### 6.1. Trên cloud: chuẩn bị cho EdgeMesh

```bash
# cloud
# dặn EdgeMesh bỏ qua dịch vụ của chính bộ điều khiển Kubernetes
kubectl label services kubernetes service.edgemesh.kubeedge.io/service-proxy-name=""
# kiểm tra dynamicController đã bật chưa
kubectl get cm cloudcore -n kubeedge -o jsonpath='{.data.cloudcore\.yaml}' | grep -A1 dynamicController
```

**Cần thấy** `service/kubernetes labeled`, rồi `enable: true` ngay dưới dòng dynamicController. Nếu đúng thì sang mục 6.2.

Nếu ra `enable: false`, tức là CloudCore đã được cài mà thiếu dòng `--set` ở mục 5.1, thì bật bằng khối sau rồi kiểm tra lại:

```bash
# cloud, chỉ chạy khi ở trên ra enable: false
kubectl get cm cloudcore -n kubeedge -o jsonpath='{.data.cloudcore\.yaml}' | sed '/dynamicController:/{n;s/enable: false/enable: true/}' > ~/cloudcore.yaml
kubectl create cm cloudcore -n kubeedge --from-file=cloudcore.yaml=$HOME/cloudcore.yaml --dry-run=client -o yaml | kubectl apply -f -
kubectl rollout restart deployment cloudcore -n kubeedge
sleep 40
kubectl get pods -n kubeedge
```

#### 6.2. Trên edge1 và edge2: bật MetaServer và đặt DNS

Khối này sửa file cấu hình của EdgeCore bằng một đoạn Python ngắn, để không phải sửa tay:

```bash
# edge1 và edge2
# giữ một bản sao trước khi sửa
sudo cp /etc/kubeedge/config/edgecore.yaml /etc/kubeedge/config/edgecore.yaml.bak
sudo apt install -y python3-yaml
sudo python3 - <<'EOF'
import yaml
p='/etc/kubeedge/config/edgecore.yaml'
c=yaml.safe_load(open(p))
# bật MetaServer
c['modules']['metaManager']['metaServer']['enable']=True
# pod trên nút này sẽ hỏi tên dịch vụ ở địa chỉ DNS của EdgeMesh
k=c['modules']['edged']['tailoredKubeletConfig']
k['clusterDNS']=['169.254.96.16']
k['clusterDomain']='cluster.local'
yaml.safe_dump(c, open(p,'w'), default_flow_style=False)
print('Da sua xong edgecore.yaml')
EOF
sudo systemctl restart edgecore
sleep 30
# hỏi MetaServer ngay trên máy này: đang có những dịch vụ nào?
curl -s 127.0.0.1:10550/api/v1/services | grep '"name"'
```

**Cần thấy** trên cả hai nút biên đều có ba tên `kubernetes`, `kube-dns` và `cloudcore`. Các dòng thụt vào sâu hơn là tên cổng của từng dịch vụ.

```plain
        "name": "kubernetes",
            "name": "https",
        "name": "kube-dns",
            "name": "dns",
            "name": "dns-tcp",
            "name": "metrics",
        "name": "cloudcore",
            "name": "cloudhub",
```

#### 6.3. Trên cloud: cài EdgeMesh

Helm là trình cài phần mềm cho Kubernetes, giống như kho ứng dụng.

```bash
# cloud
sudo snap install helm --classic
# tạo khóa PSK ngẫu nhiên và cất vào file, bước 9 sẽ dùng lại
PSK=$(openssl rand -base64 32)
echo $PSK > ~/edgemesh-psk.txt
# cài EdgeMesh, chọn máy cloud làm trạm trung chuyển
helm install edgemesh --namespace kubeedge \
  --set agent.psk=$PSK \
  --set 'agent.relayNodes[0].nodeName=cloud,agent.relayNodes[0].advertiseAddress={192.168.74.10}' \
  https://raw.githubusercontent.com/kubeedge/edgemesh/main/build/helm/edgemesh.tgz
sleep 90
kubectl get pods -n kubeedge -o wide | grep edgemesh
```

**Cần thấy** ba agent Running, mỗi máy một agent. Vài dòng giới thiệu bằng tiếng Anh hoặc tiếng Trung in ra trước đó thì bỏ qua.

```plain
edgemesh-agent-6wk7t   1/1   Running   0   90s   192.168.74.11   edge1
edgemesh-agent-q7xdw   1/1   Running   0   90s   192.168.74.10   cloud
edgemesh-agent-whrzj   1/1   Running   0   90s   192.168.74.12   edge2
```

#### 6.4. Trên cloud: chạy dịch vụ thử whoami

whoami là một dịch vụ rất nhỏ: ai gọi tới thì nó trả về tên của chính pod đang trả lời. Nhờ vậy nhìn thấy được request rơi vào pod nào.

```bash
# cloud
# dọn hai pod thử của bước 5
kubectl delete deployment nginx-test
cat <<'EOF' > ~/whoami.yaml
apiVersion: apps/v1
kind: Deployment                 # tờ khai: cần chạy mấy pod, từ image nào
metadata:
  name: whoami
spec:
  replicas: 2                    # chạy 2 bản sao
  selector:
    matchLabels:
      app: whoami
  template:
    metadata:
      labels:
        app: whoami              # nhãn để Service bên dưới tìm ra pod
    spec:
      nodeSelector:
        node-role.kubernetes.io/edge: ""   # chỉ chạy trên nút biên
      containers:
      - name: whoami
        image: traefik/whoami
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service                    # một địa chỉ chung cho cả 2 pod
metadata:
  name: whoami
spec:
  selector:
    app: whoami                  # đứng trước mọi pod có nhãn này
  ports:
  - name: http-0                 # tên cổng, đặt theo mẫu của EdgeMesh
    port: 80
    targetPort: 80
EOF
kubectl apply -f ~/whoami.yaml
sleep 40
kubectl get pods -o wide
kubectl get svc whoami
```

**Cần thấy** một pod whoami trên edge1, một pod trên edge2, và Service whoami có một địa chỉ ở cột CLUSTER-IP.

#### Kiểm tra trước khi sang bước 7

Trên edge1, gọi dịch vụ 10 lần. Lệnh đầu hỏi địa chỉ của Service, lệnh cuối gọi địa chỉ đó 10 lần:

```bash
# edge1
CIP=$(curl -s 127.0.0.1:10550/api/v1/namespaces/default/services/whoami | grep -oP '"clusterIP": "\K[^"]+')
echo $CIP
for i in $(seq 1 10); do curl -s --max-time 3 http://$CIP | grep Hostname; done
```

**Cần thấy** 10 dòng, xen kẽ hai tên pod khác nhau. Đây là kết quả thật của đề tài:

```plain
10.98.14.225
Hostname: whoami-657c67f5fd-kthbp
Hostname: whoami-657c67f5fd-2w8dd
Hostname: whoami-657c67f5fd-kthbp
Hostname: whoami-657c67f5fd-2w8dd
Hostname: whoami-657c67f5fd-kthbp
Hostname: whoami-657c67f5fd-2w8dd
Hostname: whoami-657c67f5fd-kthbp
Hostname: whoami-657c67f5fd-2w8dd
Hostname: whoami-657c67f5fd-kthbp
Hostname: whoami-657c67f5fd-2w8dd
```

Pod đuôi 2w8dd nằm trên edge1, pod đuôi kthbp nằm trên edge2. Bạn chỉ gọi một địa chỉ từ edge1, nhưng một nửa số lượt gọi được chuyển sang edge2: **cân bằng tải đã hoạt động**.

- [ ] Có đủ 10 dòng Hostname.
- [ ] Hai tên pod xen kẽ nhau, mỗi tên 5 lần.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Mục 6.2 không in ra tên dịch vụ nào | Xem lại mục 6.1 đã ra `enable: true` chưa. Nếu rồi, gõ `kubectl get pods -n kubeedge` trên cloud: phải có đúng một pod cloudcore đang Running. Sau đó chạy `sudo systemctl restart edgecore` trên nút biên, chờ 30 giây rồi hỏi lại. |
| Có hai pod cloudcore, một pod kẹt Pending | Bản cũ còn giữ cổng nên bản mới không chạy được. Chạy lại lệnh `kubectl patch deployment cloudcore …` ở mục 5.1. |
| `helm install` báo tên đã được dùng | Lần trước cài dở. Gõ `helm uninstall edgemesh -n kubeedge` rồi cài lại. |
| 10 dòng đều cùng một tên | Chỉ một pod whoami sẵn sàng. Trên cloud gõ `kubectl get pods -o wide` để xem pod còn lại vướng gì. |
| Hai tên khác nhau nhưng cả hai pod nằm cùng một nút | Trên cloud xóa một pod bằng `kubectl delete pod TEN_POD`. Pod thay thế thường được xếp sang nút kia. |
| Không in dòng nào sau địa chỉ | Agent chưa sẵn sàng. Xem lại ba agent ở mục 6.3 đã 1/1 chưa. |

### Bước 7. Đường hầm số liệu và metrics-server

![Hệ thống sau bước 7](anh/buoc-07.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Cloud ra lệnh được cho nút biên nhưng không biết pod ở đó đang bận hay rảnh | Đứng ở cloud đọc được log và mức dùng CPU, RAM của từng pod ở biên |

**Bước này làm gì:** mở **EdgeStream**, một đường hầm do nút biên chủ động mở lên cloud (cổng 10004), rồi cài **metrics-server** trên cloud. metrics-server đi qua đường hầm đó, cứ 15 giây hỏi mức dùng CPU, RAM của mọi pod một lần.

**Vì sao phải làm:**

- **EdgeStream:** cloud không gọi thẳng xuống nút biên được. Không có đường hầm thì `kubectl logs` báo lỗi và HPA không có số liệu để tính.
- **metrics-server:** HPA không tự đo CPU, nó chỉ đọc số do metrics-server cung cấp.
- **Cho metrics-server chạy trên cloud và dùng thẳng mạng của máy cloud:** để câu hỏi đi ra từ chính máy cloud và được dẫn vào đường hầm.
- **Đổi sang cổng 4443:** cổng mặc định 10250 đã bị kubelet của máy cloud dùng.
- **Bỏ kiểm tra chứng chỉ của nút biên** (`--kubelet-insecure-tls`): chấp nhận được trong phòng lab, không nên dùng cho hệ thống thật.

#### 7.1. Trên edge1 và edge2: bật đường hầm

```bash
# edge1 và edge2
sudo python3 - <<'EOF'
import yaml
p='/etc/kubeedge/config/edgecore.yaml'
c=yaml.safe_load(open(p))
# bật EdgeStream, cho nó nối tới cổng 10004 của cloud
c['modules']['edgeStream']['enable']=True
c['modules']['edgeStream']['server']='192.168.74.10:10004'
yaml.safe_dump(c, open(p,'w'), default_flow_style=False)
print('edgeStream:', c['modules']['edgeStream']['enable'], c['modules']['edgeStream']['server'])
EOF
sudo systemctl restart edgecore
```

**Cần thấy** `edgeStream: True 192.168.74.10:10004` trên cả hai nút biên.

#### 7.2. Trên cloud: thử đọc log của pod ở biên

```bash
# cloud
sleep 30
kubectl logs -l app=whoami --tail=2 --prefix
```

**Cần thấy** log của cả hai pod whoami, mỗi dòng có tên pod ở đầu. Log chạy từ nút biên lên tới cloud nghĩa là đường hầm đã thông.

#### 7.3. Trên cloud: cài metrics-server

```bash
# cloud
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
# bản vá: dùng mạng của máy cloud, chỉ chạy trên cloud, đổi sang cổng 4443
cat <<'EOF' > ~/ms-patch.json
[
 {"op":"add","path":"/spec/template/spec/hostNetwork","value":true},
 {"op":"add","path":"/spec/template/spec/nodeSelector","value":{"kubernetes.io/hostname":"cloud"}},
 {"op":"add","path":"/spec/template/spec/containers/0/ports/0/containerPort","value":4443},
 {"op":"add","path":"/spec/template/spec/containers/0/args","value":[
   "--cert-dir=/tmp","--secure-port=4443",
   "--kubelet-preferred-address-types=InternalIP,ExternalIP,Hostname",
   "--kubelet-use-node-status-port","--metric-resolution=15s",
   "--kubelet-insecure-tls"]}
]
EOF
kubectl patch deployment metrics-server -n kube-system --type=json --patch-file ~/ms-patch.json
sleep 90
```

#### Kiểm tra trước khi sang bước 8

```bash
# cloud
kubectl top nodes
kubectl top pods
```

**Cần thấy** mức dùng CPU, RAM của cả ba máy và của hai pod whoami:

```plain
NAME    CPU(cores)   CPU(%)   MEMORY(bytes)   MEMORY(%)
cloud   203m         10%      972Mi           25%
edge1   37m          1%       504Mi           27%
edge2   32m          1%       540Mi           29%

NAME                      CPU(cores)   MEMORY(bytes)
whoami-657c67f5fd-2w8dd   0m           1Mi
whoami-657c67f5fd-kthbp   0m           1Mi
```

Chữ m là phần nghìn của một nhân CPU: 1000m là một nhân, 203m là khoảng một phần năm nhân.

- [ ] `kubectl top nodes` có số của cả ba máy.
- [ ] `kubectl top pods` có số của pod nằm trên nút biên.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| `kubectl logs` báo connection refused ở cổng 10350 | Đường hầm chưa bật. Làm lại mục 7.1 trên nút biên có pod đó. |
| `Metrics API not available` | metrics-server chưa sẵn sàng. Chờ thêm 1 phút, rồi xem `kubectl get pods -n kube-system -l k8s-app=metrics-server`. |
| Chỉ có số của cloud | Đường hầm của nút biên chưa thông. Xem lại mục 7.2. |

### Bước 8. php-apache và HPA: tự co giãn

![Hệ thống sau bước 8](anh/buoc-08.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Đông khách thì dịch vụ chậm, muốn thêm pod phải tự gõ lệnh | CPU cao thì tự thêm pod, tối đa 4; hết khách thì tự về 1 |

**Bước này làm gì:** chạy **php-apache**, một dịch vụ mẫu mà mỗi request bắt CPU tính toán nặng rồi trả về chữ OK!. Sau đó bật **HPA** (Horizontal Pod Autoscaler), bộ co giãn có sẵn trong Kubernetes. Cứ 15 giây, HPA xem CPU trung bình của các pod rồi tính số pod cần chạy.

**Vì sao phải làm:**

- **HPA:** đây là phần tự động co giãn của đề tài. Số pod cố định thì lúc đông khách bị chậm, lúc vắng lại phí tài nguyên.
- **php-apache:** CPU tăng rõ theo số request, nên dễ tạo ra tình huống quá tải để xem HPA phản ứng.
- **Mỗi pod xin 200m CPU, giới hạn 500m:** HPA tính phần trăm trên mức xin. Pod dùng hết giới hạn được tính là 250%, vượt xa mục tiêu 50% nên HPA thêm pod.
- **Tối đa 4 pod:** hai nút biên có tổng 4 CPU ảo. Nhiều pod hơn sẽ lấn vào phần CPU của gateway trên edge1.
- **Chờ 60 giây mới giảm pod:** mặc định là 300 giây; rút ngắn để đo nhanh hơn.

HPA tính theo công thức: số pod cần = số pod hiện có × CPU đo được ÷ CPU mục tiêu, rồi làm tròn lên. Ví dụ 1 pod đang ở 71%, mục tiêu 50%: 1 × 71 ÷ 50 = 1,42, làm tròn lên thành 2 pod.

#### 8.1. Tạo dịch vụ và bật HPA

```bash
# cloud
cat <<'EOF' > ~/hpa-demo.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: php-apache
spec:
  replicas: 1                    # lúc đầu chạy 1 pod
  selector:
    matchLabels:
      app: php-apache
  template:
    metadata:
      labels:
        app: php-apache
    spec:
      nodeSelector:
        node-role.kubernetes.io/edge: ""   # chỉ chạy trên nút biên
      containers:
      - name: php-apache
        image: registry.k8s.io/hpa-example
        ports:
        - containerPort: 80
        resources:
          requests:
            cpu: 200m            # mức CPU xin giữ chỗ; HPA tính % trên số này
          limits:
            cpu: 500m            # tối đa nửa nhân CPU mỗi pod
---
apiVersion: v1
kind: Service                    # địa chỉ chung cho mọi pod php-apache
metadata:
  name: php-apache
spec:
  selector:
    app: php-apache
  ports:
  - name: http-0
    port: 80
    targetPort: 80
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler    # bộ tự co giãn
metadata:
  name: php-apache
spec:
  scaleTargetRef:                # co giãn Deployment nào
    apiVersion: apps/v1
    kind: Deployment
    name: php-apache
  minReplicas: 1                 # ít nhất 1 pod
  maxReplicas: 4                 # nhiều nhất 4 pod
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50   # giữ CPU trung bình quanh 50%
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 60   # hết tải 60 giây mới bớt pod
EOF
kubectl apply -f ~/hpa-demo.yaml
sleep 60
kubectl get hpa php-apache
```

**Cần thấy** cột TARGETS ghi `cpu: 0%/50%`, tức là đang dùng 0% so với mục tiêu 50%:

```text
NAME        REFERENCE              TARGETS      MINPODS  MAXPODS  REPLICAS
php-apache  Deployment/php-apache  cpu: 0%/50%  1        4        1
```

Trong phút đầu cột này có thể ghi `<unknown>` vì chưa đo được lần nào. Chờ thêm rồi xem lại.

#### 8.2. Tạo tải để xem HPA phản ứng

Mở hai cửa sổ cạnh nhau. Cửa sổ cloud để xem, tự làm mới mỗi 5 giây:

```bash
# cloud
watch -n 5 'kubectl get hpa php-apache; echo; kubectl get pods -l app=php-apache -o wide'
```

Cửa sổ edge1 để tạo tải, gọi dịch vụ liên tục không nghỉ:

```bash
# edge1
CIP=$(curl -s 127.0.0.1:10550/api/v1/namespaces/default/services/php-apache | grep -oP '"clusterIP": "\K[^"]+')
echo $CIP
while true; do curl -s --max-time 5 http://$CIP > /dev/null; done
```

**Cần thấy** trong vòng 1–2 phút, CPU vượt 50% và số pod tăng dần, nằm trên cả hai nút biên. Đây là kết quả thật của đề tài khi đã lên đủ 4 pod, mỗi nút 2 pod (đã lược bớt vài cột):

```text
NAME        REFERENCE              TARGETS       MINPODS  MAXPODS  REPLICAS
php-apache  Deployment/php-apache  cpu: 86%/50%  1        4        4

NAME                         READY  STATUS   AGE   IP         NODE
php-apache-7cd7b6858d-9sm6x  1/1    Running  67s   10.88.1.5  edge1
php-apache-7cd7b6858d-drnph  1/1    Running  6m8s  10.88.1.4  edge1
php-apache-7cd7b6858d-mvlhq  1/1    Running  82s   10.88.2.5  edge2
php-apache-7cd7b6858d-tzv42  1/1    Running  67s   10.88.2.6  edge2
```

Dừng tải bằng Ctrl + C ở cửa sổ edge1. Chờ 1–2 phút, số pod tự về 1. Bấm Ctrl + C ở cửa sổ cloud để thoát.

#### Kiểm tra trước khi sang bước 9

- [ ] Lúc nghỉ: `cpu: 0%/50%` và 1 pod.
- [ ] Lúc có tải: số pod tăng, có pod trên cả edge1 và edge2.
- [ ] Dừng tải: số pod tự về 1.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| TARGETS ghi `<unknown>` quá 2 phút | Gõ `kubectl top pods`. Không có số thì quay lại bước 7. |
| CPU tăng nhưng số pod không tăng | HPA còn đang chờ chu kỳ sau. Xem lý do bằng `kubectl describe hpa php-apache`, đọc phần Events. |
| CPU không vượt được 50% | Chạy thêm vòng lặp tạo tải đó trên edge2 |

> Đến đây hai phần chính của đề tài, cân bằng tải và tự co giãn, đã chạy. Nên chụp snapshot tên `co-gian-xong`.

### Bước 9. EdgeMesh Gateway: cửa vào từ bên ngoài

![Hệ thống sau bước 9](anh/buoc-09.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Chỉ gọi được dịch vụ khi đứng trong máy ảo | Mở trình duyệt trên Windows, vào 192.168.74.11:23333 là gọi được dịch vụ |

**Bước này làm gì:** cài **EdgeMesh Gateway**, mở cổng 23333 trên edge1 và chuyển mọi request vào dịch vụ php-apache. Từ đó EdgeMesh chia tiếp cho các pod trên cả hai nút biên.

**Vì sao phải làm:**

- **Gateway:** địa chỉ của Service chỉ dùng được bên trong cụm. Người dùng bên ngoài cần một địa chỉ thật để gọi.
- **Đặt trên edge1, không đặt trên cloud:** đúng tinh thần điện toán biên, khách được phục vụ ngay tại biên, và khi mất cloud thì cửa vào vẫn mở.
- **Hai khai báo:** Gateway nói mở cổng nào, VirtualService nói chuyển vào dịch vụ nào.
- **Khởi động lại pod gateway ở cuối:** để nó đọc đủ cả hai khai báo. Bỏ qua việc này thì cổng 23333 có thể chưa mở.

#### 9.1. Cài gateway trên edge1

```bash
# cloud
# lấy lại khóa PSK đã cất ở bước 6
PSK=$(cat ~/edgemesh-psk.txt)
helm install edgemesh-gateway --namespace kubeedge \
  --set nodeName=edge1 \
  --set psk=$PSK \
  --set 'relayNodes[0].nodeName=cloud,relayNodes[0].advertiseAddress={192.168.74.10}' \
  https://raw.githubusercontent.com/kubeedge/edgemesh/main/build/helm/edgemesh-gateway.tgz
```

#### 9.2. Khai báo cổng và nơi chuyển tới

```bash
# cloud
cat <<'EOF' > ~/gateway.yaml
apiVersion: networking.istio.io/v1alpha3
kind: Gateway                    # mở cổng nào
metadata:
  name: edgemesh-gateway
spec:
  selector:
    kubeedge: edgemesh-gateway
  servers:
  - hosts:
    - '*'                        # nhận mọi tên miền, mọi địa chỉ
    port:
      name: http-0
      number: 23333              # cổng mở ra bên ngoài
      protocol: HTTP
---
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService             # chuyển vào dịch vụ nào
metadata:
  name: php-apache-vs
spec:
  gateways:
  - edgemesh-gateway
  hosts:
  - '*'
  http:
  - match:
    - uri:
        prefix: /                # mọi đường dẫn
    route:
    - destination:
        host: php-apache         # tới Service php-apache
        port:
          number: 80
EOF
kubectl apply -f ~/gateway.yaml
sleep 30
# cho pod gateway khởi động lại để đọc đủ cấu hình
kubectl delete pod -n kubeedge -l kubeedge=edgemesh-gateway
sleep 30
kubectl get pods -n kubeedge -o wide | grep gateway
```

**Cần thấy** một pod edgemesh-gateway Running trên edge1.

#### Kiểm tra trước khi sang bước 10

```bash
# edge1
sudo ss -lntp | grep 23333
```

- [ ] Lệnh trên in ra ít nhất một dòng có chữ LISTEN, tức là cổng đang mở.
- [ ] Trên Windows, mở trình duyệt vào `http://192.168.74.11:23333`, thấy chữ OK!.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Trình duyệt báo ERR\_CONNECTION\_REFUSED | Pod gateway chưa đọc đủ cấu hình. Chạy lại lệnh `kubectl delete pod -n kubeedge -l kubeedge=edgemesh-gateway`, chờ 30 giây. |
| `kubectl apply` báo không biết loại Gateway | EdgeMesh ở bước 6 chưa cài xong. Gõ `kubectl get crd \| grep istio`, phải ra ba dòng gateways, virtualservices, destinationrules. |
| Trình duyệt quay mãi không ra | Kiểm tra pod php-apache còn Running không: `kubectl get pods -o wide` |

### Bước 10. JMeter: người dùng giả lập

![Hệ thống sau bước 10](anh/buoc-10.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Chỉ có mình bạn bấm thử bằng trình duyệt | Có 10 người dùng giả lập gọi liên tục trong 5 phút, ghi lại từng request mất bao lâu và có lỗi không |

**Bước này làm gì:** cài **JMeter** trên Windows. JMeter gửi rất nhiều request cùng lúc và ghi lại kết quả của từng request.

**Vì sao phải làm:**

- **JMeter:** mọi kịch bản phải chịu cùng một lượng khách thì so sánh mới công bằng. Bấm tay bằng trình duyệt không làm được việc này.
- **Cài trên Windows, ngoài ba máy ảo:** giống khách thật ở bên ngoài, và không chiếm phần CPU đã cấp cho nút biên.
- **Java:** JMeter viết bằng Java nên cần Java để chạy.
- **Tắt keep-alive trong kịch bản:** mỗi request mở kết nối mới, giống nhiều người khác nhau. Nếu giữ kết nối, tải bám mãi vào pod cũ và pod mới không được dùng.

#### 10.1. Cài Java

```powershell
# Windows
winget install EclipseAdoptium.Temurin.21.JDK
```

Nếu máy hỏi đồng ý điều khoản thì gõ `Y`; nếu hiện hộp hỏi quyền thì chọn Yes. Xong thì **đóng PowerShell rồi mở lại**, gõ `java -version`. Cần thấy dòng có số 21.

#### 10.2. Tải JMeter

```powershell
# Windows
mkdir C:\jmeter\ket-qua -Force
cd C:\jmeter
curl.exe -L -o jmeter.zip https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.6.3.zip
tar -xf jmeter.zip
dir C:\jmeter\apache-jmeter-5.6.3\bin\jmeter.bat
```

**Cần thấy** một dòng có tên jmeter.bat.

#### 10.3. Tạo file kịch bản

Kịch bản này bảo JMeter: tạo một nhóm người dùng, mỗi người gọi `http://192.168.74.11:23333/` liên tục, không giữ kết nối, và kiểm tra câu trả lời có chữ OK!. Số người và thời gian chạy sẽ truyền vào lúc chạy. Dán cả khối:

```powershell
# Windows
@'
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">
  <hashTree>
    <TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="Do tai php-apache qua EdgeMesh Gateway">
      <stringProp name="TestPlan.comments">Tham so (truyen bang -J khi chay dong lenh): threads, rampup, duration, host, port</stringProp>
      <elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
        <collectionProp name="Arguments.arguments"/>
      </elementProp>
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
      <boolProp name="TestPlan.tearDown_on_shutdown">true</boolProp>
    </TestPlan>
    <hashTree>
      <ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="Nguoi dung ao">
        <stringProp name="ThreadGroup.num_threads">${__P(threads,10)}</stringProp>
        <stringProp name="ThreadGroup.ramp_time">${__P(rampup,30)}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller">
          <stringProp name="LoopController.loops">-1</stringProp>
          <boolProp name="LoopController.continue_forever">false</boolProp>
        </elementProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${__P(duration,300)}</stringProp>
        <stringProp name="ThreadGroup.delay">0</stringProp>
      </ThreadGroup>
      <hashTree>
        <HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="GET php-apache">
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables">
            <collectionProp name="Arguments.arguments"/>
          </elementProp>
          <stringProp name="HTTPSampler.domain">${__P(host,192.168.74.11)}</stringProp>
          <stringProp name="HTTPSampler.port">${__P(port,23333)}</stringProp>
          <stringProp name="HTTPSampler.protocol">http</stringProp>
          <stringProp name="HTTPSampler.path">/</stringProp>
          <stringProp name="HTTPSampler.method">GET</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <boolProp name="HTTPSampler.auto_redirects">false</boolProp>
          <boolProp name="HTTPSampler.use_keepalive">false</boolProp>
          <boolProp name="HTTPSampler.DO_MULTIPART_POST">false</boolProp>
          <stringProp name="HTTPSampler.connect_timeout">5000</stringProp>
          <stringProp name="HTTPSampler.response_timeout">10000</stringProp>
        </HTTPSamplerProxy>
        <hashTree>
          <ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Kiem tra tra ve OK">
            <collectionProp name="Asserion.test_strings">
              <stringProp name="2502">OK!</stringProp>
            </collectionProp>
            <stringProp name="Assertion.custom_message"></stringProp>
            <stringProp name="Assertion.test_field">Assertion.response_data</stringProp>
            <boolProp name="Assertion.assume_success">false</boolProp>
            <intProp name="Assertion.test_type">16</intProp>
          </ResponseAssertion>
          <hashTree/>
        </hashTree>
      </hashTree>
    </hashTree>
  </hashTree>
</jmeterTestPlan>
'@ | Set-Content -Encoding ascii C:\jmeter\kb-test.jmx
(Get-Content C:\jmeter\kb-test.jmx).Count
```

**Cần thấy** số `59`, là số dòng của file.

#### 10.4. Chạy thử

Một người dùng, trong 20 giây:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=1 -Jrampup=1 -Jduration=20 -l C:\jmeter\ket-qua\chay-thu.jtl
```

Ý nghĩa: `-n` chạy không mở cửa sổ, `-t` file kịch bản, `-Jthreads` số người dùng, `-Jrampup` số giây để tăng dần tới đủ người, `-Jduration` số giây chạy, `-l` file ghi kết quả.

**Cần thấy** dòng summary cuối cùng có `Err: 0 (0.00%)`. Cách đọc dòng này:

```text
summary = 114 in 00:00:20 = .../s Avg: ... Min: ... Max: ... Err: 0 (0.00%)
```

| Phần | Nghĩa |
| --- | --- |
| `114 in 00:00:20` | 114 request trong 20 giây |
| `.../s` | Số request phục vụ được mỗi giây, gọi là thông lượng. Càng cao càng tốt. |
| `Avg`, `Min`, `Max` | Thời gian phản hồi trung bình, nhanh nhất, chậm nhất, tính bằng mili giây. Càng thấp càng tốt. |
| `Err` | Số request lỗi và tỷ lệ lỗi |

#### Kiểm tra trước khi sang bước 11

- [ ] `java -version` ra số 21.
- [ ] Lần chạy thử kết thúc bằng `... end of run`, không có lỗi.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| `java` is not recognized | Chưa đóng và mở lại PowerShell sau khi cài Java |
| `kb-test.jmx doesn't exist` | File chưa nằm đúng chỗ. Gõ `dir C:\jmeter` để xem, rồi làm lại mục 10.3. |
| Số dòng không phải 59 | Dán bị thiếu. Làm lại mục 10.3, chờ dán hết rồi mới bấm Enter. |
| Mọi request đều lỗi | Mở `http://192.168.74.11:23333` bằng trình duyệt. Không ra OK! thì quay lại bước 9. |

### Bước 11. Prometheus và Grafana: giám sát

![Hệ thống sau bước 11](anh/buoc-11.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Chỉ xem được số liệu ngay lúc gõ lệnh | Xem lại được CPU, RAM, số pod theo thời gian, dạng biểu đồ |

**Bước này làm gì:** cài **Prometheus**, chương trình cứ 15 giây đi thu số liệu của hệ thống và lưu lại, và **Grafana**, trang web vẽ biểu đồ từ số liệu đó. Đi kèm có node-exporter chạy trên cả ba máy để báo CPU, RAM của từng máy, và kube-state-metrics báo số pod.

**Vì sao phải làm:**

- **Prometheus:** `kubectl top` chỉ cho xem lúc này. Cần lịch sử thì mới thấy số pod và CPU thay đổi ra sao trong suốt lần đo.
- **Grafana:** lấy hình cho báo cáo và để trình diễn trước hội đồng.
- **Đặt trên cloud, trừ node-exporter:** Prometheus khá nặng, còn mỗi nút biên chỉ có 2 GB RAM. Vì vậy cloud cần 5 GB.
- **Mở cổng số liệu của bộ điều khiển:** mặc định các thành phần này chỉ cho chính máy cloud đọc, pod Prometheus không gọi tới được.

#### 11.1. Mở cổng số liệu của bộ điều khiển

```bash
# cloud
# kube-proxy: cho phép đọc số liệu ở cổng 10249
kubectl get cm kube-proxy -n kube-system -o yaml | sed 's/metricsBindAddress: ""/metricsBindAddress: 0.0.0.0:10249/' | kubectl apply -f -
kubectl rollout restart ds kube-proxy -n kube-system
# controller-manager, scheduler, etcd: đổi 127.0.0.1 (chỉ máy này) thành 0.0.0.0 (mọi nơi)
sudo sed -i 's/--bind-address=127.0.0.1/--bind-address=0.0.0.0/' /etc/kubernetes/manifests/kube-controller-manager.yaml /etc/kubernetes/manifests/kube-scheduler.yaml
sudo sed -i 's#--listen-metrics-urls=http://127.0.0.1:2381#--listen-metrics-urls=http://0.0.0.0:2381#' /etc/kubernetes/manifests/etcd.yaml
# ba thành phần này tự khởi động lại khi file đổi, chờ chúng lên lại
sleep 90
kubectl get pods -n kube-system
```

**Cần thấy** mọi pod Running. Nếu lệnh cuối báo connection refused thì bộ điều khiển còn đang khởi động lại, chờ 1 phút rồi gõ lại lệnh đó.

#### 11.2. Cài bộ giám sát

```bash
# cloud
cat <<'EOF' > ~/monitoring-values.yaml
# nodeSelector cloud = chỉ chạy trên máy cloud
# NodePort = mở một cổng trên máy cloud để Windows vào xem
alertmanager:                    # phần gửi cảnh báo
  service:
    type: NodePort
    nodePort: 30903
  alertmanagerSpec:
    nodeSelector: {kubernetes.io/hostname: cloud}
prometheusOperator:
  nodeSelector: {kubernetes.io/hostname: cloud}
  admissionWebhooks:
    patch:
      nodeSelector: {kubernetes.io/hostname: cloud}
kube-state-metrics:              # phần báo số pod, trạng thái HPA
  nodeSelector: {kubernetes.io/hostname: cloud}
kubeControllerManager:
  serviceMonitor:
    insecureSkipVerify: true
kubeScheduler:
  serviceMonitor:
    insecureSkipVerify: true
prometheus:
  service:
    type: NodePort
    nodePort: 30090
  prometheusSpec:
    nodeSelector: {kubernetes.io/hostname: cloud}
    retention: 7d                # giữ số liệu 7 ngày
    scrapeInterval: 15s          # 15 giây thu một lần
    resources:
      requests: {memory: 512Mi}
      limits: {memory: 1536Mi}   # không cho dùng quá 1,5 GB RAM
    serviceMonitorSelectorNilUsesHelmValues: false
    podMonitorSelectorNilUsesHelmValues: false
grafana:
  nodeSelector: {kubernetes.io/hostname: cloud}
  service:
    type: NodePort
    nodePort: 30300
EOF
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack -n monitoring -f ~/monitoring-values.yaml
sleep 180
kubectl get pods -n monitoring -o wide
```

**Cần thấy** 8 pod Running trong namespace monitoring. Ba pod có chữ node-exporter nằm trên ba máy khác nhau, các pod còn lại nằm trên cloud. Cột READY của Grafana là 3/3, của Prometheus và Alertmanager là 2/2, vì mỗi pod này chứa nhiều container.

#### 11.3. Vào Grafana

Lấy mật khẩu của tài khoản admin:

```bash
# cloud
kubectl get secret -n monitoring monitoring-grafana -o jsonpath='{.data.admin-password}' | base64 -d; echo
```

Trên Windows mở `http://192.168.74.10:30300`, đăng nhập bằng tài khoản `admin` và mật khẩu vừa thấy.

**Xem CPU, RAM của từng máy:** vào Dashboards, mở bảng **Node Exporter / Nodes**, rồi chọn máy ở ô instance phía trên. 192.168.74.11 là edge1, 192.168.74.12 là edge2.

**Xem số pod php-apache theo thời gian:** vào Explore, chọn nguồn Prometheus, chuyển sang chế độ Code, dán từng câu hỏi dưới đây rồi bấm Run query.

```plain
kube_deployment_status_replicas_ready{namespace="default", deployment="php-apache"}
```

Muốn xem CPU của từng máy trên cùng một biểu đồ, tính bằng phần trăm:

```plain
100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[1m])))
```

> Các bảng có sẵn tên Kubernetes / Compute Resources chỉ thấy pod trên cloud, không thấy pod trên nút biên, vì KubeEdge không cho Prometheus gọi thẳng xuống biên. Số pod và CPU của nút biên lấy bằng hai cách ở trên.

#### 11.4. Nạp bảng theo dõi của đề tài

Bảng này gom 10 ô vào một màn hình: máy nào đang Ready, có mấy pod php-apache, CPU mà HPA nhìn thấy so với mục tiêu 50%, pod nằm trên nút nào, CPU và RAM của từng máy. Khi chạy phần D, chỉ cần mở bảng này để theo dõi và chụp hình.

Bảng nằm sẵn trong file [`k8s/kubeedge-dashboard.yaml`](../k8s/kubeedge-dashboard.yaml) của kho này. Kubernetes giữ bảng, Grafana tự tìm và nạp, nên khởi động lại máy thì bảng vẫn còn. Mở PowerShell ở thư mục kho đã tải về, chép file sang cloud:

```powershell
# Windows
scp k8s/kubeedge-dashboard.yaml an@192.168.74.10:~/
```

Rồi đưa vào cụm:

```bash
# cloud
kubectl apply -f ~/kubeedge-dashboard.yaml
```

**Cần thấy** dòng `configmap/kubeedge-dashboard created`. Chờ khoảng 1 phút, trong Grafana vào Dashboards, mở bảng **KubeEdge – Đồ án: cân bằng tải và co giãn**. Ô Trạng thái nút hiện cloud, edge1, edge2 đều Ready trên nền xanh; ô Pod php-apache sẵn sàng hiện số 1.

| Muốn biết | Xem ô |
| --- | --- |
| Máy nào còn chạy, máy nào mất kết nối (KB4, KB6) | Trạng thái nút |
| HPA thêm, bớt pod lúc nào (KB2, KB5) | Số pod theo thời gian |
| Vì sao HPA thêm pod | CPU trung bình mà HPA thấy so với mục tiêu |
| Pod đang nằm ở edge1 hay edge2 (KB5) | Pod php-apache đang chạy trên từng nút |
| Máy nào đang quá tải | CPU từng nút (%) và RAM đã dùng từng nút |

Khi không có HPA (KB1, KB3, KB4, KB6), các ô về HPA để trống. Như vậy là đúng.

#### Kiểm tra trước khi sang bước 12

- [ ] 8 pod trong namespace monitoring đều Running.
- [ ] Vào được Grafana ở cổng 30300 và Prometheus ở `http://192.168.74.10:30090`.
- [ ] Câu hỏi đầu tiên trong Explore ra một đường nằm ngang ở mức 1.
- [ ] Bảng KubeEdge – Đồ án trong Grafana hiện cả ba máy Ready.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Pod ở monitoring kẹt Pending hoặc bị tắt liên tục | Thiếu RAM. Tắt cloud, vào Settings kiểm tra Memory đã là 5120 MB chưa. |
| `helm` báo timed out | Mạng chậm. Chạy lại đúng lệnh `helm upgrade --install …`, lệnh này chạy lại được nhiều lần. |
| Không vào được trang Grafana | Gõ `kubectl get svc -n monitoring \| grep 30300`. Không ra dòng nào thì chạy lại mục 11.2. |
| Trong Dashboards không có bảng KubeEdge – Đồ án | Chờ thêm 1 phút rồi tải lại trang. Vẫn không có thì chạy lại lệnh `kubectl apply` ở mục 11.4. |

> Prometheus đang lưu số liệu trong bộ nhớ tạm của pod, nên khởi động lại cloud là mất hết. Đo xong phải chụp hình Grafana ngay.

### Bước 12. Kho image, YOLO11 và lịch triển khai

![Hệ thống sau bước 12](anh/buoc-12.png)

| Trước bước này | Sau bước này |
| --- | --- |
| Muốn đưa mô hình AI xuống biên phải vào từng máy cài bằng tay | Đến giờ hẹn, cloud tự đưa phiên bản mới nhất của mô hình xuống edge2; người dùng chỉ việc đưa video vào |

**Bước này làm gì:** đưa **YOLO11** xuống biên. YOLO11 là mô hình AI nhận ra người, xe máy, ô tô… trong hình ảnh. Mô hình được đóng gói thành image, cất vào kho trên cloud, rồi tự triển khai xuống edge2 đúng giờ hẹn. Video ở lại edge2, cloud chỉ nhận số đếm và số đo.

![Đường đi của YOLO11: đóng gói, cất kho, triển khai theo lịch, nhận video, gửi số đo](anh/duong-di-yolo11.png)

**Vì sao phải làm:**

- **Đóng gói thành image:** gói mô hình, chương trình và thư viện vào một khối. edge2 chỉ cần tải về là chạy, không phải cài Python hay thư viện.
- **BuildKit:** công cụ đóng gói image. Hệ thống dùng containerd, không có Docker, nên cần công cụ riêng để đóng gói.
- **Kho image (Docker Registry):** nơi giữ các phiên bản v1, v2… để nút biên tải về.
- **CronJob:** đến giờ hẹn tự hỏi kho phiên bản mới nhất rồi ra lệnh triển khai. Nhờ vậy cập nhật được nút biên mà không phải tới tận nơi.
- **Chạy YOLO11 trên edge2, không chạy trên cloud:** video lớn và nằm sẵn ở biên. Xử lý tại chỗ thì cloud chỉ nhận khoảng 23 KB kết quả cho mỗi video 11,4 MB.
- **Khai báo kho cho containerd trên edge2:** kho dùng HTTP, trong khi containerd mặc định gọi HTTPS. Không khai báo thì pod báo lỗi ErrImagePull.

#### 12.1. Tạo bộ cài trên cloud

Bộ cài là thư mục [`yolo11-edge`](../yolo11-edge) trong kho này; giải thích từng file nằm ngay trong thư mục đó. Mở PowerShell ở thư mục kho đã tải về và chép sang cloud:

```powershell
# Windows
scp -r yolo11-edge an@192.168.74.10:~/
```

Trên cloud, cho phép chạy các script rồi tải mô hình YOLO11n về. File mô hình khoảng 11 MB, do Ultralytics phát hành:

```bash
# cloud
cd ~/yolo11-edge && chmod +x *.sh
./tai-mo-hinh.sh
```

**Cần thấy** hai dòng `OK` cho hai file mô hình, và thư mục `~/yolo11-edge` có các file cai-cloud.sh, cai-edge2.sh, dong-goi.sh, hen-gio.sh… và ba thư mục cloud, image, k8s.

#### 12.2. Dựng kho image, công cụ đóng gói, trang số đo và lịch

```bash
# cloud
cd ~/yolo11-edge && ./cai-cloud.sh
```

**Cần thấy** bốn phần 1/4 đến 4/4 chạy lần lượt, có dòng `kho dang chay`, `trang so do dang chay`, và cuối cùng là `XONG CLOUD`.

#### 12.3. Đóng gói mô hình thành image v1

```bash
# cloud
cd ~/yolo11-edge && ./dong-goi.sh v1
```

Lần đầu mất vài phút vì phải tải thư viện. Trên máy của đề tài, lần đầu mất 89 giây.

**Cần thấy** (số giây trên máy bạn sẽ khác):

```plain
v1: dong goi va day len kho 89 giay, image 212 MB (da nen)
{"name":"yolo11-edge","tags":["v1"]}
```

#### 12.4. Cho edge2 tải được image từ kho

Trên cloud, chép bộ cài sang edge2:

```bash
# cloud
scp -r ~/yolo11-edge an@192.168.74.12:~/
```

Trên edge2, khai báo kho rồi đo mức dùng CPU, RAM khi chưa có YOLO (để so sánh về sau):

```bash
# edge2
cd ~/yolo11-edge && ./cai-edge2.sh
python3 do-edge2.py truoc
```

**Cần thấy** các dòng `config_path = "/etc/containerd/certs.d"`, dòng `containerd: active`, và sau 60 giây là `Truoc khi trien khai: CPU …%, RAM … MB`. Dòng “May nay khong co crictl: chua tai thu” là bình thường.

#### 12.5. Hẹn giờ và xem mô hình tự xuống biên

Hẹn 3 phút nữa, rồi ngồi xem:

```bash
# cloud
cd ~/yolo11-edge && ./hen-gio.sh +3
kubectl get pods -l app=yolo-edge -o wide -w
```

**Cần thấy** lúc đầu báo No resources found. Đúng giờ hẹn, pod tự hiện ra trên edge2, tải image rồi lên 1/1 mà bạn không phải gõ gì thêm (ví dụ dưới đã lược bớt vài cột):

```text
Bay gio 22:36:24. Lich trien khai: 22:39 moi ngay (39 22 * * *)
NAME                       READY  STATUS             AGE  NODE
yolo-edge-955855cd5-pbsl8  0/1    Pending            0s   edge2
yolo-edge-955855cd5-pbsl8  0/1    ContainerCreating  0s   edge2
yolo-edge-955855cd5-pbsl8  0/1    Running            18s  edge2
yolo-edge-955855cd5-pbsl8  1/1    Running            20s  edge2
```

Bấm Ctrl + C để thoát. Muốn hẹn cố định mỗi ngày thì dùng `./hen-gio.sh 09:00`.

#### 12.6. Đưa một video vào

Trên Windows mở `http://192.168.74.12:8090`. Bấm Chọn tệp, chọn một video giao thông bất kỳ (dưới 500 MB, nên dài khoảng 30 giây), chọn mô hình rồi bấm Nhận diện.

![Trang YOLO11 trên edge2: ô chọn video, ô chọn mô hình, nút Nhận diện và tiến độ xử lý](anh/trang-yolo11.png)

| Mô hình | Nên chọn khi |
| --- | --- |
| YOLO11n-640 | Cần chính xác hơn. Trên edge2 đạt khoảng 5,3 khung hình/giây; video 30 giây xử lý khoảng một phút rưỡi. |
| YOLO11n-320 | Cần nhanh hơn. Đạt khoảng 15,5 khung hình/giây, vừa kịp video 15 khung hình/giây, nhưng đếm được ít hơn: nhiều nhất 7 người trong một khung, so với 12 người của bản 640. |

Xong thì trang hiện video đã vẽ khung quanh người và xe, kèm bảng tốc độ, CPU, RAM và số vật thể đếm được. Trang số đo trên cloud nằm ở `http://192.168.74.10:30800`: độ trễ triển khai, tài nguyên của edge2, và kết quả từng video. Mỗi bảng có nút tải về dạng CSV.

#### Kiểm tra sau bước 12

- [ ] Đến giờ hẹn, pod yolo-edge tự lên 1/1 trên edge2.
- [ ] Trang ở cổng 8090 ghi Sẵn sàng ở đầu trang, và trả lại video đã vẽ khung.
- [ ] Trang ở cổng 30800 có một dòng triển khai và một dòng nhận diện.

**Nếu không giống:**

| Thấy gì | Làm gì |
| --- | --- |
| Pod báo ErrImagePull hoặc ImagePullBackOff | edge2 chưa nhận khai báo kho. Chạy lại `./cai-edge2.sh` trên edge2, rồi hẹn giờ lại. |
| Quá giờ hẹn mà không có pod nào | Trên cloud gõ `kubectl get jobs` và `kubectl logs -l app=yolo-lich`. Nếu báo kho chưa có phiên bản nào thì làm lại mục 12.3. |
| `dong-goi.sh` báo kho đã có v1 | Bản v1 đã đóng gói rồi. Muốn đóng gói lại thì dùng số mới: `./dong-goi.sh v2`. |
| Trang 8090 báo không đọc được video | File hỏng hoặc định dạng lạ. Thử một file .mp4 khác. |

> Đã xong toàn bộ 12 bước. Chụp snapshot tên `xong-het` cho cả ba máy (tắt máy trước khi chụp).

## Phần D. Chạy 7 kịch bản của đề tài

Mỗi kịch bản trả lời một câu hỏi về hệ thống vừa dựng. Chúng dùng lại những thứ đã cài ở phần C, không cài thêm gì.

| Kịch bản | Câu hỏi | Dựa vào bước | Đề tài đo được |
| --- | --- | --- | --- |
| KB1 | Chỉ có một pod cố định thì phục vụ được bao nhiêu? | 8 (tắt HPA), 9, 10 | 5,9 request/giây |
| KB2 | Bật tự co giãn thì tốt hơn bao nhiêu? | 7, 8, 9, 10 | 22,1 request/giây khi đủ 4 pod, gấp 3,7 lần KB1 |
| KB3 | Chia lần lượt và chia ngẫu nhiên, cách nào hơn? | 6, 9, 10 | Chia ngẫu nhiên phục vụ ít hơn 20% request |
| KB4 | Mất một pod, hoặc mất hẳn một nút biên thì sao? | 4, 5, 6 | Mất pod: đủ lại sau 4 giây. Mất nút: 55 giây mới phát hiện, thêm 300 giây mới chuyển pod. |
| KB5 | Để edge2 chờ sẵn, chỉ dùng khi edge1 quá tải, có được không? | 5, 7, 8 | edge2 vào cuộc sau 58 giây |
| KB6 | Mất mạng với cloud, khách có còn được phục vụ không? | 5, 6 | 0 lỗi trong 6 phút 25 giây mất mạng; gián đoạn 5–15 giây lúc nối lại |
| KB7 | Đưa mô hình AI xuống biên theo lịch mất bao lâu, chạy nhanh cỡ nào? | 12 | Lần đầu 20,5 giây; 5,3 khung hình/giây (đầu vào 640), 15,5 khung hình/giây (đầu vào 320) |

### D1. Chuẩn bị chung cho KB1 đến KB6

Tạm dừng lịch và gỡ YOLO11, vì nó giữ chỗ nửa nhân CPU trên edge2 và làm lệch kết quả:

```bash
# cloud
kubectl patch cronjob yolo-lich -p '{"spec":{"suspend":true}}'
cd ~/yolo11-edge && ./go-yolo.sh
```

Tạo một script ghi lại số pod và tổng CPU của php-apache mỗi 5 giây. Kết quả vừa hiện ra màn hình, vừa lưu vào file:

```bash
# cloud
mkdir -p ~/ket-qua
cat <<'EOF' > ~/ghi-tai.sh
#!/bin/bash
OUT=$1
echo "thoi_gian,so_pod,tong_cpu_m" > "$OUT"
while true; do
  T=$(TZ=Asia/Ho_Chi_Minh date +%H:%M:%S)
  R=$(kubectl get deploy php-apache -o jsonpath='{.status.readyReplicas}')
  C=$(kubectl top pods -l app=php-apache --no-headers 2>/dev/null | awk '{gsub("m","",$2); s+=$2} END {print s+0}')
  echo "$T,$R,$C" | tee -a "$OUT"
  sleep 5
done
EOF
chmod +x ~/ghi-tai.sh
```

**Mỗi lần đo đều theo bốn việc:** chuẩn bị số pod trên cloud, bật script ghi số liệu trên cloud, chạy JMeter trên Windows, rồi đọc kết quả. JMeter luôn dùng 10 người, tăng dần trong 30 giây, chạy 300 giây.

**Đọc kết quả ở hai chỗ:**

- Dòng `summary` cuối cùng trong PowerShell (cách đọc ở mục 10.4).
- Báo cáo có biểu đồ: mở file `index.html` trong thư mục có đuôi `-baocao`. Bảng Statistics có cột Error %, Average, 95th pct và Transactions/s (chính là request/giây).

Muốn xem trực tiếp số pod và CPU trong lúc đo, mở bảng KubeEdge – Đồ án trong Grafana (mục 11.4).

> Mỗi lần đo phải dùng tên mới (lan1, lan2…). JMeter từ chối ghi báo cáo vào thư mục đã có file.

### D2. KB1: một pod cố định

**Mục đích:** lấy mốc so sánh. Đây là hệ thống chưa có tự co giãn.

Tắt HPA và giữ đúng 1 pod:

```bash
# cloud
kubectl delete hpa php-apache --ignore-not-found
kubectl scale deployment php-apache --replicas=1
sleep 20
kubectl get pods -l app=php-apache -o wide
~/ghi-tai.sh ~/ket-qua/kb1-lan1.csv
```

Trong lúc cửa sổ cloud đang ghi, chạy tải trên Windows:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb1-lan1.jtl -e -o C:\jmeter\ket-qua\kb1-lan1-baocao
```

Khi JMeter báo `... end of run`, bấm Ctrl + C ở cửa sổ cloud.

**Cần thấy:** số pod luôn là 1, tổng CPU đứng ở khoảng 500m vì pod đã chạm giới hạn. Đề tài đo 3 lần: trung bình 5,91 request/giây, mỗi request mất 1.614 ms, không có lỗi.

**Nghĩa là:** một pod chỉ được dùng nửa nhân CPU, nên 10 khách phải xếp hàng chờ nhau.

### D3. KB2: bật tự co giãn

**Mục đích:** cùng lượng khách như KB1, xem HPA giúp được bao nhiêu.

```bash
# cloud
kubectl apply -f ~/hpa-demo.yaml
sleep 60
kubectl get hpa php-apache
~/ghi-tai.sh ~/ket-qua/kb2-lan1.csv
```

Chờ TARGETS hiện `cpu: 0%/50%` rồi mới chạy tải:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb2-lan1.jtl -e -o C:\jmeter\ket-qua\kb2-lan1-baocao
```

JMeter xong thì chờ thêm khoảng 2 phút cho số pod về 1, rồi mới bấm Ctrl + C, để file ghi được cả đoạn giảm pod.

**Cần thấy:** số pod tăng từ 1 lên 4 sau khoảng 30 giây, và về 1 sau khi hết khách khoảng 90 giây. JMeter báo khoảng 20,6 request/giây cho cả lần đo; tính riêng đoạn đã đủ 4 pod là 22,1, gấp 3,7 lần KB1. Thời gian phản hồi trung bình còn 464 ms.

![Biểu đồ KB2 trên Grafana: số pod tăng từ 1 lên 4 rồi về 1, CPU vượt mục tiêu 50% khi có tải](anh/kb2-grafana.png)

Muốn xem HPA đã quyết định những gì và lúc nào:

```bash
# cloud
kubectl describe hpa php-apache | tail -8
```

### D4. KB3: chia lần lượt so với chia ngẫu nhiên

**Mục đích:** giữ nguyên 4 pod, chỉ đổi cách EdgeMesh chọn pod cho mỗi request.

- **ROUND\_ROBIN (chia lần lượt):** request thứ nhất cho pod 1, thứ hai cho pod 2, hết vòng thì quay lại.
- **RANDOM (chia ngẫu nhiên):** mỗi request rơi vào một pod bất kỳ.

Giữ cố định 4 pod, mỗi nút 2 pod:

```bash
# cloud
kubectl delete hpa php-apache --ignore-not-found
kubectl scale deployment php-apache --replicas=4
sleep 40
kubectl get pods -l app=php-apache -o wide
```

Nếu một nút có 3 pod, xóa một pod trên nút đó (`kubectl delete pod TEN_POD`) cho đến khi mỗi nút 2 pod.

Tạo script đếm số request mỗi pod đã nhận, và file chọn cách chia tải:

```bash
# cloud
cat > ~/dem-request.sh <<'EOF'
#!/bin/bash
for p in $(kubectl get pods -l app=php-apache -o name); do
  node=$(kubectl get "$p" -o jsonpath='{.spec.nodeName}')
  n=$(kubectl logs "$p" 2>/dev/null | grep -c '"GET / ')
  echo "${p#pod/} $node $n"
done
EOF
chmod +x ~/dem-request.sh
# DestinationRule = quy định cách EdgeMesh chia tải cho một dịch vụ
cat > ~/lb-php.yaml <<'EOF'
apiVersion: networking.istio.io/v1alpha3
kind: DestinationRule
metadata:
  name: php-apache
  namespace: default
spec:
  host: php-apache
  trafficPolicy:
    loadBalancer:
      simple: ROUND_ROBIN
EOF
kubectl apply -f ~/lb-php.yaml
```

**Lần 1, chia lần lượt.** Đếm trước khi đo, rồi bật ghi số liệu:

```bash
# cloud
~/dem-request.sh | tee ~/ket-qua/kb3-rr-truoc.txt
~/ghi-tai.sh ~/ket-qua/kb3-rr.csv
```

Chạy tải:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb3-rr.jtl -e -o C:\jmeter\ket-qua\kb3-rr-baocao
```

JMeter xong thì bấm Ctrl + C trên cloud và đếm lại. Số sau trừ số trước là số request mỗi pod đã nhận:

```bash
# cloud
~/dem-request.sh | tee ~/ket-qua/kb3-rr-sau.txt
```

**Lần 2, chia ngẫu nhiên.** Đổi cách chia, rồi đo lại với tên khác:

```bash
# cloud
sed -i 's/ROUND_ROBIN/RANDOM/' ~/lb-php.yaml && kubectl apply -f ~/lb-php.yaml
~/dem-request.sh | tee ~/ket-qua/kb3-rand-truoc.txt
~/ghi-tai.sh ~/ket-qua/kb3-rand.csv
```

Chạy tải lần hai:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb3-rand.jtl -e -o C:\jmeter\ket-qua\kb3-rand-baocao
```

Đếm lại, rồi trả cách chia về như cũ:

```bash
# cloud
~/dem-request.sh | tee ~/ket-qua/kb3-rand-sau.txt
sed -i 's/RANDOM/ROUND_ROBIN/' ~/lb-php.yaml && kubectl apply -f ~/lb-php.yaml
```

**Cần thấy:** ở lần 1, bốn pod nhận gần như bằng nhau (đề tài đo được 1.517–1.518 request mỗi pod). Chia lần lượt đạt 20,2 request/giây, chia ngẫu nhiên 16,2.

**Nghĩa là:** chia ngẫu nhiên có lúc dồn khách vào một pod trong khi pod khác rảnh, nên phục vụ được ít hơn khoảng 20%.

### D5. KB4: mất một pod, mất một nút biên

**Mục đích:** xem hệ thống tự phục hồi thế nào khi có sự cố. Dùng 4 pod cố định như KB3.

Tạo script theo dõi, mỗi 2 giây ghi một dòng: giờ, trạng thái edge2, số pod đang nhận khách (ep), và từng pod nằm trên nút nào:

```bash
# cloud
cat > ~/theo-doi.sh <<'EOF'
#!/bin/bash
out=$1
while true; do
  t=$(TZ=Asia/Ho_Chi_Minh date +%T)
  nut=$(kubectl get node edge2 --no-headers 2>/dev/null | awk '{print $2}')
  ep=$(kubectl get endpoints php-apache -o jsonpath='{.subsets[*].addresses[*].ip}' 2>/dev/null | wc -w)
  pods=$(kubectl get pods -l app=php-apache --no-headers \
    -o custom-columns=N:.metadata.name,NODE:.spec.nodeName,R:.status.containerStatuses[0].ready,D:.metadata.deletionTimestamp 2>/dev/null \
    | awk '{d=($4=="<none>")?"":"*xoa"; printf "%s@%s:%s%s ", substr($1,length($1)-4), $2, $3, d}')
  echo "$t edge2=$nut ep=$ep $pods" >> "$out"
  sleep 2
done
EOF
chmod +x ~/theo-doi.sh
```

**KB4a, mất một pod.** Bật theo dõi (chỉ bật một lần) và xem trực tiếp:

```bash
# cloud, cửa sổ thứ nhất
~/theo-doi.sh ~/ket-qua/kb4a.log &
sleep 3; tail -F ~/ket-qua/kb4a.log
```

Chạy tải:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb4a.jtl -e -o C:\jmeter\ket-qua\kb4a-baocao
```

Khoảng 2 phút sau khi JMeter bắt đầu, mở cửa sổ cloud thứ hai và xóa một pod trên edge2:

```bash
# cloud, cửa sổ thứ hai
kubectl delete $(kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge2 -o name | head -1) --wait=false
```

**Cần thấy:** ep tụt từ 4 xuống 3 rồi về 4 sau khoảng 4 giây, vì Deployment tự tạo pod thay thế. Đề tài chỉ có 1 lỗi trên 5.734 request.

Đo xong, bấm Ctrl + C ở cửa sổ thứ nhất rồi tắt script theo dõi:

```bash
# cloud
pkill -f theo-doi.sh
```

**KB4b, mất hẳn edge2.** Bật theo dõi với file mới:

```bash
# cloud, cửa sổ thứ nhất
~/theo-doi.sh ~/ket-qua/kb4b.log &
sleep 3; tail -F ~/ket-qua/kb4b.log
```

Lần này chạy tải 10 phút:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=600 -l C:\jmeter\ket-qua\kb4b.jtl -e -o C:\jmeter\ket-qua\kb4b-baocao
```

Khoảng 1 phút sau, trong VMware bấm chuột phải vào edge2, chọn Power → **Power Off**. Kịch bản này cố ý tắt ngang, giống như mất điện; các lúc khác luôn tắt máy bằng `sudo poweroff`.

**Cần thấy:** khoảng 55 giây sau, edge2 đổi thành NotReady và ep còn 2; khách vẫn được phục vụ bởi 2 pod trên edge1. Thêm khoảng 300 giây nữa, Kubernetes mới tạo 2 pod thay thế trên edge1. Đề tài có 42 lỗi, đều nằm trong 57 giây đầu, khi EdgeMesh chưa biết edge2 đã mất.

**Đưa hệ thống về như cũ:** bấm Ctrl + C, bật lại edge2 trong VMware, chờ nó Ready rồi chia lại pod:

```bash
# cloud
pkill -f theo-doi.sh
kubectl get nodes
kubectl rollout restart deployment php-apache
sleep 60
kubectl get pods -l app=php-apache -o wide
```

### D6. KB5: thêm, bớt nút biên theo tải

**Mục đích:** để edge2 chờ sẵn, chỉ dùng khi edge1 quá tải, xong thì cho nghỉ. HPA co giãn số pod; kịch bản này co giãn cả số nút.

Khóa edge2 (cordon = máy vẫn bật nhưng không nhận pod mới) và dồn pod về edge1:

```bash
# cloud
kubectl apply -f ~/hpa-demo.yaml
kubectl cordon edge2
kubectl delete pods -l app=php-apache --field-selector spec.nodeName=edge2 --wait=false
sleep 60
kubectl get nodes
kubectl get pods -l app=php-apache -o wide
```

**Cần thấy** edge2 ghi `Ready,SchedulingDisabled`, và pod php-apache chỉ nằm trên edge1.

Tạo script canh CPU của edge1, khoảng 5 giây kiểm tra một lần:

- CPU edge1 từ 80% trở lên: mở khóa edge2 và chuyển một nửa số pod sang đó.
- Còn không quá 2 pod và CPU edge1 dưới 50% suốt 60 giây: khóa edge2 lại, đưa pod về edge1.

```bash
# cloud
cat > ~/co-gian-nut.sh <<'EOF'
#!/bin/bash
out=$1
ghi(){ echo "$(TZ=Asia/Ho_Chi_Minh date +%T) $*" >> "$out"; }
while true; do
  cpu=$(kubectl top node edge1 --no-headers 2>/dev/null | awk '{gsub("%","",$3); print $3}')
  khoa=$(kubectl get node edge2 -o jsonpath='{.spec.unschedulable}')
  p1=$(kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge1 --no-headers 2>/dev/null | grep -vc Terminating)
  p2=$(kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge2 --no-headers 2>/dev/null | grep -vc Terminating)
  ghi "cpu_edge1=${cpu}% edge2_khoa=${khoa:-false} pod_edge1=$p1 pod_edge2=$p2"
  if [ "$khoa" = "true" ] && [ "${cpu:-0}" -ge 80 ]; then
    ghi "THEM NUT: mo edge2, chuyen $((p1/2)) pod sang"
    kubectl uncordon edge2 >/dev/null
    kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge1 -o name | head -$((p1/2)) | xargs -r kubectl delete --wait=false >/dev/null
    unset tu
  elif [ "$khoa" != "true" ] && [ $((p1+p2)) -le 2 ] && [ "${cpu:-100}" -lt 50 ]; then
    [ -z "$tu" ] && tu=$SECONDS
    if [ $((SECONDS-tu)) -ge 60 ]; then
      ghi "BOT NUT: khoa edge2, dua $p2 pod ve edge1"
      kubectl cordon edge2 >/dev/null
      kubectl get pods -l app=php-apache --field-selector spec.nodeName=edge2 -o name | xargs -r kubectl delete --wait=false >/dev/null
      unset tu
    fi
  else
    unset tu
  fi
  sleep 5
done
EOF
chmod +x ~/co-gian-nut.sh
# bật script canh nút (chỉ một lần), rồi ghi số liệu
~/co-gian-nut.sh ~/ket-qua/kb5-nut.log &
~/ghi-tai.sh ~/ket-qua/kb5.csv
```

Chạy tải:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=300 -l C:\jmeter\ket-qua\kb5.jtl -e -o C:\jmeter\ket-qua\kb5-baocao
```

JMeter xong thì chờ khoảng 3 phút cho script khóa edge2 lại. Sau đó bấm Ctrl + C, rồi tắt script, xem nhật ký và mở khóa edge2:

```bash
# cloud
pkill -f co-gian-nut.sh
grep -E "THEM|BOT" ~/ket-qua/kb5-nut.log
kubectl uncordon edge2
```

**Cần thấy** một dòng `THEM NUT` và một dòng `BOT NUT`. Đề tài mở edge2 sau 58 giây có tải (CPU edge1 lên 98%), khóa lại 139 giây sau khi hết tải, và có 5 lỗi lúc chuyển pod.

> Đừng quên dòng `kubectl uncordon edge2`. Bỏ qua thì từ đó về sau edge2 không nhận pod nào nữa.

### D7. KB6: nút biên mất kết nối với cloud

**Mục đích:** cắt đường giữa cloud và hai nút biên, giữ nguyên đường từ khách tới edge1, xem khách có còn được phục vụ không.

Dùng 4 pod cố định, mỗi nút 2 pod:

```bash
# cloud
kubectl delete hpa php-apache --ignore-not-found
kubectl scale deployment php-apache --replicas=4
sleep 40
kubectl get pods -l app=php-apache -o wide
```

Tạo script tự ngắt và tự nối lại mạng. Nó chạy bình thường 120 giây, rồi chặn mọi gói tin giữa cloud và hai nút biên. Khi cloud đã đánh dấu xóa cả 4 pod, hoặc quá 7 phút rưỡi, nó gỡ chặn. Nếu bạn bấm Ctrl + C giữa chừng, nó cũng tự gỡ chặn trước khi thoát.

```bash
# cloud
cat > ~/kb6-tu-dong.sh <<'EOF'
#!/bin/bash
# Chay: sudo /home/an/kb6-tu-dong.sh
export KUBECONFIG=/home/an/.kube/config
MOC=/home/an/ket-qua/kb6b-moc.txt
CHO_TRUOC=120
CHO_SAU_XOA=30
TOI_DA=450
EDGES="192.168.74.11 192.168.74.12"
moc(){ echo "$(TZ=Asia/Ho_Chi_Minh date +%T) $*" | tee -a "$MOC"; }
ngat(){ for ip in $EDGES; do
  iptables -C INPUT -s $ip -j DROP 2>/dev/null || iptables -I INPUT -s $ip -j DROP
  iptables -C OUTPUT -d $ip -j DROP 2>/dev/null || iptables -I OUTPUT -d $ip -j DROP; done; }
noi(){ for ip in $EDGES; do
  while iptables -D INPUT -s $ip -j DROP 2>/dev/null; do :; done
  while iptables -D OUTPUT -d $ip -j DROP 2>/dev/null; do :; done; done; }
so_luat(){ iptables -S 2>/dev/null | grep -cE '192\.168\.74\.1[12]'; }
so_xoa(){ kubectl get pods -l app=php-apache -o jsonpath='{range .items[*]}{.metadata.deletionTimestamp}{"\n"}{end}' 2>/dev/null | grep -c . ; }
ready(){ kubectl get node $1 -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}' 2>/dev/null; }
ep(){ kubectl get endpoints php-apache -o jsonpath='{.subsets[*].addresses[*].ip}' 2>/dev/null | wc -w; }
trap 'noi; moc "DUNG GIUA CHUNG - da noi lai mang (luat con: $(so_luat))"; exit 1' INT TERM HUP
moc "BAT DAU - chay binh thuong ${CHO_TRUOC}s roi ngat"
sleep $CHO_TRUOC
ngat; moc "NGAT (so luat DROP: $(so_luat))"
t0=$SECONDS; tx=""
while true; do
  d=$((SECONDS-t0)); x=$(so_xoa)
  echo "   da ngat ${d}s | edge1=$(ready edge1) edge2=$(ready edge2) ep_cloud=$(ep) pod_danh_dau_xoa=$x"
  if [ -z "$tx" ] && [ "$x" -ge 4 ]; then tx=$SECONDS; moc "CLOUD DANH DAU XOA du 4 pod (sau ${d}s ngat)"; fi
  if [ -n "$tx" ] && [ $((SECONDS-tx)) -ge $CHO_SAU_XOA ]; then break; fi
  if [ $d -ge $TOI_DA ]; then moc "HET THOI GIAN TOI DA (pod danh dau xoa: $x)"; break; fi
  sleep 5
done
noi; moc "NOI LAI (so luat con lai: $(so_luat))"
t1=$SECONDS; r1=""; r2=""
while [ $((SECONDS-t1)) -lt 300 ]; do
  [ -z "$r1" ] && [ "$(ready edge1)" = "True" ] && r1=1 && moc "edge1 Ready lai"
  [ -z "$r2" ] && [ "$(ready edge2)" = "True" ] && r2=1 && moc "edge2 Ready lai"
  if [ -n "$r1" ] && [ -n "$r2" ] && [ "$(ep)" -ge 4 ]; then moc "Cloud thay du 4 endpoint"; break; fi
  sleep 2
done
moc "KET THUC script"
EOF
chmod +x ~/kb6-tu-dong.sh
bash -n ~/kb6-tu-dong.sh && echo "CU PHAP OK"
```

Chạy tải 15 phút:

```powershell
# Windows
cd C:\jmeter\apache-jmeter-5.6.3\bin
.\jmeter.bat -n -t C:\jmeter\kb-test.jmx -Jthreads=10 -Jrampup=30 -Jduration=900 -l C:\jmeter\ket-qua\kb6.jtl -e -o C:\jmeter\ket-qua\kb6-baocao
```

Ngay sau đó, chạy script trên cloud:

```bash
# cloud
sudo /home/an/kb6-tu-dong.sh
```

**Cần thấy** hai điều trái ngược nhau trong lúc ngắt:

- Trên cloud, script in `edge1=Unknown edge2=Unknown ep_cloud=0`: cloud tưởng mọi pod đã mất.
- Trên Windows, các dòng summary của JMeter vẫn có `Err: 0`: khách vẫn được phục vụ bình thường.

```plain
11:02:59 BAT DAU - chay binh thuong 120s roi ngat
11:04:59 NGAT (so luat DROP: 4)
   da ngat 0s | edge1=True edge2=True ep_cloud=4 pod_danh_dau_xoa=0
```

**Nghĩa là:** nút biên nhớ sẵn danh sách dịch vụ và lệnh chạy pod, nên tự phục vụ tiếp. Đề tài có 0 lỗi trong 6 phút 25 giây mất mạng. Lúc nối lại, cloud xóa pod cũ và tạo pod mới, nên dịch vụ gián đoạn khoảng 8–15 giây.

Đo xong, kiểm tra mạng đã thông hẳn và chia lại pod, vì sau kịch bản này các pod mới thường dồn về một nút:

```bash
# cloud
sudo iptables -S | grep 192.168.74.1 || echo "mang da thong"
kubectl get nodes
kubectl rollout restart deployment php-apache
```

### D8. KB7: triển khai YOLO11 theo lịch và nhận diện video

**Mục đích:** đo ba thứ: triển khai mất bao lâu, chiếm bao nhiêu CPU và RAM, và gửi về cloud bao nhiêu dữ liệu. Lần triển khai đầu tiên đã được đo ngay ở bước 12.

Tắt php-apache để không tranh CPU, rồi đo lần **triển khai lại** khi image đã có sẵn trên edge2:

```bash
# cloud
kubectl delete hpa php-apache --ignore-not-found
kubectl scale deployment php-apache --replicas=0
cd ~/yolo11-edge
./go-yolo.sh
./hen-gio.sh +3
kubectl get pods -l app=yolo-edge -o wide -w
```

Khi pod lên 1/1, bấm Ctrl + C. Mở `http://192.168.74.12:8090` và chạy cùng một video vài lần với mô hình 640, một lần với mô hình 320.

Sau đó đo lần **cập nhật phiên bản**: đóng gói bản mới, không gỡ bản cũ, rồi hẹn giờ. Lịch tự thấy v2 mới hơn v1 và thay thế:

```bash
# cloud
cd ~/yolo11-edge && ./dong-goi.sh v2 && ./hen-gio.sh +3
```

Cuối cùng lấy thời gian tải image từ nhật ký của edge2:

```bash
# edge2
cd ~/yolo11-edge && python3 do-edge2.py tai-image
```

Mở `http://192.168.74.10:30800` để xem và tải ba bảng số liệu. Kết quả của đề tài:

| Độ trễ triển khai (giây) | Lần đầu | Triển khai lại | Cập nhật lên v2 |
| --- | --- | --- | --- |
| Từ giờ hẹn đến lúc cloud ra lệnh | 2,1 | 1,8 | 1,4 |
| Tải image và tạo container | 17,2 | 0,9 | 0,7 |
| Nạp thư viện, mô hình, chạy thử | 1,2 | 0,6 | 0,4 |
| **Tổng** | **20,5** | **3,3** | **2,5** |

Lần đầu lâu vì phải tải image 212 MB (riêng việc này mất 16,1 giây). Các lần sau image đã nằm sẵn trên edge2.

| edge2 | CPU | RAM |
| --- | --- | --- |
| Chưa có YOLO11 | 2,0% | 542 MB |
| Đã triển khai, đang chờ video | 2,2% | 697 MB |
| Đang nhận diện | 77,7% | 729 MB |

### D9. Trả hệ thống về bình thường

Chạy khối này sau khi đo xong, để HPA, cách chia tải và lịch YOLO11 hoạt động lại:

```bash
# cloud
kubectl uncordon edge2
kubectl scale deployment php-apache --replicas=1
kubectl apply -f ~/hpa-demo.yaml
cd ~/yolo11-edge && ./hen-gio.sh 09:00
kubectl get hpa,pods -o wide
```

## Phần E. Dùng hằng ngày và sửa lỗi

### E1. Kiểm tra cả hệ thống

Tám dòng dưới đều đạt thì hệ thống đã cài xong và chạy đúng. Các lệnh gõ trên máy cloud, địa chỉ mở bằng trình duyệt trên Windows.

| Phần | Lệnh hoặc địa chỉ | Cần thấy |
| --- | --- | --- |
| Ba máy trong cụm | `kubectl get nodes` | cloud, edge1, edge2 đều Ready |
| Pod | `kubectl get pods -A` | Mọi pod Running. Pod yolo-lich đã chạy xong thì ghi Completed. |
| Chia tải | Lệnh gọi whoami 10 lần, cuối bước 6 | Hai tên pod, mỗi tên 5 lần |
| Số liệu CPU | `kubectl top nodes` | Có số của cả ba máy |
| Co giãn | `kubectl get hpa` | `cpu: 0%/50%`, 1 pod khi không có tải |
| Cửa vào | `http://192.168.74.11:23333` | OK! |
| Giám sát | `http://192.168.74.10:30300` | Trang đăng nhập Grafana |
| YOLO11 | `http://192.168.74.12:8090` | Đầu trang ghi “Sẵn sàng” |

### E2. Bật, tắt và sao lưu

**Bật:** cloud trước, vì hai nút biên phải có cloud để kết nối tới.

1. Bật cloud, chờ khoảng 1 phút rồi bật edge1 và edge2.
2. Chờ 2–3 phút, gõ `kubectl get nodes` trên cloud. Cả ba máy phải Ready.
3. Mở `http://192.168.74.11:23333`, phải thấy OK!.

**Tắt:** ngược lại. Gõ `sudo poweroff` trên edge1 và edge2 trước, chờ tắt hẳn rồi mới tắt cloud. Máy cloud có thể mất hơn 1 phút để dừng các container. Không bấm Power Off trong VMware lúc đó, vì có thể hỏng dữ liệu của Kubernetes.

**Sao lưu:** chụp snapshot khi cả ba máy đã tắt, đặt cùng một tên. Snapshot chụp lúc máy đang chạy hay làm nút biên mất kết nối.

**Quay về bản cũ:** trong VMware bấm chuột phải từng máy, chọn Snapshot, chọn tên bản cần về. Phải đưa cả ba máy về cùng một bản, nếu không cloud và nút biên sẽ nhớ hai trạng thái khác nhau.

### E3. Tự tìm lỗi theo bốn câu hỏi

Mỗi bước ở phần C đã có bảng lỗi riêng. Khi gặp lỗi khác, trả lời lần lượt bốn câu:

1. **Ba máy có Ready không?** Gõ `kubectl get nodes`. Máy nào NotReady thì xử lý máy đó trước, mọi lỗi khác tính sau.
2. **Pod nào không Running?** Gõ `kubectl get pods -A | grep -v Running`. Chỉ còn dòng tiêu đề là tốt.
3. **Vì sao pod đó chưa chạy?** Gõ `kubectl describe pod TEN_POD -n NAMESPACE`, đọc phần Events ở cuối.
4. **Chương trình trong pod báo gì?** Gõ `kubectl logs TEN_POD -n NAMESPACE`. Nút biên có vấn đề thì xem nhật ký của EdgeCore ngay trên nút đó:

```bash
# edge1 hoặc edge2
sudo journalctl -u edgecore --since "-10 min" --no-pager | tail -40
```

Các lỗi hay gặp lại nhất sau khi đã cài xong:

| Hiện tượng | Nguyên nhân | Cách xử lý |
| --- | --- | --- |
| Nút biên báo NotReady sau khi bật máy | Kết nối tới CloudCore bị đứt | Trên nút đó: `sudo systemctl restart edgecore` |
| Windows mở cổng 23333 bị từ chối | Pod gateway chưa đọc đủ cấu hình | Trên cloud: `kubectl delete pod -n kubeedge -l kubeedge=edgemesh-gateway`, chờ 30 giây |
| HPA báo `<unknown>` quá 2 phút | metrics-server chưa lấy được số liệu | Gõ `kubectl top pods`; không ra số thì xem lại bước 7 |
| Các pod dồn hết về một nút | Lúc tạo pod, nút kia chưa sẵn sàng | `kubectl rollout restart deployment TEN_DICH_VU`, hoặc xóa bớt pod trên nút đang nhiều |
| Pod yolo-edge báo ErrImagePull | containerd trên edge2 chưa nhận khai báo kho | Trên edge2: chạy lại `./cai-edge2.sh` |
| Mất mật khẩu Grafana | Mật khẩu do trình cài tự sinh, không ghi ở đâu khác | Chạy lại lệnh lấy mật khẩu ở mục 11.3 |

### E4. Cổng và địa chỉ

| Địa chỉ | Dùng để |
| --- | --- |
| `192.168.74.10`, `.11`, `.12` | Vào cloud, edge1, edge2 bằng SSH, tài khoản an |
| `192.168.74.11:23333` | Gọi dịch vụ php-apache qua gateway |
| `192.168.74.12:8090` | Đưa video vào YOLO11 |
| `192.168.74.10:30800` | Xem số đo của YOLO11 |
| `192.168.74.10:30300` | Grafana |
| `192.168.74.10:30090` | Prometheus |
| `192.168.74.10:30903` | Alertmanager |
| `192.168.74.10:5000` | Kho image |
| Cổng 10000, 10002 trên cloud | Nút biên kết nối lên CloudCore, xin chứng chỉ khi vào cụm |
| Cổng 10004 trên cloud | Đường hầm log và số liệu của EdgeStream |
| Cổng 10550 trên nút biên | MetaServer, danh sách dịch vụ lưu tại chỗ |

### E5. Phiên bản đã dùng

| Phần mềm | Phiên bản |
| --- | --- |
| Ubuntu Server | 24.04.3 LTS |
| containerd | 2.2.1 |
| Kubernetes | v1.32.13 |
| KubeEdge | v1.23.1 |
| CNI plugins | v1.9.1 |
| Helm | 4.3.3 |
| JMeter, Java | 5.6.3, Temurin 21 |
| BuildKit, Docker Registry | v0.25.0, bản 2 |
| YOLO11 | YOLO11n dạng ONNX, đầu vào 640 và 320 |
| Flannel, metrics-server, EdgeMesh, kube-prometheus-stack | Bản mới nhất lúc cài (16/12/2026). Ngày 23/12/2026, bản mới nhất là Flannel v0.29.0, metrics-server v0.9.2, EdgeMesh v1.17.0. |
