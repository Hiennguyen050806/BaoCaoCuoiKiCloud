# Tài liệu Chính sách SLO & Quy trình Phản ứng Cảnh báo (SLO Documentation & Runbook)

> **Đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation  
> **Phiên bản:** v2.0 (Tuần 3 — Integration, Security Hardening & Automation)  
> **Cấu hình tập trung:** AWS SSM Parameter Store `/sre-slo-monitoring/dev/slo-config`  
> **Tài khoản / Region:** AWS Learner Lab `4608-2537-8395` (`us-east-1`)

---

## 1. Chính sách SLI / SLO / Error Budget (Cửa sổ 30 ngày)

| Loại SLO | Công thức SLI | Nguồn Metric CloudWatch | Mục tiêu SLO | Error Budget (30 ngày) |
| :--- | :--- | :--- | :---: | :---: |
| **Availability** | `1 - (Errors / Invocations)` | `AWS/Lambda` (`Errors`, `Invocations`) & `SRE/SampleApp` (`GoodRequests`/`TotalRequests`) | **99.9%** | **0.1%** (~43.2 phút / 100 lỗi trên 100k req) |
| **Latency** | `1 - (SlowRequests / TotalRequests)` với ngưỡng `<= 500ms` | `SRE/SampleApp` (`SlowRequests`, `TotalRequests`, `RequestLatencyMs`) & `AWS/Lambda` (`Duration` p95/p99) | **99.0%** | **1.0%** (~7.2 giờ / 1,000 req chậm trên 100k req) |

---

## 2. Cấu hình Multi-Window Burn-rate Alarms & Cơ chế Phục hồi nhanh

Toàn bộ 9 alarms được khai báo dưới dạng mã trong `infra/monitoring.yaml` sử dụng **CloudWatch Metric Math** với hàm `FILL(m1, 0)` (xử lý metric thưa khi có 0 lỗi) và kết hợp theo cặp cửa sổ bằng **Composite Alarm (`ALARM(Long) AND ALARM(Short)`)**:

| Composite Alarm | Mức độ | Burn-rate | Cửa sổ dài / ngắn | Budget đốt | Hành động (`AlarmActions` & `OKActions`) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `sre-slo-monitoring-avail-fast-burn-critical-dev` | **CRITICAL** | **14.4x** | `1h` & `5m` | 2% / 1h | Gửi SNS Email `[CRITICAL]` khi vào `ALARM` và `[OK]` khi phục hồi |
| `sre-slo-monitoring-avail-slow-burn-warning-dev` | **WARNING** | **6.0x** | `6h` & `30m` | 5% / 6h | Gửi SNS Email `[WARNING]` khi vào `ALARM` và `[OK]` khi phục hồi |
| `sre-slo-monitoring-latency-fast-burn-critical-dev` | **CRITICAL** | **14.4x** | `1h` & `5m` | 2% / 1h | Gửi SNS Email `[CRITICAL]` khi vào `ALARM` và `[OK]` khi phục hồi |

**Ưu điểm vận hành của cặp cửa sổ (`ALARM(Long) AND ALARM(Short)`):**
- **Giảm cảnh báo giả (Alert Fatigue):** Cửa sổ dài đảm bảo lỗi đủ nghiêm trọng; cửa sổ ngắn xác nhận sự cố *vẫn đang diễn ra*.
- **Thời gian phục hồi nhanh (Fast Reset):** Khi sự cố đã được khắc phục (traffic trở lại bình thường ~5 phút), alarm cửa sổ ngắn `5m` chuyển về `OK` → Composite Alarm lập tức chuyển `ALARM -> OK` và gửi email phục hồi mà không cần chờ hết cửa sổ `1h`.

---

## 3. Quy trình Phản ứng Sự cố (Incident Response Runbook)

### 3.1. Khi nhận email `[CRITICAL] avail-fast-burn-critical-dev`
1. **Xác nhận phạm vi:** Mở CloudWatch Dashboard `sre-slo-monitoring-slo-dashboard-dev`, kiểm tra widget *Availability Burn-rate (5m)* và *Request Outcomes Breakdown* (`BadRequests`).
2. **Truy vết nguyên nhân gốc:** Mở CloudWatch Log Group `/aws/lambda/sre-slo-monitoring-sample-app-dev`, lọc theo từ khóa `CloudWatchMetrics` hoặc `ERROR` để xác định loại ngoại lệ (vd: `RuntimeError` / 5xx).
3. **Khắc phục & Xác minh phục hồi:** Dừng nguồn gây lỗi hoặc rollback cấu hình Lambda, chạy kiểm thử baseline (`bash scripts/run_week3_e2e.sh recover`) và xác nhận Composite Alarm chuyển về `OK` sau ~5 phút kèm email phục hồi SNS.

