# Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation

> **Định hướng chuyên đề:** An SRE Program Based on SLOs — Phase 1 (AWS Monitoring Template)  
> **Sinh viên thực hiện:** Nguyễn Lê Minh Hiển — **MSSV:** `24110015`  
> **Lớp học phần:** `261CLCO332779_04` | **AWS Region:** `us-east-1` (AWS Learner Lab)

## 1. Tổng quan đề tài
Dự án xây dựng bộ mẫu giám sát (**Monitoring Template**) theo triết lý **SRE dựa trên SLO (Service Level Objectives)** chạy trên **AWS Learner Lab**, bao gồm:
- Ứng dụng mẫu (Sample Application) triển khai Serverless bằng **AWS Lambda**.
- Định nghĩa **Availability SLO** và **Latency SLO** cùng **Error Budget**.
- Hệ thống cảnh báo đa cửa sổ **Burn-rate Alarms** trên **Amazon CloudWatch** kết hợp **Amazon SNS**.
- **CloudWatch Dashboard** trực quan hóa SLI, Error Budget và Burn-rate.
- Đóng gói hạ tầng dưới dạng mã (**IaC**) bằng **AWS CloudFormation** tuân thủ đầy đủ giới hạn AWS Learner Lab.
- Tài liệu đặc tả **SLO Documentation**.

### Lộ trình mở rộng (Large-scale Special Topic)
- **Phase 1 (4 tuần — phạm vi hiện tại):** Phiên bản hoạt động hoàn chỉnh trên AWS Learner Lab kèm báo cáo, IaC và minh chứng.
- **Phase 2:** Tự động hóa báo cáo Error Budget định kỳ (Automated Error Budget Reporting).
- **Phase 3:** Chính sách đóng băng phát hành khi cạn Error Budget (Release-Freeze Policy).
- **Hướng nghiên cứu:** Lựa chọn và đánh giá các SLI phản ánh sát nhất trải nghiệm thực tế của người dùng cuối.

---

## 2. Cấu trúc thư mục
```text
.
├── infra/
│   └── foundation.yaml            # CloudFormation template nền tảng (Tuần 1: S3 artifacts + SNS topic + Tags)
├── scripts/
│   └── validate_templates.py      # Script kiểm tra cú pháp CloudFormation & ràng buộc AWS Learner Lab (LabRole, Tags)
├── src/                           # Mã nguồn Sample Lambda App & traffic generator (Tuần 2)
├── docs/
│   ├── architecture.drawio        # File sơ đồ kiến trúc mở trực tiếp bằng diagrams.net / draw.io
│   ├── architecture.md            # Mô tả kiến trúc, sơ đồ Mermaid và phân tích thiết kế
│   ├── slo-design-v1.md           # Tài liệu đặc tả SLI/SLO/Error Budget/Burn-rate (bản v1)
│   └── week1-report.md            # Báo cáo tiến độ Tuần 1 kèm worklog, minh chứng & kế hoạch Tuần 2
├── evidence/
│   └── week1/                     # 7 ảnh chụp minh chứng thực thi Tuần 1 (Account ID, Region, Thời gian)
└── README.md
```

---

## 3. Ràng buộc AWS Learner Lab tuân thủ
| Ràng buộc | Quy định áp dụng trong dự án |
| :--- | :--- |
| **Region** | Chỉ sử dụng `us-east-1` (mặc định) hoặc `us-west-2`. |
| **IAM** | **Không tạo IAM User/Role mới**. Mọi dịch vụ cần quyền thực thi (Lambda ở Tuần 2+) dùng lại `LabRole` có sẵn. |
| **Compute / Storage** | Ưu tiên Serverless (Lambda, CloudWatch, SNS, S3) để chi phí tiệm cận `0 USD` và không vượt giới hạn EC2/EBS. |
| **Tagging** | Bắt buộc gắn tối thiểu `Project` và `Owner` cho mọi tài nguyên (kèm `Environment`, `ManagedBy`). |
| **Cost & Cleanup** | Kiểm tra chi phí và dừng/xóa tài nguyên phát sinh phí sau mỗi phiên lab. |

---

## 4. Triển khai Foundation (Tuần 1)
Template nền tảng `infra/foundation.yaml` (đã triển khai thành công stack `sre-slo-foundation` ở trạng thái `CREATE_COMPLETE` trên AWS Learner Lab `us-east-1`) có thể được deploy qua **AWS CloudFormation Console** hoặc **AWS CLI**:

```bash
# Kiểm tra danh tính và region trước khi deploy
aws sts get-caller-identity

# Deploy stack nền tảng Tuần 1
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name sre-slo-foundation \
  --template-file infra/foundation.yaml \
  --parameter-overrides \
    ProjectName=sre-slo-monitoring \
    Owner="NguyenLeMinhHien-24110015" \
    Environment=dev \
    AlertEmail="<your-email@example.com>" \
  --tags Project=sre-slo-monitoring Owner="NguyenLeMinhHien-24110015" Environment=dev
```

### Dọn dẹp tài nguyên khi kết thúc kiểm thử
```bash
# Xóa hết object trong S3 bucket trước khi xóa stack (nếu bucket có file)
aws s3 rm s3://<ARTIFACT_BUCKET_NAME> --recursive --region us-east-1

# Xóa CloudFormation stack
aws cloudformation delete-stack --stack-name sre-slo-foundation --region us-east-1
```
