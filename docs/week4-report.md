# BÁO CÁO TIẾN ĐỘ TUẦN 4 — FINAL TESTING, COST OPTIMIZATION, CLEANUP, FINAL REPORT & DEMO

## THÔNG TIN CHUNG
- **Tên đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation *(Phase 1 — Tuần 4: Kiểm thử tổng thể, thực nghiệm tối ưu chi phí, dọn dẹp tài nguyên, báo cáo tổng kết & Demo Video)*
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** — Vai trò: Cloud Architect, QA / Cost Audit, Final Report & Demo Presenter
- **Lớp học phần:** `261CLCO332779_04` | **GVHD:** TS. Huỳnh Xuân Phụng
- **AWS Learner Lab:** Account ID `4608-2537-8395` (`460825378395`) — Region `us-east-1` (US East — N. Virginia)
- **Public GitHub Repository:** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Demo Video (`<= 10 phút`):** https://drive.google.com/drive/folders/1FiwRhSr5m1CH_SJ3agIvlUORRDr46r0r
- **Khung thời gian Tuần 4:** `28/12/2026 – 01/01/2027`

---

## 1. NHẬT KÝ CÔNG VIỆC TUẦN 4 (APPENDIX A — WEEKLY WORKLOG)

| Ngày | Công việc thực hiện | Số giờ | Dịch vụ / Tài nguyên AWS | Minh chứng (Link / File) | Vấn đề gặp phải & Cách xử lý |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 29/12/2026 | Cập nhật sơ đồ kiến trúc cuối kỳ v2 (`docs/architecture.drawio`, `docs/architecture.md`) phản ánh đủ 16 tài nguyên CloudFormation (S3 TLS Policy, SSM Parameter Store, Lambda EMF, 9 Alarms, Dashboard v2) và chạy kiểm chứng tĩnh template + unit test | 2.5h | CloudFormation IaC, Architecture Diagram (`draw.io`), `validate_templates.py`, `unittest` | `docs/architecture.drawio`, `docs/architecture.md` (commit `709652e`) | Đồng bộ số lượng tài nguyên thực tế (4 tài nguyên ở `foundation.yaml` + 12 tài nguyên ở `monitoring.yaml` = 16 tài nguyên) giữa sơ đồ và YAML |
| 29–30/12/2026 | Biên soạn Báo cáo Tổng kết Phase 1 (`docs/final-report.md` — 9 chương + Appendix A 4 tuần `33.5h` + Appendix B khai báo AI) và Kịch bản quay Demo Video (`<= 10 phút`) + Bộ 10 câu hỏi Vấn đáp Authorship Check (`docs/demo-and-defense-script.md`) | 3.5h | Tài liệu tổng kết SRE / SLO, Runbook & Demo Script | `docs/final-report.md`, `docs/demo-and-defense-script.md` (commit `bba85d5`, `f8c4b97`) | Rà soát chéo toàn bộ số liệu đo thực nghiệm Tuần 1–4 để bảo đảm nhất quán 100% khi vấn đáp; gỡ các file nháp local khỏi Git qua `.gitignore` (commit `640787c`) |
| 31/12/2026 – 01/01/2027 | Thực thi phiên kiểm thử cuối kỳ trên AWS Learner Lab (`us-east-1`): chạy thực nghiệm so sánh chi phí EC2 (`9 × m5.large`, tuân thủ Learner Lab) so với Serverless; xác minh bản vá Widget #7 trên Dashboard v2; Terminate 9/9 EC2 + xóa sạch 2 CloudFormation stacks; kiểm tra Billing tổng kết (**Dec 2026: `$1.48`**, **Jan 2027 MTD: `$0.00`**) & quay Demo Video | 2.5h | EC2 (`m5.large`), CloudShell, CloudWatch Dashboard v2, AWS Billing Home, CloudFormation Cleanup | 5 ảnh `evidence/week4/00..04`, `docs/week4-report.md`, Demo Video | Learner Lab giới hạn quyền trang chi tiết `Bills` -> ghi nhận chi phí tổng hợp & biểu đồ `Cost breakdown by Service` trực tiếp trên **Billing and Cost Management home** (`Last month's total cost: $1.48`, `MTD: $0.00`) |
| **Tổng cộng** | | **8.5h** | | **Đạt yêu cầu (`>= 8.0h/tuần`; tổng 4 tuần = `33.5h >= 32.0h`)** | |

---

