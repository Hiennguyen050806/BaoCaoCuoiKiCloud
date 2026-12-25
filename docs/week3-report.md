# BÁO CÁO TIẾN ĐỘ TUẦN 3 — INTEGRATION, SECURITY HARDENING, DASHBOARD v2 & AUTOMATION

## THÔNG TIN CHUNG
- **Tên đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation *(Phase 1 — Tuần 3: Tích hợp end-to-end, bảo mật IaC, Dashboard v2 & tự động hóa)*
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** — Vai trò: Cloud Architect, DevSecOps / IaC Automation, Monitoring & E2E Testing
- **Lớp học phần:** `261CLCO332779_04` | **GVHD:** TS. Huỳnh Xuân Phụng
- **AWS Learner Lab:** Account ID `4608-2537-8395` (`460825378395`) — Region `us-east-1` (US East — N. Virginia)
- **Public GitHub Repository:** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Khung thời gian Tuần 3:** `21/12/2026 – 27/12/2026`

---

## 1. NHẬT KÝ CÔNG VIỆC TUẦN 3 (APPENDIX A — WEEKLY WORKLOG)

| Ngày | Công việc thực hiện | Số giờ | Dịch vụ / Tài nguyên AWS | Minh chứng (Link / File) | Vấn đề gặp phải & Cách xử lý |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 24/12/2026 | Nâng cấp bảo mật IaC (S3 TLS-only BucketPolicy, SSM Parameter Store `/sre-slo-monitoring/dev/slo-config`), nâng cấp CloudWatch Dashboard v2 (9 widgets), viết 4 script tự động hóa (`deploy_all.sh`, `cleanup_all.sh`, `security_audit.sh`, `run_week3_e2e.sh`) và biên soạn SLO Runbook v2 | 3.5h | CloudFormation, S3 BucketPolicy, SSM Parameter Store, CloudWatch Dashboard v2, AWS CLI scripts | `infra/{foundation,monitoring}.yaml`, `scripts/*.sh`, `docs/slo-documentation.md` (commits `eebc900`, `8bcbbdf`, `f09dff1`) | `AWS::SSM::Parameter` yêu cầu `Tags` dạng key-value map thay vì danh sách `{Key, Value}` -> khai báo dạng map và bổ sung kiểm tra `MAP_TAG_RESOURCE_TYPES` trong `validate_templates.py`; kiểm tra định dạng LF cho 4 file `.sh` |
| 25/12/2026 | Rà soát góp ý Tuần 2: đồng bộ tham chiếu động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` giữa báo cáo và YAML template, bổ sung giải thích công thức Error Budget 30 ngày & kịch bản rebuild sạch từ con số 0 (`--include-foundation`) | 1.5h | CloudFormation IaC documentation, IAM `LabRole` pseudo-parameter | `docs/week2-report.md`, `docs/slo-documentation.md`, `evidence/week3/README.md` (commit `b29258e`) | Tránh viết cứng Account ID trong báo cáo kỹ thuật gây lệch với `${AWS::AccountId}` trong template khi vấn đáp |
| 25/12/2026 | Thực thi đầy đủ trên AWS CloudShell (`cleanup_all.sh --include-foundation` → `deploy_all.sh` → `security_audit.sh` đạt `8/8 PASS` → `run_week3_e2e.sh trigger & recover` → xác nhận email phục hồi `OK:` qua SNS & Dashboard v2 → chi phí `$0.00`); phát hiện và sửa lỗi Metric Math `MAX([0, TimeSeries])` trên widget Error Budget Remaining; đẩy 7 ảnh minh chứng & báo cáo Tuần 3 lên GitHub | 3.5h | CloudShell, CloudFormation, S3, SSM Parameter Store, Lambda, CloudWatch Alarms/Dashboard v2, SNS (`AlarmActions` + `OKActions`), Billing | 7 ảnh `evidence/week3/01..07`, `infra/monitoring.yaml`, `docs/week3-report.md` | Trên Dashboard v2 thực tế, widget #7 báo `Unsupported operand type(s) for MAX: 'Array(Scalar, TimeSeries)'` do trộn scalar `0` với chuỗi thời gian trong `MAX([...])` -> sửa trong `infra/monitoring.yaml` bằng biểu thức `IF` lồng nhau (`e_araw` + `IF(e_araw > 0, e_araw, 0)`) và kiểm tra pass `validate_templates.py` |
| **Tổng cộng** | | **8.5h** | | **Đạt yêu cầu (`>= 8.0h/tuần`, vết commit rải đều 24/12 & 25/12 khớp 100% nhật ký)** | |

---

## 2. KẾT QUẢ TRIỂN KHAI, BẢO MẬT & KIỂM THỬ PHỤC HỒI END-TO-END (7 ẢNH)

### 2.1. Tự động hóa Rebuild sạch từ IaC (`scripts/deploy_all.sh`)
![IaC Deploy All Rebuild](../evidence/week3/01-iac-deploy-all-rebuild.jpg)
*Hình 2.1: AWS CloudShell (`2026-12-25 14:03:18 UTC`, Account `460825378395`, `us-east-1`) xác nhận `scripts/deploy_all.sh` dựng sạch & chạy lại idempotent cả 2 stack (`sre-slo-foundation` + `sre-slo-monitoring`) với đủ 7 Stack Outputs gồm `SloConfigParameterName = /sre-slo-monitoring/dev/slo-config`.*

### 2.2. Kiểm toán Bảo mật & Tuân thủ AWS Learner Lab (`8 PASSED, 0 FAILED`)
![Security Audit Pass](../evidence/week3/02-security-audit-pass.jpg)
*Hình 2.2: `bash scripts/security_audit.sh` lúc `2026-12-25 14:04:46 UTC` đạt **8/8 PASS**: S3 AES256, Block All Public Access (4/4 `True`), S3 HTTPS/TLS Policy (`DenyInsecureTransport`), S3 Versioning (`Enabled`), Lambda dùng động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` (phân giải thành `arn:aws:iam::460825378395:role/LabRole`), LogGroup Retention 7 ngày, SSM Parameter Store và Mandatory Stack Tags.*