### 3.2. Khi nhận email `[CRITICAL] latency-fast-burn-critical-dev`
1. **Đối chiếu Tail Latency:** Mở Dashboard v2 xem widget *Research Comparison: Infra Average Duration vs User-Centric Tail (p95 / p99)* để kiểm tra mức vượt ngưỡng `500ms`.
2. **Phân tích nguyên nhân:** Kiểm tra log EMF (`SlowRequests=1`, `RequestLatencyMs`) xem độ trễ do cold-start, bottleneck bên trong hàm, hay cấu hình tiêm độ trễ.
3. **Khắc phục:** Tối ưu memory/code hoặc điều chỉnh cấu hình, sau đó chạy baseline xác nhận `p95`/`p99 <= 500ms` và Composite Alarm trở về `OK`.

---

## 4. Tóm tắt Bảo mật & Tuân thủ AWS Learner Lab (Security Hardening)

| Hạng mục bảo mật | Biện pháp áp dụng bằng CloudFormation (IaC) | Cách kiểm toán tự động (`scripts/security_audit.sh`) |
| :--- | :--- | :--- |
| **IAM Least-Privilege / Learner Lab** | Không tạo mới bất kỳ `AWS::IAM::Role`/`User` nào; tái sử dụng động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` trong template (tự phân giải theo Account ID khi deploy, không hard-code) | `aws lambda get-function-configuration` + `scripts/validate_templates.py` |
| **Mã hóa dữ liệu lưu trữ (At Rest)** | S3 Bucket bật `SSEAlgorithm: AES256` & Versioning + Lifecycle xóa phiên bản cũ sau 30 ngày | `aws s3api get-bucket-encryption`, `get-bucket-versioning` |
| **Mã hóa truyền tải (In Transit)** | S3 Bucket Policy `DenyInsecureTransport` chặn mọi truy cập không dùng HTTPS (`aws:SecureTransport: false`) | `aws s3api get-bucket-policy` |
| **Chặn truy cập công khai** | S3 bật đủ 4 cờ `PublicAccessBlockConfiguration` (`true`) | `aws s3api get-public-access-block` |
| **Quản lý cấu hình tập trung** | Lưu chính sách SLO tại **AWS SSM Parameter Store** (`/sre-slo-monitoring/dev/slo-config`), không hard-code credentials/secrets | `aws ssm get-parameter` + `.gitignore` chặn `.aws/`, `*.pem`, `.env` |
| **Kiểm soát chi phí Logs & Tagging** | CloudWatch LogGroup đặt `RetentionInDays: 7`; gắn đủ 5 tags (`Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`) trên toàn bộ tài nguyên hỗ trợ tag | `aws logs describe-log-groups`, `aws cloudformation describe-stacks` |

---

## 5. Công thức Error Budget còn lại (30 ngày) & So sánh Nghiên cứu: Infra SLI vs User-Centric SLI
- **Widget #7 (*Estimated 30-Day Error Budget Remaining %*):** Với cửa sổ tuân thủ 30 ngày = `720 giờ`, nếu hệ thống đốt Error Budget với tốc độ `BurnRate` trong 1 giờ thì lượng budget tiêu thụ là `BurnRate / 720` = `(BurnRate / 7.2)%`. Trong CloudWatch Metric Math, do hàm `MAX([...])` không cho trộn hằng số scalar `0` với `TimeSeries`, công thức được viết bằng `IF` lồng nhau: `e_araw = 100 - BurnRate_1h / 7.2` và `e_abudget = IF(ai > 0, IF(e_araw > 0, e_araw, 0), 100)` (ví dụ: ở mức Fast Burn `14.4x` trong 1 giờ sẽ tiêu thụ đúng `14.4 / 7.2 = 2.0%` ngân sách lỗi 30 ngày, còn lại `98.0%`).
- **Widget #8 (*Research Comparison*):** Cho phép quan sát trực tiếp sự khác biệt giữa:
- **SLI tầng hạ tầng (Lambda Average Duration):** Khi chỉ 10–20% request bị chậm (750ms) còn lại bình thường (60ms), giá trị trung bình (`Average`) vẫn nằm quanh ~130–200ms (**dưới ngưỡng 500ms**), dễ che giấu trải nghiệm kém của nhóm người dùng cuối.
- **SLI hướng người dùng (`SRE/SampleApp` SlowRequests & `p95`/`p99` Tail Latency):** Ngay lập tức phản ánh chính xác tỷ lệ người dùng bị chậm (`p95`/`p99` nhảy lên `751ms > 500ms`), kích hoạt Burn-rate Alarm kịp thời trước khi cạn Error Budget.