## 2. KẾT QUẢ KIỂM THỬ TỔNG THỂ, THỰC NGHIỆM CHI PHÍ & DỌN DẸP CUỐI KỲ (5 ẢNH)

### 2.1. Thực nghiệm So sánh Chi phí: EC2 (`9 × m5.large`) vs Serverless
![EC2 Cost Benchmark Running](../evidence/week4/00-ec2-cost-benchmark-running.jpg)
*Hình 2.1: EC2 Instances (`4608-2537-8395`, `us-east-1a`, ngày `31/12/2026`) triển khai 9 instances `m5.large` (`sre-slo-cost-benchmark`, tuân thủ giới hạn `9/9 instances`, `18/32 vCPU`, `72/100 GiB EBS`, gắn đủ Mandatory Tags & `LabInstanceProfile`) để đo định lượng chi phí mô hình EC2 truyền thống trước khi Terminate hoàn toàn.*

### 2.2. Xác minh Bản vá Widget #7 trên CloudWatch Dashboard v2
![Dashboard v2 Widget 7 Fixed](../evidence/week4/01-dashboard-v2-widget7-fixed.png)
*Hình 2.2: CloudWatch Dashboard v2 (`sre-slo-monitoring-slo-dashboard-dev`, ngày `31/12/2026`) xác nhận Widget #7 (*Estimated 30-Day Error Budget Remaining %*) đã hết sạch lỗi Metric Math `MAX([0, TimeSeries])` sau khi thay bằng biểu thức `IF` lồng nhau (commit `387138e`); đồng thời ghi nhận 4/6 Availability alarms đỏ (`Availability Burn-rate = 71.43x >> 14.4x`) và Widget #8 `User-Centric p99 = 749.8ms > 500ms`.*

### 2.3. Báo cáo Chi phí Tổng kết trên AWS Billing and Cost Management
![AWS Billing Final Cost](../evidence/week4/02-cost-explorer-final.jpg)
*Hình 2.3: AWS Billing and Cost Management Home (`4608-2537-8395`, ngày `01/01/2027`) hiển thị biểu đồ **Cost breakdown by Service**: **`Last month's total cost (Dec 2026) = $1.48`** (chủ yếu từ phiên thực nghiệm EC2 `m5.large`, trong khi toàn bộ kiến trúc Serverless Lambda/CloudWatch/SNS/S3/SSM duy trì `$0.00`), và **`Month-to-date cost (Jan 2027) = $0.00`** sau khi dọn sạch tài nguyên.*

### 2.4. Dọn dẹp Sạch 100% CloudFormation Stacks (CloudShell & Console)
![Final Cleanup CloudShell](../evidence/week4/03-final-cleanup-cloudshell.png)
*Hình 2.4: AWS CloudShell (`4608-2537-8395`, `us-east-1`, ngày `01/01/2027`) chạy `aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --region us-east-1` xác nhận cả 2 stack `sre-slo-monitoring` và `sre-slo-foundation` đã xóa sạch, chỉ còn duy nhất stack hệ thống mặc định của Learner Lab (`c240753a6036346l19075451t1w460825378395`).*

![CloudFormation Clean Console](../evidence/week4/04-cloudformation-clean-console.png)
*Hình 2.5: AWS CloudFormation → Stacks (`4608-2537-8395`, `us-east-1`, ngày `01/01/2027`) xác nhận trực quan chỉ còn duy nhất stack mặc định của Learner Lab trước khi bấm **End Lab**.*

---

## 3. KHAI BÁO SỬ DỤNG AI TUẦN 4 (APPENDIX B)
| Phần việc | Công cụ AI | Nội dung hỗ trợ | Cách sinh viên kiểm chứng & điều chỉnh |
| :--- | :--- | :--- | :--- |
| `docs/architecture.drawio` v2, `docs/final-report.md`, `docs/demo-and-defense-script.md`, `docs/week4-report.md` | Antigravity (Gemini) | Hỗ trợ cập nhật sơ đồ kiến trúc v2, tổng hợp báo cáo tổng kết 9 chương và cấu trúc kịch bản demo/vấn đáp | Tự đối chiếu toàn bộ số liệu thực nghiệm 4 tuần, tự chạy `validate_templates.py` + `unittest`, tự thực thi kiểm thử EC2 benchmark (`$1.48`), xác minh Dashboard v2, dọn sạch tài nguyên trên AWS Learner Lab và tự quay Demo Video |