### 2.3. Quản lý Cấu hình SLO tập trung trên AWS SSM Parameter Store
![SSM Parameter Store](../evidence/week3/03-ssm-parameter-and-s3-tls.png)
*Hình 2.3: AWS Systems Manager → Parameter Store (`4608-2537-8395`, `us-east-1`) hiển thị `/sre-slo-monitoring/dev/slo-config` mới được dựng lại từ IaC lúc `Fri, 25 Dec 2026 14:01:22 GMT`.*

### 2.4. Kiểm thử Vòng đời Phục hồi End-to-End (`ALARM -> OK`)
![E2E Recovery OK Alarms](../evidence/week3/04-e2e-recovery-ok-alarms.jpg)
*Hình 2.4: Đối chiếu trực tiếp 2 bảng trạng thái CloudWatch Alarms trên CloudShell: lúc `14:10:35 UTC` toàn bộ **9/9 alarms** ở trạng thái `ALARM`; lúc `14:11:27 UTC` (sau khi chạy `run_week3_e2e.sh recover` làm sạch cửa sổ ngắn `5m`), `latency-fast-burn-5m-dev` và Composite Alarm `sre-slo-monitoring-latency-fast-burn-critical-dev` lập tức chuyển về **`OK`** lúc `14:11:01 UTC` dù cửa sổ `1h` vẫn còn `ALARM` — chứng minh cơ chế **Fast Reset** của Multi-Window Burn-rate.*

### 2.5. Xác nhận Email Phục hồi (`OKActions`) qua Amazon SNS
![SNS Recovery Email OK](../evidence/week3/05-sns-recovery-email-ok.png)
*Hình 2.5: Gmail (`hien05082006@gmail.com`) nhận email phục hồi thật lúc `21:11` (`14:11:01 UTC`) từ `SLO Alerts (dev) <no-reply@sns.amazonaws.com>` với tiêu đề **`OK: "sre-slo-monitoring-latency-fast-burn-critical-dev"`** (`State Change: ALARM -> OK`, Account `460825378395`).*

### 2.6. CloudWatch SLO Dashboard v2 & Phát hiện lỗi thực tế Metric Math
![CloudWatch Dashboard v2](../evidence/week3/06-cloudwatch-dashboard-v2.png)
*Hình 2.6: CloudWatch Dashboard v2 hiển thị rõ giá trị nghiên cứu ở widget #8: **Infra Avg Duration chỉ `227.5 ms`** (dưới ngưỡng 500ms, dễ bỏ sót lỗi) trong khi **User-Centric `p95`/`p99` đạt `750.8 ms`** (vượt xa ngưỡng 500ms). Đồng thời phát hiện lỗi thực tế ở widget #7 (`Unsupported operand type(s) for MAX: 'Array(Scalar, TimeSeries)'`) và đã khắc phục ngay trong `infra/monitoring.yaml` bằng biểu thức `IF(e_araw > 0, e_araw, 0)`.*

### 2.7. Báo cáo Chi phí cuối phiên Tuần 3
![Cost Week 3](../evidence/week3/07-cleanup-and-cost-week3.jpg)
*Hình 2.7: AWS Console Home (`4608-2537-8395`, `us-east-1`) xác nhận chi phí thực tế: **`Current month: $0.00`**, **`Forecasted month end: $0.00`**.*

---

## 3. KHAI BÁO SỬ DỤNG AI (APPENDIX B) & KẾ HOẠCH TUẦN 4

### 3.1. AI Usage Declaration (Appendix B)
| Phần việc | Công cụ AI | Nội dung hỗ trợ | Cách sinh viên kiểm chứng & điều chỉnh |
| :--- | :--- | :--- | :--- |
| `infra/foundation.yaml`, `infra/monitoring.yaml`, `scripts/{deploy_all,cleanup_all,security_audit,run_week3_e2e}.sh`, `docs/slo-documentation.md` | Antigravity (Gemini) | Hỗ trợ viết S3 TLS Policy, SSM Parameter Store, Dashboard v2 (9 widgets), 4 script bash tự động hóa và SLO Runbook | Tự chạy `validate_templates.py` & `unittest`, chạy thật toàn bộ trên AWS CloudShell (`8/8 PASS`, nhận email `OK:` lúc `21:11`), phát hiện lỗi `MAX([0, TimeSeries])` trên Dashboard thật và sửa bằng `IF` lồng nhau |

### 3.2. Kế hoạch Tuần 4 (Final Testing, Cost Explorer, Final Report & Demo Video)
1. Deploy bản vá widget #7 (`IF` lồng nhau) để chụp ảnh Dashboard v2 hiển thị đầy đủ `% Error Budget Remaining` cùng ảnh **AWS Cost Explorer** phân theo Service & Tag (`Project`/`Owner`) + bằng chứng cleanup cuối kỳ.
2. Cập nhật sơ đồ kiến trúc `docs/architecture.drawio` sử dụng **AWS Icons** chính thức khớp 100% 15 tài nguyên triển khai (bao gồm S3 TLS Policy & SSM Parameter Store).
3. Hoàn thiện **Final Report (15–30 trang, 9 chương + Appendix A/B)**, quay **Demo Video (`<= 10 phút`)** chạy live trên AWS và đóng gói thư mục nộp `P<ProjectNo>_24110015` sẵn sàng cho buổi Authorship Check.
