# BÁO CÁO TIẾN ĐỘ TUẦN 4 — FINAL TESTING, COST OPTIMIZATION, CLEANUP, FINAL REPORT & DEMO

## THÔNG TIN CHUNG
- **Tên đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation *(Phase 1 — Tuần 4: Kiểm thử tổng thể, tối ưu chi phí, dọn dẹp tài nguyên, báo cáo tổng kết & Demo Video)*
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** — Vai trò: Cloud Architect, QA / Cost Audit, Final Report & Demo Presenter
- **Lớp học phần:** `261CLCO332779_04` | **GVHD:** TS. Huỳnh Xuân Phụng
- **AWS Learner Lab:** Account ID `4608-2537-8395` (`460825378395`) — Region `us-east-1` (US East — N. Virginia)
- **Public GitHub Repository:** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Khung thời gian Tuần 4:** `28/12/2026 – 30/12/2026`

---

## 1. NHẬT KÝ CÔNG VIỆC TUẦN 4 (APPENDIX A — WEEKLY WORKLOG)

| Ngày | Công việc thực hiện | Số giờ | Dịch vụ / Tài nguyên AWS | Minh chứng (Link / File) | Vấn đề gặp phải & Cách xử lý |
| :---: | :--- | :---: | :--- | :--- | :--- |
| 29/12/2026 | Cập nhật sơ đồ kiến trúc cuối kỳ v2 (`docs/architecture.drawio`, `docs/architecture.md`) phản ánh đủ 16 tài nguyên CloudFormation (S3 TLS Policy, SSM Parameter Store, Lambda EMF, 9 Alarms, Dashboard v2); viết hướng dẫn chạy phiên cuối kỳ (`docs/HUONG-DAN-TU-LAM-TUAN-4.md`) và kiểm chứng tĩnh template + unit test | 2.5h | CloudFormation IaC, Architecture Diagram (`draw.io`), `validate_templates.py`, `unittest` | `docs/architecture.drawio`, `docs/architecture.md`, `docs/HUONG-DAN-TU-LAM-TUAN-4.md` (commit `709652e`) | Đồng bộ số lượng tài nguyên thực tế (4 tài nguyên ở `foundation.yaml` + 12 tài nguyên ở `monitoring.yaml` = 16 tài nguyên) giữa sơ đồ và YAML |
| 29/12/2026 | Biên soạn Báo cáo Tổng kết Phase 1 (`docs/final-report.md` — 9 chương + Appendix A 4 tuần `33.5h` + Appendix B khai báo AI) và Kịch bản quay Demo Video (`<= 10 phút`) + Bộ 10 câu hỏi Vấn đáp Authorship Check (`docs/demo-and-defense-script.md`) | 3.5h | Tài liệu tổng kết SRE / SLO, Runbook & Demo Script | `docs/final-report.md`, `docs/demo-and-defense-script.md` (commit `bba85d5`) | Rà soát chéo toàn bộ số liệu đo thực nghiệm Tuần 1–3 (`227.5ms` vs `750.8ms`, Burn-rate `125x`/`25x`, Fast Reset `14:11:01 UTC`, `$0.00`) để bảo đảm nhất quán khi vấn đáp |
| 29–30/12/2026 | Hoàn thiện báo cáo Tuần 4, checklist minh chứng cuối kỳ (`evidence/week4/README.md`), chuẩn hóa `README.md` và nội dung nộp website (`week4-website-copy-paste.txt`); thực thi phiên kiểm thử cuối kỳ trên AWS (xác minh bản vá Widget #7 trên Dashboard v2, kiểm tra chi phí tổng kết, chạy `cleanup_all.sh --include-foundation` xóa sạch 100% tài nguyên & quay Demo Video `<= 10 phút`) | 2.5h | CloudShell, CloudWatch Dashboard v2, AWS Billing / Cost Explorer, CloudFormation Cleanup | `docs/week4-report.md`, `evidence/week4/`, `week4-website-copy-paste.txt`, `README.md`, Demo Video | Tuân thủ chặt thứ tự xóa `sre-slo-monitoring` -> làm rỗng S3 Versioning bucket -> `sre-slo-foundation` để không bị lỗi xóa stack cuối kỳ |
| **Tổng cộng** | | **8.5h** | | **Đạt yêu cầu (`>= 8.0h/tuần`; tổng 4 tuần = `33.5h >= 32.0h`)** | |

---

## 2. KẾT QUẢ KIỂM THỬ TỔNG THỂ, CHI PHÍ & DỌN DẸP CUỐI KỲ

### 2.1. Kiểm chứng tự động cục bộ trước phiên cuối kỳ
- `python scripts/validate_templates.py`: **2/2 templates PASS** (`infra/foundation.yaml`, `infra/monitoring.yaml` — cú pháp YAML, cấm custom IAM, dùng động `LabRole`, đủ Mandatory Tags, Metric Math & Dashboard JSON hợp lệ).
- `python -m unittest discover -s tests -v`: **4/4 unit tests OK** (`normal`, `error` với/không exception, `latency > 500ms`).

### 2.2. Danh sách 4 ảnh minh chứng phiên AWS cuối kỳ (`evidence/week4/`)
*(Chạy theo [HUONG-DAN-TU-LAM-TUAN-4.md](HUONG-DAN-TU-LAM-TUAN-4.md) và lưu 4 ảnh toàn màn hình vào `evidence/week4/`)*:
1. **`01-dashboard-v2-widget7-fixed.png`**: CloudWatch Dashboard v2 (`sre-slo-monitoring-slo-dashboard-dev`) xác nhận Widget #7 (*Estimated 30-Day Error Budget Remaining %*) hiển thị mượt sau khi vá `MAX([0, ts])` bằng biểu thức `IF` lồng nhau, song song với Widget #8 (*Infra Avg vs User-Centric p95/p99*).
2. **`02-cost-explorer-final.png`**: Màn hình **AWS Billing / Cost Explorer** xác nhận tổng chi phí cuối kỳ của dự án đạt **`$0.00`** trên Account `4608-2537-8395` (`us-east-1`).
3. **`03-final-cleanup-cloudshell.png`**: Kết quả chạy `bash scripts/cleanup_all.sh --include-foundation` và `aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE` trả về danh sách trống (`[]`).
4. **`04-cloudformation-clean-console.png`**: Màn hình CloudFormation Console xác nhận không còn active stack nào chạy ngầm trước khi bấm **End Lab**.

### 2.3. Tổng kết sản phẩm bàn giao Phase 1
- **Hạ tầng IaC hoàn chỉnh:** `infra/foundation.yaml` (4 tài nguyên) + `infra/monitoring.yaml` (12 tài nguyên) + 6 script tự động hóa trong `scripts/`.
- **Sơ đồ kiến trúc v2:** `docs/architecture.drawio` & `docs/architecture.md`.
- **Tài liệu kỹ thuật & Báo cáo tổng kết:** `docs/slo-documentation.md`, `docs/final-report.md` (9 chương + Appendix A/B), `docs/week1..4-report.md`.
- **Chuẩn bị bảo vệ & Demo Video:** `docs/demo-and-defense-script.md` (kịch bản `8 phút 30 giây <= 10 phút` + 10 câu hỏi vấn đáp Authorship Check).
- **Tổng chi phí thực tế cả 4 tuần:** **`$0.00`** (`0 EC2`, `0 EBS`, `0 NAT Gateway`, `0 Custom IAM`).

---

## 3. KHAI BÁO SỬ DỤNG AI TUẦN 4 (APPENDIX B)
| Phần việc | Công cụ AI | Nội dung hỗ trợ | Cách sinh viên kiểm chứng & điều chỉnh |
| :--- | :--- | :--- | :--- |
| `docs/architecture.drawio` v2, `docs/final-report.md`, `docs/demo-and-defense-script.md`, `docs/week4-report.md` | Antigravity (Gemini) | Hỗ trợ cập nhật sơ đồ kiến trúc v2, tổng hợp báo cáo tổng kết 9 chương và cấu trúc kịch bản demo/vấn đáp | Tự đối chiếu toàn bộ số liệu thực nghiệm 4 tuần, tự chạy `validate_templates.py` + `unittest`, tự thực thi kiểm thử/dọn dẹp cuối kỳ trên AWS Learner Lab và tự quay Demo Video |
