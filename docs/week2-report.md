# BÁO CÁO TIẾN ĐỘ TUẦN 2 — CORE IMPLEMENTATION & COMPONENT TESTING

## THÔNG TIN CHUNG
- **Tên đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation *(Phase 1 — Tuần 2: Triển khai hạ tầng lõi, Sample App, Burn-rate Alarms & Kiểm thử thành phần)*
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** — Vai trò: Cloud Architect, Serverless Developer, CloudFormation IaC & Component Testing
- **Lớp học phần:** `261CLCO332779_04` | **GVHD:** TS. Huỳnh Xuân Phụng
- **AWS Learner Lab:** Account ID `4608-2537-8395` (`460825378395`) — Region `us-east-1` (US East — N. Virginia)
- **Public GitHub Repository:** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Khung thời gian Tuần 2:** `13/12/2026 – 20/12/2026`

---

## 1. NHẬT KÝ CÔNG VIỆC TUẦN 2 (APPENDIX A — WEEKLY WORKLOG)

| Ngày | Công việc thực hiện | Số giờ | Dịch vụ / Tài nguyên AWS | Minh chứng (Link / File) | Vấn đề gặp phải & Cách xử lý |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 18–19/12/2026 | Lập trình Sample Lambda App hỗ trợ 3 chế độ (`normal`/`error`/`latency`) xuất CloudWatch EMF, viết traffic generator (Python & Bash) và 4 unit tests cục bộ | 2.5h | AWS Lambda (Python 3.12), CloudWatch EMF (`SRE/SampleApp`) | `src/sample_app.py`, `src/traffic_generator.py`, `scripts/run_week2_tests.sh`, `tests/test_sample_app.py` (commit `3eb2b41`) | Nếu raise exception trong mode `error` trước khi flush stdout sẽ mất log EMF -> gọi `print(..., flush=True)` trước khi raise; chạy tuần tự để luôn dưới giới hạn 10 concurrency của Learner Lab |
| 19–20/12/2026 | Xây dựng CloudFormation stack cốt lõi `infra/monitoring.yaml` (12 tài nguyên: LogGroup, Lambda dùng `LabRole`, 6 Metric Math Alarms, 3 Composite Alarms, Dashboard v1) và nâng cấp validator `scripts/validate_templates.py` | 2.5h | CloudFormation (`sre-slo-monitoring`), Lambda, CloudWatch Alarms/Composite/Dashboard, SNS (`Fn::ImportValue`) | `infra/monitoring.yaml`, `scripts/validate_templates.py` (commit `1e3cc5d` — pass 2/2 template) | (1) `AWS::CloudWatch::Dashboard` không hỗ trợ `Tags` -> bỏ thuộc tính `Tags` ở Dashboard và kiểm tra tự động trong validator; (2) Metric `AWS/Lambda Errors` thưa khi có 0 lỗi -> dùng `FILL(m1, 0)` trong Metric Math |
| 20/12/2026 | Triển khai thực tế stack `sre-slo-monitoring` trên AWS Learner Lab (`us-east-1`), chạy 3 kịch bản test trên AWS CloudShell (`normal`, `error`, `latency`), kiểm chứng 7/9 alarms chuyển `In alarm`, nhận email cảnh báo thật qua SNS, kiểm tra Dashboard & chi phí | 2.0h | CloudFormation, Lambda (`LabRole`), CloudShell, CloudWatch Logs/Alarms/Dashboard, SNS, Billing | 8 ảnh `evidence/week2/01..08` | Chạy `bash scripts/run_week2_tests.sh` trực tiếp trên **AWS CloudShell** tại `us-east-1` để không cần cấu hình credentials cục bộ; chờ ~2–3 phút sau khi chạy kịch bản để cả cửa sổ 5m & 1h đồng thời kích hoạt Composite Alarm |
| 20/12/2026 | Hoàn thiện `README.md`, `docs/week2-report.md`, kiểm tra 8 ảnh minh chứng (Account ID, Region, timestamp), đẩy toàn bộ lên GitHub công khai và nộp báo cáo trực tiếp trên website | 1.5h | Git / GitHub, CloudFormation documentation | `README.md`, `docs/week2-report.md`, `evidence/week2/README.md` (commit `427e18b` + commit minh chứng) | Kiểm soát `.gitignore` không đẩy file tạm/credentials; giữ nguyên ảnh gốc không cắt sửa đúng yêu cầu Rubric |
| **Tổng cộng** | | **8.5h** | | **Đạt yêu cầu (`>= 8.0h/tuần`)** | |

---

## 2. KIẾN TRÚC TRIỂN KHAI & SOURCE CODE TUẦN 2

