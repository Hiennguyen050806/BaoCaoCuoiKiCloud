# Thiết kế Kiến trúc Hệ thống — SRE Monitoring Template (Phase 1 Final)

## 1. Sơ đồ kiến trúc (Mermaid)
> **Ghi chú:** File bản vẽ chỉnh sửa được phiên bản cuối kỳ (v2) nằm tại `docs/architecture.drawio` (mở trực tiếp trên [diagrams.net](https://app.diagrams.net) để xuất ảnh PNG chèn vào báo cáo Word/PDF).

```mermaid
flowchart LR
    Dev["Developer / CloudShell<br/>(GitHub Repo + Automation Scripts)"]
    User["Traffic Generator<br/>(Normal / Error / Latency)"]
    OnCall["On-Call / Student Email<br/>(SNS Subscriber: ALARM & OK)"]

    subgraph AWS["AWS Learner Lab (us-east-1) — Tags: Project, Owner, Environment, ManagedBy, Phase | Cost: $0.00"]
        subgraph Foundation["Stack 1: Foundation & Security (sre-slo-foundation)"]
            CFN["AWS CloudFormation<br/>(Cross-stack Fn::ImportValue)"]
            S3["Amazon S3 + BucketPolicy<br/>(AES256, Versioning, Block Public, TLS-only)"]
            IAM["IAM LabRole (Pre-existing)<br/>(!Sub arn:aws:iam::AccountId:role/LabRole)"]
            VPC["Default VPC<br/>(Verified W1 — Serverless, No NAT GW)"]
        end

        subgraph App["Stack 2: Sample App & Config (sre-slo-monitoring)"]
            SSM["SSM Parameter Store<br/>(/sre-slo-monitoring/dev/slo-config)"]
            Lambda["AWS Lambda (Python 3.12)<br/>Sample App — Emits CloudWatch EMF Logs"]
        end

        subgraph Obs["Stack 2: Observability & Alerting (CloudWatch + SNS)"]
            CWMetrics["CloudWatch Metrics & Logs<br/>(LogGroup 7d + AWS/Lambda + SRE/SampleApp)"]
            CWDash["CloudWatch Dashboard v2 (9 Widgets)<br/>(SLI vs SLO, 30d Error Budget, Infra vs p95/p99)"]
            CWAlarms["9 CloudWatch Burn-rate Alarms<br/>(6 Metric Math + 3 Composite: 14.4x & 6.0x)"]
            SNS["Amazon SNS Topic<br/>(AlarmActions + OKActions Fast Reset)"]
        end
    end

    Dev -->|deploy_all.sh| CFN
    CFN -->|Provisions| S3
    CFN -->|Provisions| SNS
    CFN -->|Provisions| SSM
    CFN -->|Provisions| Lambda
    CFN -->|Provisions| CWAlarms
    CFN -->|Provisions| CWDash
    IAM -.->|Execution Role| Lambda
    SSM -.->|Centralized SLO Config| Lambda
    User -->|Invoke / E2E Test| Lambda
    Lambda -->|CloudWatch EMF Logs| CWMetrics
    CWMetrics -->|Visualize| CWDash
    CWMetrics -->|Metric Math FILL + Burn-rate| CWAlarms
    CWAlarms -->|ALARM & OK Actions| SNS
    SNS -->|Email Alert / Recovery| OnCall
```

---

## 2. Kiểm kê tài nguyên triển khai bằng IaC (16 tài nguyên CloudFormation)

| Stack | Tài nguyên CloudFormation | Số lượng | Vai trò chính |
| :--- | :--- | :---: | :--- |
| `sre-slo-foundation` | `AWS::S3::Bucket` + `AWS::S3::BucketPolicy` | 2 | Lưu artifacts, bật AES256, Versioning, Block Public Access 4/4, chặn HTTP (`DenyInsecureTransport`) |
| `sre-slo-foundation` | `AWS::SNS::Topic` + `AWS::SNS::Subscription` | 2 | Kênh gửi email cảnh báo `[CRITICAL/WARNING]` và phục hồi `[OK]`, Export ARN sang Stack 2 |
| `sre-slo-monitoring` | `AWS::SSM::Parameter` | 1 | Lưu tập trung cấu hình SLO, Error Budget và ngưỡng Burn-rate (`/sre-slo-monitoring/dev/slo-config`) |
| `sre-slo-monitoring` | `AWS::Logs::LogGroup` | 1 | Lưu log EMF của Lambda với `RetentionInDays: 7` để kiểm soát chi phí |
| `sre-slo-monitoring` | `AWS::Lambda::Function` | 1 | Ứng dụng mẫu hỗ trợ 3 chế độ `normal`/`error`/`latency`, tái sử dụng `LabRole` động |
| `sre-slo-monitoring` | `AWS::CloudWatch::Alarm` (Metric Math) | 6 | 3 cặp cửa sổ dài/ngắn (`1h/5m` Avail 14.4x, `6h/30m` Avail 6.0x, `1h/5m` Latency 14.4x) |
| `sre-slo-monitoring` | `AWS::CloudWatch::CompositeAlarm` | 3 | Kết hợp `ALARM(Long) AND ALARM(Short)`, gắn cả `AlarmActions` và `OKActions` (Fast Reset) |
| `sre-slo-monitoring` | `AWS::CloudWatch::Dashboard` | 1 | Dashboard v2 gồm 9 widgets (bao gồm 30-Day Error Budget Remaining % và so sánh Infra vs Tail p95/p99) |

---

## 3. Giải thích luồng hoạt động (End-to-End Flow)
1. **Triển khai hạ tầng dưới dạng mã (IaC):** `scripts/deploy_all.sh` kiểm chứng tĩnh template (`validate_templates.py`), triển khai `infra/foundation.yaml` trước rồi triển khai `infra/monitoring.yaml` (kết nối qua `Fn::ImportValue`), đảm bảo idempotent và gắn đủ 5 tags (`Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`).
2. **Tuân thủ danh tính & bảo mật Learner Lab:** Không tạo mới bất kỳ IAM Role/User nào; Lambda sử dụng `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'`. `scripts/security_audit.sh` tự động kiểm toán 8/8 tiêu chí bảo mật trực tiếp trên AWS.
3. **Ứng dụng mẫu & CloudWatch EMF:** `src/sample_app.py` xuất log JSON theo chuẩn **Embedded Metric Format (EMF)** để CloudWatch tự trích xuất 6 custom SLI metrics trong namespace `SRE/SampleApp` mà không cần gọi API `PutMetricData`.
4. **Đánh giá Multi-Window Burn-rate & Phục hồi nhanh (Fast Reset):** Các Metric Alarm sử dụng `FILL(m1, 0)` để xử lý dữ liệu thưa; Composite Alarm chỉ báo động khi cả cửa sổ dài và ngắn cùng vượt ngưỡng (`ALARM(Long) AND ALARM(Short)`), giúp giảm cảnh báo giả và tự động gửi email `OK:` ngay sau 5 phút traffic phục hồi.
5. **Trực quan hóa & Giá trị Nghiên cứu:** CloudWatch Dashboard v2 (9 widgets) hiển thị trực tiếp tỷ lệ Error Budget 30 ngày còn lại (dùng biểu thức `IF` lồng nhau thay cho `MAX([0, TimeSeries])`) và chứng minh thực nghiệm sự vượt trội của User-Centric Tail Latency (`p95`/`p99`) so với Infra Average Duration.

---

## 4. Lý do lựa chọn kiến trúc (Design Rationale)
- **Tại sao chọn Serverless (Lambda) thay vì EC2 + ALB?**
  - Khớp 100% danh sách 4 dịch vụ yêu cầu: **CloudWatch, CloudFormation, SNS, Lambda**.
  - Không phát sinh chi phí cố định theo giờ (EC2/ALB/NAT Gateway); duy trì chi phí thực tế **`$0.00`** trong suốt 4 tuần trên AWS Learner Lab.
  - Dọn dẹp triệt để sau mỗi phiên lab chỉ bằng 1 lệnh `bash scripts/cleanup_all.sh`.
- **Tại sao không gắn Lambda vào Private Subnet của VPC?**
  - Lambda ngoài VPC gọi thẳng tới CloudWatch Logs và SNS mà **không cần NAT Gateway** (tiết kiệm ~$0.045/giờ + phí xử lý dữ liệu) và giảm cold-start. Default VPC đã được kiểm tra và ghi nhận ở bước Foundation Tuần 1.
- **Khả năng tái sử dụng cho Phase 2 & Phase 3:**
  - `foundation.yaml` xuất sẵn (`Export`) tên S3 Bucket và ARN của SNS Topic; `monitoring.yaml` lưu sẵn cấu hình SLO trên SSM Parameter Store.
  - Ở **Phase 2**, chỉ cần thêm EventBridge Schedule + Lambda báo cáo Error Budget ghi báo cáo lên cùng S3 Bucket và gửi tóm tắt qua SNS Topic.
  - Ở **Phase 3**, pipeline CI/CD đọc trạng thái Error Budget từ CloudWatch/SSM để thực thi cổng kiểm soát **Release-Freeze** khi ngân sách lỗi cạn kiệt.
