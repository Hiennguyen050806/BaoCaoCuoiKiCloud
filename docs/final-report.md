# BÁO CÁO TỔNG KẾT ĐỒ ÁN MÔN HỌC ĐIỆN TOÁN ĐÁM MÂY (AWS)
## OBSERVABILITY-AS-CODE: DASHBOARDS, ALARMS, AND SLOS DEFINED IN CLOUDFORMATION
*(Định hướng chuyên đề lớn: An SRE Program Based on SLOs — Phase 1)*

---

### THÔNG TIN ĐỒ ÁN
- **Trường:** Đại học Sư phạm Kỹ thuật TP.HCM (HCMUTE)
- **Học phần:** Điện toán Đám mây (Cloud Computing) — Lớp học phần: `261CLCO332779_04`
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** (Nhóm 1 sinh viên — làm độc lập toàn bộ kiến trúc, IaC, kiểm thử và tài liệu)
- **Môi trường triển khai:** AWS Academy Learner Lab — Account ID `4608-2537-8395` (`460825378395`) — Region `us-east-1` (US East — N. Virginia)
- **Mã nguồn công khai (GitHub):** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Demo Video (`<= 10 phút`):** https://drive.google.com/drive/folders/1FiwRhSr5m1CH_SJ3agIvlUORRDr46r0r
- **Thời gian thực hiện:** 4 tuần (`03/12/2026 – 30/12/2026`, tổng thời lượng thực hiện `>= 33.0 giờ`)

---

