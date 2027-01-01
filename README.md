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
│   ├── foundation.yaml            # CloudFormation nền tảng (Tuần 1 & 3: S3 + AES256 + TLS Policy + SNS + Exports)
│   └── monitoring.yaml            # CloudFormation cốt lõi (Tuần 2 & 3: SSM Config + Lambda + 9 Alarms + Dashboard v2)
├── scripts/
│   ├── validate_templates.py      # Kiểm tra cú pháp CloudFormation, LabRole, Tags, SSM, Metric Math & Dashboard JSON
│   ├── deploy_all.sh              # Tự động deploy/rebuild toàn bộ 2 stack theo đúng thứ tự phụ thuộc (Tuần 3)
│   ├── cleanup_all.sh             # Tự động dọn dẹp an toàn theo thứ tự ngược (monitoring -> foundation) (Tuần 3)
│   ├── security_audit.sh          # Kiểm toán bảo mật & tuân thủ AWS Learner Lab trực tiếp trên AWS (Tuần 3)
│   ├── run_week2_tests.sh         # Script gọi Lambda 3 kịch bản (normal/error/latency)
│   └── run_week3_e2e.sh           # Script kiểm thử tích hợp end-to-end & phục hồi ALARM -> OK (Tuần 3)
├── src/
│   ├── sample_app.py              # Mã nguồn Sample Lambda App xuất CloudWatch EMF SLI metrics
│   └── traffic_generator.py       # Công cụ sinh traffic & tiêm lỗi/độ trễ tuần tự (Python)
├── tests/
│   ├── test_sample_app.py         # Unit test kiểm chứng 3 chế độ normal/error/latency & cấu trúc EMF
│   └── events/                    # Payload JSON mẫu để test trực tiếp trong AWS Lambda Console
├── docs/
│   ├── architecture.drawio        # File sơ đồ kiến trúc mở trực tiếp bằng diagrams.net / draw.io
│   ├── architecture.md            # Mô tả kiến trúc, sơ đồ Mermaid và phân tích thiết kế
│   ├── slo-design-v1.md           # Tài liệu đặc tả SLI/SLO/Error Budget/Burn-rate (bản v1)
│   ├── slo-documentation.md       # Chính sách SLO v2, Runbook phản ứng sự cố & Bảng kiểm toán bảo mật (Tuần 3)
│   ├── week1-report.md            # Báo cáo tiến độ Tuần 1 kèm worklog, minh chứng & kế hoạch Tuần 2
│   ├── week2-report.md            # Báo cáo tiến độ Tuần 2 kèm kết quả kiểm thử AWS & 8 ảnh minh chứng
│   ├── week3-report.md            # Báo cáo tiến độ Tuần 3 kèm bảo mật, phục hồi ALARM->OK & 7 ảnh minh chứng
│   ├── week4-report.md            # Báo cáo tiến độ Tuần 4 (Final Testing, Cost Audit, Cleanup & Demo)
│   ├── final-report.md            # Báo cáo Tổng kết Phase 1 (9 chương + Appendix A 4 tuần & Appendix B AI)
│   └── demo-and-defense-script.md # Kịch bản quay Demo Video (<= 10 phút) & 10 câu hỏi vấn đáp Authorship Check
├── evidence/
│   ├── week1/                     # 7 ảnh chụp minh chứng thực thi Tuần 1
│   ├── week2/                     # 8 ảnh chụp minh chứng thực thi Tuần 2 (Deploy, Test, Alarms, SNS, Dashboard, Cost)
│   ├── week3/                     # 7 ảnh chụp minh chứng thực thi Tuần 3 (Rebuild, Security Audit, Recovery, Dashboard v2)
│   └── week4/                     # 4 ảnh chụp minh chứng cuối kỳ Tuần 4 (Dashboard v2 fixed, Cost Explorer, Full Cleanup)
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
> **Lưu ý thứ tự xóa:** Phải xóa stack `sre-slo-monitoring` **trước**, sau đó mới xóa `sre-slo-foundation` (do `monitoring.yaml` đang `Fn::ImportValue` SNS Topic ARN từ `foundation.yaml`).

