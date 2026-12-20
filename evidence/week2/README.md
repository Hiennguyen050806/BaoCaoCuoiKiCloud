# Minh chứng thực thi — Tuần 2 (Core Implementation & Component Testing)

Toàn bộ ảnh chụp màn hình AWS Console / Terminal của Tuần 2 **BẮT BUỘC** chụp toàn màn hình (không cắt/chỉnh sửa) để hiển thị rõ 3 thông tin theo Rubric:
1. **Account ID** (`4608-2537-8395` góc trên phải AWS Console hoặc output `aws sts get-caller-identity`).
2. **Region** (`us-east-1` — US East / N. Virginia).
3. **Ngày / Giờ thực hiện** (đồng hồ góc dưới phải taskbar Windows hoặc output `date`).

## Danh sách 8 ảnh minh chứng Tuần 2 cần lưu vào thư mục này
1. `01-cfn-monitoring-stack-complete.jpg` — CloudFormation stack `sre-slo-monitoring` ở trạng thái `CREATE_COMPLETE` (tab **Resources** hoặc **Outputs**).
2. `02-lambda-config-labrole-tags.jpg` — Lambda `sre-slo-monitoring-sample-app-dev` hiển thị Execution Role là **`LabRole`** và 5 tags (`Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`).
3. `03-lambda-test-baseline-emf.jpg` — Kết quả test kịch bản bình thường (`normal`) và log CloudWatch (`/aws/lambda/sre-slo-monitoring-sample-app-dev`) thấy JSON **CloudWatch EMF** (`Namespace: SRE/SampleApp`).
4. `04-fault-injection-terminal.jpg` — Terminal AWS Learner Lab chạy kịch bản tiêm lỗi (`error` — 25% lỗi) và tiêm độ trễ (`latency` — 50% > 500ms), hiển thị rõ `aws sts get-caller-identity`, thời gian và response.
5. `05-cloudwatch-alarms-triggered.jpg` — CloudWatch → Alarms hiển thị các Multi-Window Burn-rate Alarms (Metric + Composite Alarms) chuyển sang trạng thái đỏ **`In alarm`**.
6. `06-sns-email-alert-received.jpg` — Hộp thư Gmail nhận Email cảnh báo thật từ Amazon SNS (`ALARM: "sre-slo-monitoring-avail-fast-burn-critical-dev"` / latency alarm).
7. `07-cloudwatch-slo-dashboard.jpg` — CloudWatch Dashboard `sre-slo-monitoring-slo-dashboard-dev` hiển thị trực quan Availability SLI, Availability Burn-rate (>= 14.4x), Latency SLI/p95/p99 (> 500ms) và Request Outcomes.
8. `08-cost-billing-and-cleanup-week2.jpg` — Ngân sách AWS Academy Learner Lab (`Used $... of $50`) cuối phiên Tuần 2 và trạng thái tài nguyên/cleanup.
