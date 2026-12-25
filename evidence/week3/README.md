# Minh chứng thực thi — Tuần 3 (Integration, Security, Dashboard v2 & Automation)

Toàn bộ ảnh chụp màn hình AWS Console / CloudShell của Tuần 3 **BẮT BUỘC** chụp toàn màn hình (không cắt/chỉnh sửa) hiển thị rõ **Account ID (`4608-2537-8395`)**, **Region (`us-east-1`)** và **Ngày/Giờ**.

## Danh sách 7 ảnh minh chứng Tuần 3 cần lưu vào thư mục này
1. `01-iac-deploy-all-rebuild.jpg` — AWS CloudShell chạy **rebuild sạch từ IaC** (`bash scripts/cleanup_all.sh --include-foundation` xóa sạch stack cũ → `bash scripts/deploy_all.sh` dựng mới hoàn toàn cả 2 stack `sre-slo-foundation` + `sre-slo-monitoring`) kèm bảng Stack Outputs (có `SloConfigParameterName`).
2. `02-security-audit-pass.jpg` — AWS CloudShell chạy `bash scripts/security_audit.sh` hiển thị **`8 PASSED, 0 FAILED`** (S3 AES256, Block Public Access, HTTPS/TLS Policy, Versioning, Lambda `LabRole`, Log Retention 7d, SSM Parameter Store, Mandatory Tags).
3. `03-ssm-parameter-and-s3-tls.jpg` — AWS Console màn hình **Systems Manager → Parameter Store** (`/sre-slo-monitoring/dev/slo-config`) hoặc S3 Bucket Policy `DenyInsecureTransport` chứng minh cấu hình bảo mật thực tế trên Console.
4. `04-e2e-recovery-ok-alarms.jpg` — Kết quả kiểm thử phục hồi end-to-end (`bash scripts/run_week3_e2e.sh recover` & `status` hoặc CloudWatch Alarms) chứng minh Composite Alarms chuyển từ `ALARM` về lại **`OK`** sau khi cửa sổ ngắn `5m` sạch lỗi.
5. `05-sns-recovery-email-ok.jpg` — Hộp thư Gmail (`hien05082006@gmail.com`) nhận email phục hồi thật **`OK: "sre-slo-monitoring-...-dev"`** từ Amazon SNS (`OKActions`).
6. `06-cloudwatch-dashboard-v2.jpg` — CloudWatch Dashboard v2 (`sre-slo-monitoring-slo-dashboard-dev`) hiển thị 2 widget mới: **Estimated 30-Day Error Budget Remaining (%)** và **Research Comparison: Infra Average Duration vs User-Centric Tail (p95 / p99)**.
7. `07-cleanup-and-cost-week3.jpg` — AWS CloudShell chạy `bash scripts/cleanup_all.sh` xóa sạch `sre-slo-monitoring` (`DELETE_COMPLETE`) + kiểm tra chi phí cuối phiên Tuần 3 (`Current month / Used $... of $50`).
