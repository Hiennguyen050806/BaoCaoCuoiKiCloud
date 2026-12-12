# Minh chứng thực thi — Tuần 1 (Evidence)

Lưu toàn bộ ảnh chụp màn hình Tuần 1 vào thư mục này với đúng quy ước đặt tên để dễ chèn vào `docs/week1-report.md` và đối chiếu khi vấn đáp.

## Quy tắc chụp ảnh bắt buộc theo đề bài
Mỗi ảnh chụp Console/CLI **BẮT BUỘC** phải hiển thị rõ 3 thông tin:
1. **Account ID** (góc trên bên phải AWS Console hoặc output `aws sts get-caller-identity`).
2. **Region** (`us-east-1` hoặc `us-west-2`).
3. **Thời gian thực hiện** (thanh đồng hồ ngày/giờ trên taskbar Windows hoặc lệnh `Get-Date` / `date`).

## Danh sách file ảnh minh chứng trong thư mục này
- `01-labrole-iam.jpg` — Màn hình IAM Role `LabRole` hiển thị ARN (chứng minh dùng lại `LabRole`, không tạo IAM mới).
- `02-default-vpc.jpg` — Màn hình Default VPC & Subnets tại `us-east-1`.
- `03-cfn-stack-complete.jpg` — CloudFormation stack `sre-slo-foundation` ở trạng thái `CREATE_COMPLETE` (hiển thị 6 Outputs & 3 Exports).
- `04-s3-bucket-tags.jpg` — S3 Bucket đã tạo + mục **Tags** hiển thị rõ `Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`.
- `05-sns-topic-tags.jpg` — SNS Topic `sre-slo-monitoring-slo-alerts-dev` + trạng thái Email subscription `Confirmed`.
- `06-cost-billing-week1.jpg` — Màn hình AWS Academy Learner Lab cuối phiên lab Tuần 1 hiển thị `Used $0 of $50`.
- `07-architecture-diagram.png` — Sơ đồ kiến trúc tổng thể xuất từ `docs/architecture.drawio`.
