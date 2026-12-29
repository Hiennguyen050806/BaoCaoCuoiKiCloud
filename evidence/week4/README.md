# Minh chứng thực thi — Tuần 4 (Final Testing, Cost Explorer, Full Cleanup & Demo)

Thư mục này lưu **4 ảnh chụp toàn màn hình** từ phiên chạy cuối kỳ trên tài khoản AWS Learner Lab **`4608-2537-8395`** (`us-east-1` — US East / N. Virginia), thực hiện theo hướng dẫn tại `docs/HUONG-DAN-TU-LAM-TUAN-4.md`.

## Danh sách 4 ảnh minh chứng Tuần 4
1. `01-dashboard-v2-widget7-fixed.png` — CloudWatch Dashboard v2 (`sre-slo-monitoring-slo-dashboard-dev`, khung `1h`) xác nhận Widget #7 (*Estimated 30-Day Error Budget Remaining %*) hiển thị biểu đồ hợp lệ sau khi vá lỗi Metric Math `MAX([0, TimeSeries])` sang biểu thức `IF` lồng nhau (commit `387138e`), cùng Widget #8 (*Research Comparison*).
2. `02-cost-explorer-final.png` — Màn hình **AWS Billing / Cost Explorer** (`4608-2537-8395`, `us-east-1`) xác nhận tổng chi phí cuối kỳ của dự án là **`$0.00`**.
3. `03-final-cleanup-cloudshell.png` — AWS CloudShell chạy `bash scripts/cleanup_all.sh --include-foundation` (xóa `sre-slo-monitoring` → làm rỗng S3 Versioning bucket → xóa `sre-slo-foundation`) và `aws cloudformation list-stacks` xác nhận không còn active stack.
4. `04-cloudformation-clean-console.png` — Màn hình AWS CloudFormation Console xác nhận danh sách active stacks trống sạch trước khi bấm **End Lab**.