## MỤC LỤC
1. [Chương 1: Tổng quan bài toán & Mục tiêu Phase 1](#chương-1-tổng-quan-bài-toán--mục-tiêu-phase-1)
2. [Chương 2: Cơ sở lý thuyết SRE — SLI, SLO, Error Budget & Burn-rate](#chương-2-cơ-sở-lý-thuyết-sre--sli-slo-error-budget--burn-rate)
3. [Chương 3: Kiến trúc hệ thống & Lý do lựa chọn thiết kế](#chương-3-kiến-trúc-hệ-thống--lý-do-lựa-chọn-thiết-kế)
4. [Chương 4: Triển khai Hạ tầng dưới dạng Mã (Observability-as-Code)](#chương-4-triển-khai-hạ-tầng-dưới-dạng-mã-observability-as-code)
5. [Chương 5: Bảo mật, Kiểm toán & Tuân thủ AWS Learner Lab](#chương-5-bảo-mật-kiểm-toán--tuân-thủ-aws-learner-lab)
6. [Chương 6: Kiểm thử thực nghiệm & Nghiên cứu so sánh SLI](#chương-6-kiểm-thử-thực-nghiệm--nghiên-cứu-so-sánh-sli)
7. [Chương 7: Quản lý chi phí, Tối ưu hóa & Dọn dẹp tài nguyên](#chương-7-quản-lý-chi-phí-tối-ưu-hóa--dọn-dẹp-tài-nguyên)
8. [Chương 8: Khó khăn thực tế, Bài học kinh nghiệm & Tự đánh giá](#chương-8-khó-khăn-thực-tế-bài-học-kinh-nghiệm--tự-đánh-giá)
9. [Chương 9: Kết luận & Lộ trình phát triển Chuyên đề lớn (Phase 2 & Phase 3)](#chương-9-kết-luận--lộ-trình-phát-triển-chuyên-đề-lớn-phase-2--phase-3)
10. [Appendix A: Tổng hợp Nhật ký Công việc 4 Tuần (Weekly Worklog)](#appendix-a-tổng-hợp-nhật-ký-công-việc-4-tuần-weekly-worklog)
11. [Appendix B: Khai báo sử dụng Công cụ AI (AI Usage Declaration)](#appendix-b-khai-báo-sử-dụng-công-cụ-ai-ai-usage-declaration)

---

## CHƯƠNG 1: TỔNG QUAN BÀI TOÁN & MỤC TIÊU PHASE 1

### 1.1. Bối cảnh và vấn đề thực tế
Trong vận hành hệ thống đám mây truyền thống, đội ngũ kỹ thuật thường cấu hình cảnh báo dựa trên ngưỡng tài nguyên hạ tầng (*Infrastructure-based Alerting*) như CPU > 80%, Memory > 85% hoặc giá trị trung bình (*Average Latency*). Cách tiếp cận này bộc lộ hai hạn chế lớn:
1. **Alert Fatigue (Mệt mỏi vì cảnh báo giả):** Tài nguyên tăng cao nhưng người dùng cuối chưa bị ảnh hưởng vẫn phát sinh hàng loạt cảnh báo.
2. **Điểm mù trải nghiệm người dùng (Blind Spots):** Giá trị trung bình (ví dụ *Average Duration = 227.5ms*) dễ che giấu tình trạng một nhóm người dùng gặp độ trễ rất cao (*Tail Latency p95/p99 = 750.8ms > 500ms*).

Triết lý **Site Reliability Engineering (SRE)** của Google giải quyết bài toán này bằng cách chuyển trọng tâm sang **SLO (Service Level Objectives)**, **Error Budget** và cảnh báo theo tốc độ tiêu thụ ngân sách lỗi (**Multi-Window Burn-rate Alarms**), đồng thời quản lý toàn bộ cấu hình giám sát dưới dạng mã (**Observability-as-Code**).

### 1.2. Mục tiêu và Phạm vi Phase 1 (4 tuần)
Dự án hoàn thiện trọn vẹn **Phase 1** trên **AWS Learner Lab (`us-east-1`)** sử dụng 4 dịch vụ cốt lõi (**CloudWatch, CloudFormation, SNS, Lambda**) kết hợp **S3** và **SSM Parameter Store**:
- **Monitoring Template (CloudFormation IaC):** 2 stack tách biệt (`sre-slo-foundation` và `sre-slo-monitoring`) liên kết chéo bằng `Fn::ImportValue`, tái tạo sạch 100% chỉ bằng 1 lệnh.
- **Sample Serverless Application:** Ứng dụng mẫu trên AWS Lambda (Python 3.12) xuất trực tiếp custom SLI metrics qua **CloudWatch Embedded Metric Format (EMF)** và hỗ trợ tiêm lỗi (`error`) / tiêm độ trễ (`latency`).
- **Availability & Latency SLOs + Multi-Window Burn-rate Alarms:** 6 Metric Math Alarms kết hợp thành 3 Composite Alarms (`ALARM(Long) AND ALARM(Short)`) tích hợp cả `AlarmActions` và `OKActions` (Fast Reset).
- **CloudWatch SLO Dashboard v2:** 9 widgets trực quan hóa SLI, Burn-rate, `% Error Budget Remaining (30 ngày)` và biểu đồ nghiên cứu so sánh *Infra Average Duration vs User-Centric Tail Latency (p95/p99)*.
- **SLO Documentation, Runbook & Security Automation:** Tài liệu vận hành chuẩn hóa (`docs/slo-documentation.md`) và bộ script tự động deploy, kiểm toán bảo mật (`8/8 PASS`), kiểm thử E2E và dọn dẹp sạch tài nguyên với tổng chi phí **`$0.00`**.

---

## CHƯƠNG 2: CƠ SỞ LÝ THUYẾT SRE — SLI, SLO, ERROR BUDGET & BURN-RATE

### 2.1. Đặc tả SLI, SLO và Error Budget (Cửa sổ tuân thủ 30 ngày)

| Thành phần | Availability SLO | Latency SLO |
| :--- | :--- | :--- |
| **Công thức SLI** | `1 - (Errors / Invocations)` | `1 - (SlowRequests / TotalRequests)` với ngưỡng `<= 500ms` |
| **Nguồn Metric CloudWatch** | `AWS/Lambda` (`Errors`, `Invocations`) & `SRE/SampleApp` (`GoodRequests`/`TotalRequests`) | `SRE/SampleApp` (`SlowRequests`, `TotalRequests`, `RequestLatencyMs`) & `AWS/Lambda` (`Duration` p95/p99) |
| **Mục tiêu SLO (30 ngày)** | **99.9%** | **99.0%** |
| **Error Budget (30 ngày)** | **0.1%** (`0.001`) — ~43.2 phút/tháng (100 lỗi / 100k req) | **1.0%** (`0.01`) — ~7.2 giờ/tháng (1,000 req chậm / 100k req) |

### 2.2. Toán học Multi-Window Burn-rate & Cơ chế Fast Reset
- **Tốc độ đốt ngân sách lỗi (Burn-rate):**
  $$\text{BurnRate} = \frac{\text{ErrorRate}}{\text{ErrorBudget}}$$
  Với cửa sổ tuân thủ 30 ngày = `720 giờ`:
  - **Fast Burn (`14.4x`, mức CRITICAL):** Đốt hết **2% Error Budget trong 1 giờ** (`14.4 / 720 = 0.02`). Nếu không xử lý, ngân sách 30 ngày sẽ cạn sau `720 / 14.4 = 50 giờ` (~2 ngày).
  - **Slow Burn (`6.0x`, mức WARNING):** Đốt hết **5% Error Budget trong 6 giờ** (`6.0 × 6 / 720 = 0.05`).
- **Ước lượng `% Error Budget Remaining` (30 ngày) trên Dashboard v2 (Widget #7):**
  $$\text{BudgetRemaining}(\%) = \max\left(0,\ 100 - \frac{\text{BurnRate}_{1h}}{7.2}\right)$$
  *(Ví dụ: khi Burn-rate 1h đạt `14.4x`, hệ thống tiêu thụ đúng `14.4 / 7.2 = 2.0%` ngân sách lỗi 30 ngày, còn lại `98.0%`).*
- **Composite Alarm đa cửa sổ (`ALARM(Long) AND ALARM(Short)`):**
  - Cửa sổ dài (`1h` / `6h`) loại bỏ nhiễu tức thời (giảm Alert Fatigue).
  - Cửa sổ ngắn (`5m` / `30m`) xác nhận sự cố *vẫn đang diễn ra*. Ngay khi khắc phục xong sự cố (sau ~5 phút traffic sạch), cửa sổ ngắn chuyển về `OK` → Composite Alarm lập tức chuyển `ALARM -> OK` (**Fast Reset**) và kích hoạt `OKActions` gửi email phục hồi mà không cần chờ hết cửa sổ `1h`.

---

## CHƯƠNG 3: KIẾN TRÚC HỆ THỐNG & LÝ DO LỰA CHỌN THIẾT KẾ

### 3.1. Sơ đồ kiến trúc tổng thể Phase 1
*(File nguồn chỉnh sửa: `docs/architecture.drawio`; mô tả chi tiết & Mermaid: `docs/architecture.md`)*

![Architecture Diagram](../evidence/week1/07-architecture-diagram.png)
*Hình 3.1: Kiến trúc tổng thể hệ thống SRE SLO Monitoring (phiên bản mở rộng đầy đủ 16 tài nguyên CloudFormation cập nhật trong `docs/architecture.drawio` bản v2).*

### 3.2. Kiểm kê 16 tài nguyên CloudFormation
1. **Stack 1 — `sre-slo-foundation` (`infra/foundation.yaml`, 4 tài nguyên):**
   - `ArtifactsBucket` (`AWS::S3::Bucket`): AES256, Versioning, Block Public Access 4/4, Lifecycle 30 ngày.
   - `ArtifactsBucketTlsPolicy` (`AWS::S3::BucketPolicy`): `DenyInsecureTransport` chặn mọi kết nối không HTTPS.
   - `SloAlertTopic` (`AWS::SNS::Topic`) & `SloAlertEmailSubscription` (`AWS::SNS::Subscription`): Export `SloAlertTopicArn` cho Stack 2.
2. **Stack 2 — `sre-slo-monitoring` (`infra/monitoring.yaml`, 12 tài nguyên):**
   - `SloConfigParameter` (`AWS::SSM::Parameter`): `/sre-slo-monitoring/dev/slo-config`.
   - `SampleAppLogGroup` (`AWS::Logs::LogGroup`): `RetentionInDays: 7`.
   - `SampleAppFunction` (`AWS::Lambda::Function`): Python 3.12, 128MB, tái sử dụng động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'`.
   - **6 Metric Math Alarms** + **3 Composite Alarms** (gắn `AlarmActions` & `OKActions` qua `Fn::ImportValue`).
   - `SloDashboard` (`AWS::CloudWatch::Dashboard`): CloudWatch Dashboard v2 (9 widgets).

### 3.3. Quyết định kiến trúc (Design Rationale)
- **Serverless (Lambda) thay cho EC2 + ALB:** Không tốn phí cố định theo giờ, không dùng EC2/EBS (tuân thủ tuyệt đối hạn mức Learner Lab), dễ nhân bản và dọn sạch bằng `delete-stack`.
- **Không gắn Lambda vào Private Subnet của VPC:** Tránh phải tạo NAT Gateway (~`$0.045/giờ` + phí data transfer) và giảm độ trễ cold-start; Default VPC (`vpc-013ac4d4e7bffd562`) vẫn được khảo sát đầy đủ ở Tuần 1.
- **CloudWatch EMF thay cho `PutMetricData` SDK:** Giảm độ trễ xử lý của Lambda, loại bỏ phụ thuộc gọi API mạng ngoài luồng chính và tự động đồng bộ log + metric.

---

## CHƯƠNG 4: TRIỂN KHAI HẠ TẦNG DƯỚI DẠNG MÃ (OBSERVABILITY-AS-CODE)

### 4.1. Cấu trúc mã nguồn & Bộ công cụ tự động hóa
- **Hạ tầng IaC:** `infra/foundation.yaml`, `infra/monitoring.yaml`.
- **Ứng dụng mẫu & sinh tải:** `src/sample_app.py`, `src/traffic_generator.py`, `tests/test_sample_app.py` (4/4 unit tests pass).
- **Kiểm chứng tĩnh trước deploy:** `scripts/validate_templates.py` tự động kiểm tra cú pháp YAML, cấm khai báo `AWS::IAM::Role`/`User`, bắt buộc `LabRole`, xác minh Mandatory Tags (cả dạng List và dạng Map cho SSM Parameter), kiểm tra công thức Metric Math và cấu trúc JSON của Dashboard.
- **Vòng đời tự động hóa trên AWS CloudShell:**
  - `bash scripts/deploy_all.sh`: Kiểm chứng tĩnh → deploy tuần tự `sre-slo-foundation` → `sre-slo-monitoring` (idempotent, in đủ 7 Stack Outputs).
  - `bash scripts/security_audit.sh`: Tự động kiểm toán 8 tiêu chí bảo mật trực tiếp qua AWS CLI.
  - `bash scripts/run_week3_e2e.sh [trigger|recover|status]`: Tự động tiêm lỗi/độ trễ → kiểm chứng `ALARM` → gửi traffic sạch phục hồi → kiểm chứng `ALARM -> OK`.
  - `bash scripts/cleanup_all.sh [--include-foundation]`: Xóa đúng thứ tự phụ thuộc (`monitoring` → làm rỗng S3 → `foundation`).

### 4.2. Xử lý các điểm kỹ thuật chuyên sâu trong CloudWatch Metric Math
1. **Metric thưa (Sparse Metrics):** Khi Lambda chạy ổn định không có lỗi, `AWS/Lambda Errors` không có điểm dữ liệu khiến biểu thức chia tỷ lệ lỗi bị `INSUFFICIENT_DATA`. Giải pháp: bọc `FILL(m1, 0)` cho toàn bộ chuỗi đếm lỗi.
2. **Lỗi trộn kiểu trong hàm `MAX` trên Dashboard v2:** Trong thực tế Tuần 3, CloudWatch báo lỗi `Unsupported operand type(s) for MAX: 'Array(Scalar, TimeSeries)'` khi viết `MAX([0, e_araw])`. Giải pháp đã vá (commit `387138e`): dùng biểu thức `IF` lồng nhau `IF(ai > 0, IF(e_araw > 0, e_araw, 0), 100)`.

---

## CHƯƠNG 5: BẢO MẬT, KIỂM TOÁN & TUÂN THỦ AWS LEARNER LAB

Kết quả chạy thực tế `bash scripts/security_audit.sh` trên AWS CloudShell (`2026-12-25 14:04:46 UTC`, Account `460825378395`, `us-east-1`) đạt **8 PASSED, 0 FAILED**:

| STT | Hạng mục bảo mật & tuân thủ | Triển khai bằng CloudFormation IaC | Kết quả kiểm toán |
| :---: | :--- | :--- | :---: |
| 1 | **Mã hóa At-Rest (S3)** | `SSEAlgorithm: AES256` trên `ArtifactsBucket` | **PASS** |
| 2 | **Chặn truy cập công khai (S3)** | `PublicAccessBlockConfiguration` bật đủ 4/4 cờ `true` | **PASS** |
| 3 | **Mã hóa In-Transit (S3)** | `ArtifactsBucketTlsPolicy` (`DenyInsecureTransport`, `aws:SecureTransport: false`) | **PASS** |
| 4 | **Bảo vệ dữ liệu (S3 Versioning)** | `VersioningConfiguration: Enabled` + Lifecycle xóa bản cũ sau 30 ngày | **PASS** |
| 5 | **IAM Least-Privilege / Learner Lab** | Zero custom IAM Role/User; dùng động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` | **PASS** |
| 6 | **Kiểm soát lưu trữ Log** | `SampleAppLogGroup` đặt `RetentionInDays: 7` | **PASS** |
| 7 | **Quản lý cấu hình tập trung** | Lưu chính sách SLO tại SSM Parameter Store `/sre-slo-monitoring/dev/slo-config` | **PASS** |
| 8 | **Mandatory Tagging & Secrets Hygiene** | Gắn 5 tags (`Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`); `.gitignore` chặn `.aws/`, `*.pem`, `.env` | **PASS** |

---

## CHƯƠNG 6: KIỂM THỬ THỰC NGHIỆM & NGHIÊN CỨU SO SÁNH SLI

### 6.1. Kết quả kiểm thử thành phần & End-to-End (Tuần 2–4)
| Kịch bản kiểm thử | Hành động thực thi | Kết quả quan sát thực tế trên AWS | Trạng thái |
| :--- | :--- | :--- | :---: |
| **1. Unit & Static Validation** | `validate_templates.py` + `unittest` | 2/2 template PASS; 4/4 unit tests (`normal`/`error`/`latency`) OK | **PASS** |
| **2. Clean IaC Rebuild** | `cleanup_all.sh --include-foundation` → `deploy_all.sh` | Xóa sạch và dựng mới 100% 2 stacks với đủ 7 Outputs | **PASS** |
| **3. Baseline (`normal`)** | Gọi Lambda mode `normal` (~60ms) | Xuất 6 EMF metrics vào `SRE/SampleApp`; 9/9 alarms ở trạng thái `OK` | **PASS** |
| **4. Fault & Latency Injection (`trigger`)** | Tiêm lỗi 5xx + độ trễ ~750ms (`> 500ms`) | Availability Burn-rate đạt **`125x`** (`>> 14.4x`), Latency Burn-rate đạt **`25x`** (`>> 14.4x`); 9/9 alarms chuyển `ALARM`; nhận email `[CRITICAL]` từ SNS lúc `14:50` | **PASS** |
| **5. Fast Reset Recovery (`recover`)** | Gửi 30 request `normal` sạch lỗi (~5 phút) | Alarm cửa sổ ngắn `5m` và Composite Alarm `latency-fast-burn-critical-dev` chuyển ngay về **`OK`** lúc `14:11:01 UTC` dù cửa sổ `1h` vẫn `ALARM`; nhận email phục hồi **`OK:`** trong Gmail lúc `21:11` | **PASS** |
| **6. Dashboard v2 Widget #7 Fix (Tuần 4)** | Deploy bản vá `IF` lồng nhau + kiểm tra Widget #7 | Hết hoàn toàn lỗi `MAX` trên Dashboard v2; 4/6 Availability alarms kích hoạt (`Burn-rate = 71.43x`), Widget #8 đo được `Infra Avg = 156.39ms` vs `User-Centric p95/p99 = 740.09–749.84ms` (`evidence/week4/01-dashboard-v2-widget7-fixed.png`) | **PASS** |

### 6.2. Nghiên cứu: Lựa chọn SLI phản ánh sát trải nghiệm người dùng cuối
- **Câu hỏi nghiên cứu (Research Question):** *Giữa chỉ số hạ tầng truyền thống (Lambda Average Duration) và chỉ số hướng người dùng (Tail Latency `p95`/`p99` kết hợp đếm tỷ lệ `SlowRequests > 500ms`), loại SLI nào phát hiện chính xác hơn sự suy giảm trải nghiệm người dùng cuối?*
- **Phương pháp thực nghiệm trên AWS:** Chạy tải hỗn hợp qua `traffic_generator.py` trong đó phần lớn request phản hồi bình thường (~60ms) và một nhóm request bị suy giảm độ trễ (~750ms, vượt ngưỡng SLO 500ms), đo đồng thời 2 loại chỉ số trên Widget #8 của CloudWatch Dashboard v2.
- **Kết quả đo đạc thực tế (Minh chứng `evidence/week3/06-cloudwatch-dashboard-v2.png`):**
  - **Infra Average Duration:** Chỉ đạt **`227.5 ms`** — thấp hơn rất nhiều so với ngưỡng `500 ms` → nếu đặt cảnh báo theo giá trị trung bình, hệ thống sẽ **bỏ sót hoàn toàn sự cố** (False Negative).
  - **User-Centric Tail Latency (`p95`/`p99`) & `SlowRequests`:** Nhảy vọt lên **`750.8 ms`** (`> 500 ms`), đẩy Latency Burn-rate lên **`25x`** (`> 14.4x`) và lập tức kích hoạt Composite Alarm gửi email cảnh báo cho người vận hành.
- **Kết luận nghiên cứu:** Chỉ số phân vị đuôi (`p95`/`p99`) kết hợp đếm tỷ lệ request vi phạm ngưỡng SLO qua EMF phản ánh sát thực tế trải nghiệm người dùng cuối hơn hẳn chỉ số trung bình tầng hạ tầng.

---

## CHƯƠNG 7: QUẢN LÝ CHI PHÍ, TỐI ƯU HÓA & DỌN DẸP TÀI NGUYÊN

### 7.1. Theo dõi chi phí qua 4 tuần trên AWS Learner Lab
| Tuần | Tài nguyên triển khai | Chi phí phát sinh | Biện pháp tối ưu & Dọn dẹp |
| :---: | :--- | :---: | :--- |
| **Tuần 1** | CloudFormation `sre-slo-foundation` (S3 + SNS) | **`$0.00`** (`Used $0 of $50`) | Serverless, 0 EC2/EBS, kiểm tra Billing cuối phiên |
| **Tuần 2** | Thêm `sre-slo-monitoring` (Lambda, 9 Alarms, Dashboard v1) | **`$0.00`** (`Forecast: $0.00`) | LogGroup retention 7 ngày, nằm trong Free Tier, xóa monitoring stack sau phiên test |
| **Tuần 3** | Nâng cấp S3 TLS, SSM Parameter Store, Dashboard v2 | **`$0.00`** (`Forecast: $0.00`) | Dùng `cleanup_all.sh` tự động xóa stack cuối phiên |
| **Tuần 4** | Final E2E Test, EC2 Cost Benchmark (`9 × m5.large`), Billing Audit & Full Cleanup | **`$1.48`** *(Dec 2026 — EC2 benchmark; Serverless = `$0.00`; Jan 2027 MTD = `$0.00`)* | Terminate 9/9 EC2 + `cleanup_all.sh --include-foundation` xóa sạch 100% 2 stacks trước khi End Lab (`evidence/week4/02..04`) |

- **Phân tích định lượng tối ưu chi phí (EC2 vs Serverless):** Trong phiên thực nghiệm Tuần 4 (`31/12/2026`), chỉ riêng việc vận hành cụm 9 instances EC2 `m5.large` trong chưa đầy 2 giờ đã tiêu tốn **`$1.48`** (`~2.96%` ngân sách `$50` của Learner Lab; tương đương `~$622/tháng` nếu chạy 24/7). Ngược lại, toàn bộ kiến trúc **Serverless Observability-as-Code** của dự án (Lambda + CloudWatch EMF + 9 Alarms + Dashboard v2 + SNS + S3 + SSM) duy trì chi phí **`$0.00`** xuyên suốt cả 4 tuần — chứng minh định lượng hiệu quả vượt trội về tối ưu chi phí.

### 7.2. Nguyên tắc tối ưu hóa chi phí áp dụng
1. **Kiến trúc 100% Serverless (0 EC2, 0 NAT Gateway, 0 EBS):** Triệt tiêu hoàn toàn chi phí cố định theo giờ.
2. **CloudWatch Logs Retention = 7 ngày & S3 Lifecycle = 30 ngày:** Không để log hoặc phiên bản artifact cũ tích tụ chi phí lưu trữ.
3. **Automation Cleanup (`scripts/cleanup_all.sh`):** Bảo đảm xóa đúng thứ tự phụ thuộc (`sre-slo-monitoring` → làm rỗng `ArtifactsBucket` → `sre-slo-foundation`), tránh lỗi xóa stack bị kẹt do `Export` hoặc S3 bucket không rỗng.

---

## CHƯƠNG 8: KHÓ KHĂN THỰC TẾ, BÀI HỌC KINH NGHIỆM & TỰ ĐÁNH GIÁ

| Vấn đề gặp phải thực tế trên AWS | Nguyên nhân kỹ thuật | Cách khắc phục đã áp dụng |
| :--- | :--- | :--- |
| `AWS::CloudWatch::Dashboard` lỗi khi gắn thuộc tính `Tags` | CloudFormation không hỗ trợ thuộc tính `Tags` trên tài nguyên Dashboard | Gỡ `Tags` khỏi Dashboard, thêm luật kiểm tra tự động trong `validate_templates.py` |
| `AWS::SSM::Parameter` lỗi định dạng `Tags` | SSM Parameter yêu cầu `Tags` dạng Key-Value Map thay vì mảng `{Key, Value}` | Khai báo dạng Map và bổ sung `MAP_TAG_RESOURCE_TYPES` vào validator |
| Lambda mode `error` bị mất log EMF | `raise RuntimeError` thoát tiến trình trước khi bộ đệm `stdout` xả log | Gọi `print(json.dumps(emf_payload), flush=True)` trước khi `raise` |
| Metric `AWS/Lambda Errors` thưa gây `INSUFFICIENT_DATA` | Khi không có lỗi, CloudWatch không ghi điểm dữ liệu `0` | Dùng hàm `FILL(m1, 0)` trong biểu thức Metric Math |
| Widget #7 trên Dashboard v2 báo lỗi `Unsupported operand type(s) for MAX` | CloudWatch Metric Math không cho trộn hằng số scalar `0` với `TimeSeries` trong `MAX([...])` | Thay bằng biểu thức `IF` lồng nhau (`IF(e_araw > 0, e_araw, 0)`) và kiểm chứng lại |

---

## CHƯƠNG 9: KẾT LUẬN & LỘ TRÌNH PHÁT TRIỂN CHUYÊN ĐỀ LỚN (PHASE 2 & PHASE 3)

### 9.1. Kết luận Phase 1
Dự án đã hoàn thành đầy đủ 100% mục tiêu **Phase 1** trong 4 tuần: xây dựng thành công bộ mẫu **Observability-as-Code** tuân thủ chặt chẽ mọi ràng buộc của AWS Learner Lab, đạt kiểm toán bảo mật **8/8 PASS**, kiểm chứng thực tế vòng đời cảnh báo **Multi-Window Burn-rate (`ALARM` → `OK` Fast Reset)** qua Amazon SNS, chứng minh thực nghiệm ưu thế của **User-Centric Tail SLI** so với chỉ số trung bình hạ tầng, và duy trì tổng chi phí **`$0.00`**.

### 9.2. Lộ trình mở rộng tái sử dụng IaC Phase 1
- **Phase 2 (Automated Error Budget Reporting):** Tái sử dụng trực tiếp `SloConfigParameter` (SSM), `ArtifactsBucket` (S3) và `SloAlertTopic` (SNS Export) từ Phase 1; bổ sung **Amazon EventBridge Scheduler** + **Lambda Reporter** định kỳ hằng tuần/tháng truy vấn CloudWatch Metric Math, tạo báo cáo tiêu thụ Error Budget (JSON/HTML) lưu vào S3 và gửi tóm tắt qua SNS.
- **Phase 3 (Release-Freeze Policy):** Xây dựng cổng kiểm soát tự động trong pipeline CI/CD (GitHub Actions / CodePipeline) đọc trạng thái Error Budget còn lại từ SSM/CloudWatch; khi ngân sách lỗi cạn kiệt (`<= 0%`), hệ thống tự động chặn triển khai tính năng mới (*Release Freeze*) và chỉ cho phép phát hành các bản vá độ tin cậy (*Reliability Fixes*) cho đến khi ngân sách phục hồi.

---

## APPENDIX A: TỔNG HỢP NHẬT KÝ CÔNG VIỆC 4 TUẦN (WEEKLY WORKLOG)
*(Yêu cầu tối thiểu: `>= 8.0 giờ/tuần` cho mỗi sinh viên)*

| Tuần | Thời gian | Vai trò | Tóm tắt công việc chính | Số giờ | Minh chứng chính |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **Tuần 1** | 03–12/12/2026 | Architect / IaC / Foundation | Nghiên cứu 4 dịch vụ AWS & Learner Lab; thiết kế kiến trúc & SLO v1; kiểm tra `LabRole` & Default VPC; triển khai `sre-slo-foundation` (S3 + SNS + 5 Tags) | **8.0h** | `docs/week1-report.md`, `evidence/week1/` (7 ảnh), `infra/foundation.yaml` |
| **Tuần 2** | 13–20/12/2026 | Serverless Dev / Monitoring | Lập trình Sample Lambda App (EMF), traffic generator, 4 unit tests; viết `infra/monitoring.yaml` (12 tài nguyên, 9 alarms, Dashboard v1); kiểm thử 3 kịch bản trên AWS CloudShell & nhận email `ALARM` | **8.5h** | `docs/week2-report.md`, `evidence/week2/` (8 ảnh), `infra/monitoring.yaml`, `src/` |
| **Tuần 3** | 21–27/12/2026 | DevSecOps / Automation / E2E | Hardening bảo mật (S3 TLS Policy, SSM Parameter Store), Dashboard v2 (9 widgets), 4 script tự động hóa; chạy rebuild sạch, `security_audit.sh` (`8/8 PASS`), test phục hồi `ALARM -> OK` & email `OK:`; sửa lỗi Metric Math Widget #7 | **8.5h** | `docs/week3-report.md`, `evidence/week3/` (7 ảnh), `scripts/*.sh`, `docs/slo-documentation.md` |
| **Tuần 4** | 28–30/12/2026 | QA / Cost Audit / Documentation | Cập nhật sơ đồ kiến trúc cuối kỳ v2, kiểm thử xác minh bản vá Widget #7 trên AWS, kiểm tra chi phí tổng kết (Cost Explorer), dọn dẹp sạch 100% tài nguyên, biên soạn Final Report & quay Demo Video `<= 10 phút` | **8.5h** | `docs/final-report.md`, `docs/week4-report.md`, `docs/architecture.drawio`, `evidence/week4/` (4 ảnh), Demo Video |
| **Tổng cộng** | **4 tuần** | **Cá nhân (Nguyễn Lê Minh Hiển — 24110015)** | **Hoàn thành 100% Phase 1 đúng tiến độ & chi phí `$0.00`** | **33.5h** | **Đạt yêu cầu (`>= 8.0h/tuần` ở cả 4 tuần)** |

---

## APPENDIX B: KHAI BÁO SỬ DỤNG CÔNG CỤ AI (AI USAGE DECLARATION)

| Tuần / Hạng mục | Công cụ AI sử dụng | Nội dung AI hỗ trợ | Cách sinh viên tự kiểm chứng, chạy thật & điều chỉnh |
| :--- | :--- | :--- | :--- |
| **Tuần 1:** `foundation.yaml`, `architecture.drawio`, `slo-design-v1.md` | Antigravity (Gemini) | Gợi ý cấu trúc CloudFormation tuân thủ `LabRole`, công thức Burn-rate SRE chuẩn Google | Tự kiểm tra `LabRole` & Default VPC trên AWS Console, tự deploy stack `sre-slo-foundation` đạt `CREATE_COMPLETE`, xác nhận email SNS và chụp 7 ảnh minh chứng thực tế |
| **Tuần 2:** `sample_app.py`, `monitoring.yaml`, `validate_templates.py` | Antigravity (Gemini) | Hỗ trợ sinh code EMF JSON, Metric Math Alarms (`FILL`) và Dashboard JSON | Tự chạy `unittest` (4/4 OK), deploy thật stack `sre-slo-monitoring` trên AWS, chạy 3 kịch bản test trên CloudShell, xử lý lỗi `Tags` của Dashboard và xác nhận 7/9 alarms + email cảnh báo thật |
| **Tuần 3:** S3 TLS Policy, SSM Parameter, Dashboard v2, 4 script `.sh` | Antigravity (Gemini) | Hỗ trợ viết 4 script tự động hóa, S3 BucketPolicy và SLO Runbook v2 | Tự chạy rebuild sạch trên AWS CloudShell, xác nhận `security_audit.sh` (`8/8 PASS`), test phục hồi `ALARM -> OK` nhận email `OK:`, tự phát hiện lỗi `MAX([0, TimeSeries])` trên Dashboard thật và sửa sang `IF` lồng nhau |
| **Tuần 4:** `final-report.md`, `demo-and-defense-script.md`, `architecture.drawio` v2 | Antigravity (Gemini) | Hỗ trợ tổng hợp cấu trúc báo cáo 9 chương, cập nhật sơ đồ v2 và kịch bản demo | Tự rà soát đối chiếu toàn bộ số liệu thực nghiệm, tự chạy phiên kiểm thử & cleanup cuối cùng trên AWS, tự quay Demo Video và sẵn sàng giải thích từng dòng code/cấu hình khi vấn đáp |
