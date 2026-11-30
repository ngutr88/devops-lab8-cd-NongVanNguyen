# Báo cáo thực hành Lab 8 — Docker và Jenkins CD

- Họ tên: **Nông Văn Nguyên**
- MSSV: **DTC235180138**
- Ngày thực hành: **30/11/2026**, múi giờ Asia/Saigon.
- Docker Hub: https://hub.docker.com/r/nguyen263/devops-lab8-app/tags
- GitHub: https://github.com/ngutr88/devops-lab8-cd-NongVanNguyen (repository riêng tư).

## 1. Docker image

Ứng dụng Express cung cấp `/` và `/health`, phiên bản 2.0.0.
Dockerfile gồm stage cài dependencies và stage production, dùng Node.js 24 Alpine,
`npm ci --omit=dev`, user không phải root (UID 1001) và HEALTHCHECK.

| Image | Kích thước Docker báo cáo |
|---|---:|
| devops-lab8-app:1.0 | 249.017.480 byte (~249 MB) |
| devops-lab8-app:fat | 255.337.186 byte (~255 MB) |

Chênh lệch 6.319.706 byte, khoảng 2,48%. Ứng dụng nhỏ và không có bước biên dịch
nên mức giảm không lớn. Multi-stage loại npm cache khỏi image cuối.
Kích thước nén trên Docker Hub khoảng 60,3 MB; không so trực tiếp số này với dung lượng local.

Đã chạy container đơn lẻ ở cổng 3000 và kiểm tra JSON, health cùng logs.
Minh chứng: `evidence/01-*`, `evidence/02-*`, ảnh 01 và 02.

## 2. Docker Compose

Ba dịch vụ App, Redis và Nginx chạy cùng mạng `lab8_app-network`.
App và Redis có healthcheck; Nginx khởi động sau khi App healthy.
Redis trả `PONG`. Request qua Nginx trả đúng metadata ứng dụng và `status: OK`.

Máy có XAMPP chiếm cổng 80 và dịch vụ Windows chiếm 8088, nên Nginx publish cổng
**18080**, thay cho cổng 80 trong tài liệu. App trực tiếp vẫn ở **3000**.
Theo sample gốc, biến `REDIS_HOST` được cấu hình nhưng mã Express chưa sử dụng Redis;
bài này xác nhận dịch vụ Redis chạy, không tuyên bố đã triển khai chức năng cache.

Minh chứng: `evidence/03-*` và `screenshots/03-compose-ps.png`.

## 3. Docker Hub

Đã push image vào `nguyen263/devops-lab8-app`, bao gồm tag `1.0`, `latest`
và các tag theo số build Jenkins. Tag 1.0 có digest:

```text
sha256:1ef532c229b7f8f50f137c9e314d567dc312b154155fe5959948b1de66cde09a
```

Đã thực hiện `docker pull`, chạy container thử ở cổng 3001, nhận JSON đúng,
sau đó dừng và xóa container thử. Pull chạy trên cùng máy, sử dụng lại layer có sẵn;
đây là phép thử pull/deploy, không phải minh chứng tải từ một máy vật lý khác.

Minh chứng: `evidence/04-*`, `screenshots/04-docker-hub.png`.

## 4. Jenkins CD

Tái sử dụng controller Jenkins Lab7 tại `localhost:8080`; tạo agent `lab8-docker`
có Docker CLI và mount socket. Git checkout từ repository riêng tư qua credential
`github-credentials`; Docker Hub dùng `docker-hub-credentials_1`.

Job: `DevOps-Lab8-CD-Pipeline`.
Sáu stage: Checkout → Docker Build → Docker Scan → Push to Registry → Deploy Container → Verify Deploy.
Build #1 đạt **SUCCESS**, sáu stage đều xanh, thời gian khoảng 249 giây.
Container production publish ở **3002**, `/health` trả `OK`.

Docker Scout không được cài trên agent: stage scan ghi rõ bỏ qua theo tùy chọn của đề.
Stage xanh xác nhận lệnh pipeline đã hoàn tất, không có nghĩa image đã qua quét lỗ hổng.

Minh chứng gốc build #1: `evidence/05-jenkins-stages-build1.json`,
`evidence/05-jenkins-console-build1.txt`. Các kết quả cuối cùng và ảnh được cập nhật sau lượt bonus.

## 5. CI và CD

| Tiêu chí | CI | CD |
|---|---|---|
| Mục đích | Kiểm tra thay đổi tích hợp được | Đưa phiên bản tới môi trường chạy |
| Thao tác | Cài dependencies, build, test | Build image, push, deploy, verify |
| Đầu ra | Artifact và kết quả kiểm thử | Container đang chạy, healthy |
| Lỗi thường gặp | Sai cú pháp hoặc test thất bại | Registry, quyền Docker, cổng hoặc healthcheck |
| Trong bài | Node.js test runner | Docker, Docker Hub, Jenkins |

Bonus `Jenkinsfile.ci-cd` kiểm tra cú pháp và test HTTP trong container Node.js,
sau đó gọi job CD và truyền SHA commit đã kiểm thử. Job không giữ executor trong lúc
đợi CD, tránh deadlock khi agent chỉ có một executor. Lỗi CD được truyền ngược về CI.

Lượt bonus đầu phát hiện tham số SHA chưa có trong môi trường shell của job CD;
đã sửa bằng `withEnv` truyền giá trị đã kiểm tra định dạng từ `params`.
Lịch sử build lỗi được giữ nguyên để có thể xem quá trình khắc phục.

**Kết quả cuối:** CI+CD build #2 **SUCCESS**, gọi CD build #3 **SUCCESS**.
Image được triển khai là `nguyen263/devops-lab8-app:3`; đã kiểm tra `/` và `/health`
tại cổng 3002. Minh chứng: `evidence/05-jenkins-stages-final.json`,
`evidence/05-jenkins-console-final.txt`, `evidence/08-ci-cd-stages.json`,
`evidence/08-ci-cd-console.txt`, ảnh 05 và 08.

## 6. Minh chứng và đóng gói

Ảnh Docker Hub và Jenkins là ảnh chụp trang thật. Ảnh build, image size, Compose và
HTTP là bản hiển thị log/kết quả thực thi đã lưu, có nhãn “Saved execution output”.
Bảng CI/CD là nội dung giải thích, không phải log kiểm thử.

ZIP không chứa `.private`, mật khẩu/token, `.git` hoặc `node_modules`.
Script `scripts/cleanup.ps1` dừng/xóa container Lab8, giữ images và volumes để chạy lại.
Hướng dẫn chạy lại trong `README.md`.

Đã chạy dọn dẹp sau khi lưu ảnh: không còn container Lab8 đang chạy.
Đã xóa App, Redis, Nginx, container production và Jenkins agent của Lab8;
các dịch vụ Lab7 vẫn giữ nguyên. Xem `evidence/09-cleanup.txt` và
`evidence/09-after-cleanup.txt`. Vì đã dọn dẹp, các URL ứng dụng sẽ không phục vụ
cho đến khi khởi động lại theo README; lịch sử build Jenkins vẫn xem được.