```bash
# 1. Xóa stack giám sát Tuần 2 trước
aws cloudformation delete-stack --stack-name sre-slo-monitoring --region us-east-1
aws cloudformation wait stack-delete-complete --stack-name sre-slo-monitoring --region us-east-1

# 2. Xóa hết object trong S3 bucket trước khi xóa stack nền tảng (nếu bucket có file)
aws s3 rm s3://<ARTIFACT_BUCKET_NAME> --recursive --region us-east-1

# 3. Xóa CloudFormation stack nền tảng Tuần 1
aws cloudformation delete-stack --stack-name sre-slo-foundation --region us-east-1
```

---

## 5. Triển khai Core Monitoring & Kiểm thử (Tuần 2)

```bash
# 1. Kiểm thử cục bộ template & unit test trước khi deploy
python3 scripts/validate_templates.py
python3 -m unittest discover -s tests -v

# 2. Deploy stack giám sát Tuần 2 (yêu cầu stack sre-slo-foundation đã CREATE_COMPLETE)
aws cloudformation deploy \
  --region us-east-1 \
  --stack-name sre-slo-monitoring \
  --template-file infra/monitoring.yaml \
  --parameter-overrides \
    ProjectName=sre-slo-monitoring \
    Owner="NguyenLeMinhHien-24110015" \
    Environment=dev \
  --tags Project=sre-slo-monitoring Owner="NguyenLeMinhHien-24110015" Environment=dev

# 3. Chạy kiểm thử 3 kịch bản (Baseline -> Fault Injection -> Latency Injection)
bash scripts/run_week2_tests.sh normal
bash scripts/run_week2_tests.sh error
bash scripts/run_week2_tests.sh latency
```

---

## 6. Tự động hóa Rebuild, Kiểm toán Bảo mật & Kiểm thử Phục hồi (Tuần 3)

```bash
# 1. Tự động dựng/cập nhật toàn bộ 2 stack (Foundation + Monitoring v2 + SSM Config)
bash scripts/deploy_all.sh

# 2. Chạy kiểm toán bảo mật & tuân thủ AWS Learner Lab (8 kiểm tra tự động)
bash scripts/security_audit.sh

# 3. Kiểm thử tích hợp end-to-end & phục hồi ALARM -> OK (kèm email phục hồi SNS)
bash scripts/run_week3_e2e.sh trigger
bash scripts/run_week3_e2e.sh recover
bash scripts/run_week3_e2e.sh status

# 4. Dọn dẹp an toàn theo đúng thứ tự phụ thuộc (monitoring -> foundation)
bash scripts/cleanup_all.sh
```

---

## 7. Kiểm thử Tổng kết, Chi phí & Dọn dẹp Cuối kỳ (Tuần 4)

```bash
# 1. Xác minh bản vá Widget #7 (Error Budget Remaining %) & chạy E2E tổng thể
bash scripts/deploy_all.sh
bash scripts/security_audit.sh
bash scripts/run_week3_e2e.sh trigger
bash scripts/run_week3_e2e.sh recover

# 2. Dọn dẹp sạch 100% cả 2 stack (monitoring -> S3 objects -> foundation) trước khi End Lab
bash scripts/cleanup_all.sh --include-foundation
aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --region us-east-1
```

- **Báo cáo tổng kết Phase 1:** Xem [docs/final-report.md](docs/final-report.md)
- **Demo Video (`<= 10 phút`):** [Google Drive — Demo Phase 1](https://drive.google.com/drive/folders/1FiwRhSr5m1CH_SJ3agIvlUORRDr46r0r)
- **Kịch bản Demo Video (`<= 10 phút`) & Câu hỏi Vấn đáp:** Xem [docs/demo-and-defense-script.md](docs/demo-and-defense-script.md)
- **Tổng chi phí thực tế cả 4 tuần:** **`$1.48`** trên AWS Learner Lab (`us-east-1`) — trong đó toàn bộ hệ thống **Serverless Observability-as-Code = `$0.00`**, còn **`$1.48`** phát sinh từ phiên thực nghiệm định lượng so sánh chi phí EC2 (`9 × m5.large`, đã Terminate sạch; MTD tháng 01/2027 = `$0.00`).