### 2.1. Sample Serverless Application (`src/sample_app.py`)
- Triển khai trên **AWS Lambda (Python 3.12, 128 MB)** tái sử dụng sẵn `LabRole` thông qua tham chiếu động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` trong template (không viết cứng Account ID; khi deploy trên tài khoản Learner Lab `460825378395` tự phân giải thành `arn:aws:iam::460825378395:role/LabRole`, không tạo mới IAM Role/User).
- Xuất trực tiếp **CloudWatch Embedded Metric Format (EMF)** vào Namespace `SRE/SampleApp` (`Dimensions: [Service, Environment]`) gồm 6 custom metrics: `TotalRequests`, `GoodRequests`, `BadRequests`, `FastRequests`, `SlowRequests`, `RequestLatencyMs`.
- Kiểm thử cục bộ: `python -m unittest discover -s tests -v` đạt **4/4 tests OK**; inline `ZipFile` trong `infra/monitoring.yaml` có dung lượng **3,102 / 4,096 bytes** và pass smoke test cả 3 chế độ.

### 2.2. CloudFormation Core Stack (`infra/monitoring.yaml`) — 12 tài nguyên
1. **`SampleAppLogGroup`** (`AWS::Logs::LogGroup`): `/aws/lambda/sre-slo-monitoring-sample-app-dev`, `RetentionInDays: 7`, gắn đủ 5 tags.
2. **`SampleAppFunction`** (`AWS::Lambda::Function`): `sre-slo-monitoring-sample-app-dev`, dùng `LabRole`, chạy ngoài VPC (chi phí NAT Gateway = `0 USD`), gắn đủ 5 tags.
3. **6 CloudWatch Metric Math Alarms** (gắn đủ 5 tags, dùng `FILL(m1, 0)`):
   - Availability Fast Burn (99.9% SLO, Budget `0.001`): `1h` (`Period: 3600`) & `5m` (`Period: 300`), ngưỡng `>= 14.4x`.
   - Availability Slow Burn (99.9% SLO, Budget `0.001`): `6h` (`Period: 21600`) & `30m` (`Period: 1800`), ngưỡng `>= 6.0x`.
   - Latency Fast Burn (99.0% `<= 500ms`, Budget `0.01`): `1h` (`Period: 3600`) & `5m` (`Period: 300`) trên `SRE/SampleApp`, ngưỡng `>= 14.4x`.
4. **3 CloudWatch Composite Alarms** nối tự động tới SNS Topic Tuần 1 bằng `Fn::ImportValue` (`sre-slo-monitoring-dev-SloAlertTopicArn`):
   - `sre-slo-monitoring-avail-fast-burn-critical-dev` (`ALARM(1h) AND ALARM(5m)`)
   - `sre-slo-monitoring-avail-slow-burn-warning-dev` (`ALARM(6h) AND ALARM(30m)`)
   - `sre-slo-monitoring-latency-fast-burn-critical-dev` (`ALARM(1h) AND ALARM(5m)`)
5. **`SloDashboard`** (`AWS::CloudWatch::Dashboard`): `sre-slo-monitoring-slo-dashboard-dev` gồm 7 widgets (Markdown SLO header, trạng thái 6 alarms, Availability SLI vs 99.9%, Availability Burn-rate 14.4x/6.0x, Latency SLI & Burn-rate, Lambda Duration `p50`/`p95`/`p99` vs 500ms, và Request Outcomes Breakdown).

---

## 3. KẾT QUẢ KIỂM THỬ THÀNH PHẦN & MINH CHỨNG THỰC THI (8 ẢNH)

### 3.1. Triển khai CloudFormation Stack `sre-slo-monitoring` (`CREATE_COMPLETE`)
![CloudFormation Monitoring Stack Complete](../evidence/week2/01-cfn-monitoring-stack-complete.jpg)
*Hình 3.1: Stack `sre-slo-monitoring` đạt `CREATE_COMPLETE` lúc `2026-12-20 14:39:38 UTC+0700` với 12/12 tài nguyên trên Account `4608-2537-8395` (`us-east-1`).*

### 3.2. Kiểm tra Lambda Function & Tagging tuân thủ Learner Lab
![Lambda Config and Tags](../evidence/week2/02-lambda-config-labrole-tags.png)
*Hình 3.2: Lambda `sre-slo-monitoring-sample-app-dev` gắn tự động 5 user-defined tags (`Project=sre-slo-monitoring`, `Owner=NguyenLeMinhHien-24110015`, `Environment=dev`, `ManagedBy=CloudFormation`, `Phase=Week2-CoreMonitoring`).*

### 3.3. Kịch bản 1 — Baseline (`normal`) & CloudWatch EMF Logs
![Baseline CloudWatch EMF Logs](../evidence/week2/03-lambda-test-baseline-emf.png)
*Hình 3.3: CloudWatch Log stream `/aws/lambda/sre-slo-monitoring-sample-app-dev` lúc `2026-12-20T07:43:44.478Z` xác nhận JSON EMF xuất 6 custom metrics vào Namespace `SRE/SampleApp`; toàn bộ 9 alarms ở trạng thái `OK` (`0 In alarm, 9 OK`).*

### 3.4. Kịch bản 2 & 3 — Tiêm lỗi (`error`) & Tiêm độ trễ (`latency`) trên AWS CloudShell
![Fault and Latency Injection CloudShell](../evidence/week2/04-fault-injection-terminal.jpg)
*Hình 3.4: AWS CloudShell (`us-east-1`, `Account: 460825378395`, `2026-12-20 07:48:52 UTC`) thực thi `bash scripts/run_week2_tests.sh` — tiêm 10/20 request chậm `750.12–750.16 ms` (`within_slo: false`) và 10/20 request nhanh `60.11–60.14 ms` (`within_slo: true`).*

### 3.5. Kích hoạt Multi-Window Burn-rate Alarms & Composite Alarms (`In alarm`)
![CloudWatch Alarms Triggered](../evidence/week2/05-cloudwatch-alarms-triggered.jpg)
*Hình 3.5: CloudWatch Alarms lúc `2026-12-20 07:49:42–07:50:36 UTC` ghi nhận **7/9 alarms chuyển sang `In alarm`**, bao gồm cả 3 Composite Alarms (`avail-fast-burn-critical-dev`, `avail-slow-burn-warning-dev`, `latency-fast-burn-critical-dev`) với `Actions enabled`.*

### 3.6. Xác nhận Email cảnh báo thật từ Amazon SNS
![SNS Email Alert Received](../evidence/week2/06-sns-email-alert-received.jpg)
*Hình 3.6: Hộp thư `hien05082006@gmail.com` nhận email cảnh báo thật từ `SLO Alerts (dev) <no-reply@sns.amazonaws.com>` lúc `14:50` (`07:50:36 UTC`) cho `sre-slo-monitoring-latency-fast-burn-critical-dev` (`OK -> ALARM`, khớp cả 2 alarm con 1h & 5m).*

### 3.7. Trực quan hóa trên CloudWatch SLO Dashboard (`sre-slo-monitoring-slo-dashboard-dev`)
![CloudWatch SLO Dashboard](../evidence/week2/07-cloudwatch-slo-dashboard.jpg)
*Hình 3.7: CloudWatch Dashboard v1 hiển thị trực quan: 6 alarm đỏ, Availability SLI tụt dưới `99.9%`, Availability Burn-rate vọt lên **`125x`** (`>> 14.4x`), Latency SLI tụt xuống **`75%`** với Latency Burn-rate đạt **`25x`** (`>> 14.4x`), và `p95`/`p99` tăng lên **`751.2 ms`** (`> 500 ms`).*

### 3.8. Báo cáo chi phí cuối phiên Tuần 2
![Cost and Usage Week 2](../evidence/week2/08-cost-billing-and-cleanup-week2.jpg)
*Hình 3.8: Màn hình AWS Console Home (`4608-2537-8395`, `us-east-1`) hiển thị **Cost and usage**: `Current month: $0.00`, `Forecasted month end: $0.00`.*

---

## 4. KHAI BÁO SỬ DỤNG AI (APPENDIX B) & KẾ HOẠCH TUẦN 3

### 4.1. AI Usage Declaration (Appendix B)
| Phần việc | Công cụ AI | Nội dung hỗ trợ | Cách sinh viên kiểm chứng & điều chỉnh |
| :--- | :--- | :--- | :--- |
| `infra/monitoring.yaml` & `scripts/validate_templates.py` | Antigravity | Viết cấu trúc CloudFormation Metric Math (`FILL`/`IF`), `CompositeAlarm` `AlarmRule`, Dashboard JSON và rule kiểm tra Learner Lab | Chạy `validate_templates.py` (pass 2/2 template), tự deploy thật lên AWS Learner Lab `4608-2537-8395` và xác minh 12/12 tài nguyên + 7/9 alarms + dashboard thực tế |
| `src/sample_app.py`, `src/traffic_generator.py`, `scripts/run_week2_tests.sh`, `tests/test_sample_app.py` | Antigravity | Gợi ý cấu trúc CloudWatch EMF JSON và khung script test tuần tự tránh vượt quota concurrency | Chạy 4/4 unit tests pass cục bộ và chạy trực tiếp trên AWS CloudShell kiểm chứng log EMF & email SNS thật |

### 4.2. Kế hoạch Tuần 3 (Integration, Security, Monitoring Refinement & Automation)
1. Kiểm chứng vòng đời phục hồi end-to-end (`ALARM -> OK` kèm email phục hồi `OKActions` qua SNS) và kiểm thử khả năng dựng lại hoàn toàn từ IaC (xóa stack theo thứ tự `sre-slo-monitoring` → `sre-slo-foundation` và deploy lại sạch).
2. Nâng cấp **CloudWatch SLO Dashboard v2**: bổ sung widget ước tính phần trăm **Error Budget còn lại** (cửa sổ 30 ngày) và biểu đồ đối chiếu giữa SLI hạ tầng (`AWS/Lambda`) với SLI hướng người dùng (`SRE/SampleApp` + `p95`/`p99`) phục vụ phần nghiên cứu.
3. Cập nhật sơ đồ kiến trúc `docs/architecture.drawio` sử dụng bộ **AWS Icons** chính thức khớp 100% 14 tài nguyên đã triển khai, lưu đầy đủ minh chứng & báo cáo chi phí (Cost Explorer) Tuần 3.
