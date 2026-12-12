# Thiết kế Kiến trúc Hệ thống — SRE Monitoring Template (Phase 1)

## 1. Sơ đồ kiến trúc (Mermaid)
> **Ghi chú:** File bản vẽ chỉnh sửa được nằm tại `docs/architecture.drawio` (mở trực tiếp trên [diagrams.net](https://app.diagrams.net) để xuất ảnh PNG chèn vào báo cáo Word/PDF).

```mermaid
flowchart LR
    Dev["Developer / Git Repo<br/>(CloudFormation + Lambda Code)"]
    User["Simulated Users /<br/>Traffic Generator"]
    OnCall["On-Call / Student Email<br/>(SNS Subscriber)"]

    subgraph AWS["AWS Learner Lab (us-east-1 / us-west-2) — Tags: Project, Owner, Environment"]
        subgraph Foundation["IaC & Foundation Layer (Week 1)"]
            CFN["AWS CloudFormation<br/>(sre-slo-foundation & monitoring stacks)"]
            S3["Amazon S3<br/>(Artifacts Bucket - AES256, Block Public)"]
            IAM["IAM LabRole<br/>(Pre-existing, No Custom Role)"]
            VPC["Default VPC<br/>(Verified - Serverless avoids NAT GW cost)"]
        end

        subgraph App["Sample Application Layer (Week 2)"]
            Lambda["AWS Lambda<br/>Sample Application<br/>(Normal / Error / Latency Modes)"]
        end

        subgraph Obs["Observability & Alerting Layer (Week 2-3)"]
            CWMetrics["CloudWatch Metrics & Logs<br/>(Invocations, Errors, Duration, Custom SLIs)"]
            CWDash["CloudWatch Dashboard<br/>(SLI vs SLO, Error Budget, Burn-rate)"]
            CWAlarms["CloudWatch Burn-rate Alarms<br/>(Fast Burn 14.4x | Slow Burn 6x)"]
            SNS["Amazon SNS Topic<br/>(sre-slo-monitoring-slo-alerts-dev)"]
        end
    end

    Dev -->|Deploy Templates| CFN
    CFN -->|Provisions| S3
    CFN -->|Provisions| SNS
    CFN -->|Provisions| Lambda
    CFN -->|Provisions| CWAlarms
    CFN -->|Provisions| CWDash
    IAM -.->|Execution Role| Lambda
    User -->|Invoke / HTTP Requests| Lambda
    Lambda -->|Metrics & Structured Logs| CWMetrics
    CWMetrics -->|Visualize| CWDash
    CWMetrics -->|Metric Math Evaluation| CWAlarms
    CWAlarms -->|ALARM State| SNS
    SNS -->|Email Alert| OnCall
```

---

## 2. Giải thích luồng hoạt động (End-to-End Flow)
1. **Triển khai hạ tầng dưới dạng mã (IaC):** Toàn bộ tài nguyên được định nghĩa trong CloudFormation (`infra/foundation.yaml` cho Tuần 1, mở rộng sang `infra/monitoring.yaml` cho Tuần 2–3), đảm bảo tái tạo nhất quán và gắn đầy đủ tag `Project`, `Owner`, `Environment`.
2. **Tuân thủ danh tính Learner Lab:** Không tạo mới bất kỳ IAM Role/User nào; ứng dụng Lambda sử dụng `LabRole` có sẵn (`arn:aws:iam::<ACCOUNT_ID>:role/LabRole`).
3. **Ứng dụng mẫu & Giả lập sự cố:** Hàm **AWS Lambda** đóng vai trò Sample Application, hỗ trợ cấu hình tỉ lệ lỗi (5xx/exception) và độ trễ nhân tạo (sleep/latency injection) nhằm kiểm chứng chính xác phản ứng của các cảnh báo SLO.
4. **Thu thập SLI & Trực quan hóa:** Lambda ghi nhận các chỉ số tiêu chuẩn (`Invocations`, `Errors`, `Duration`) và Custom SLI metrics (hoặc Embedded Metric Format — EMF) lên **Amazon CloudWatch**. **CloudWatch Dashboard** hiển thị trực tiếp Availability SLI, Latency SLI, phần trăm Error Budget còn lại và biểu đồ Burn-rate.
5. **Đánh giá Burn-rate & Cảnh báo:** **CloudWatch Alarms** sử dụng **Metric Math** để tính tốc độ đốt ngân sách lỗi theo đa cửa sổ (multi-window burn-rate). Khi vượt ngưỡng (Fast Burn hoặc Slow Burn), Alarm chuyển trạng thái `ALARM` và đẩy thông báo qua **Amazon SNS Topic** tới email người vận hành.

---

## 3. Lý do lựa chọn kiến trúc (Design Rationale)
- **Tại sao chọn Serverless (Lambda) thay vì EC2 + ALB?**
  - Khớp 100% danh sách 4 dịch vụ yêu cầu: **CloudWatch, CloudFormation, SNS, Lambda**.
  - Không phát sinh chi phí cố định theo giờ (EC2/ALB/NAT Gateway); nằm gọn trong mức Free Tier / ngân sách thấp của AWS Learner Lab.
  - Dễ tắt/dọn dẹp sạch sẽ sau mỗi phiên lab bằng 1 lệnh `delete-stack`.
- **Tại sao không đặt Lambda vào Private Subnet của VPC?**
  - Trong AWS, Lambda không gắn VPC mặc định vẫn có thể gọi CloudWatch/SNS trực tiếp mà **không cần NAT Gateway** (tiết kiệm ~$0.045/giờ + chi phí dữ liệu), đồng thời giảm cold-start. Default VPC vẫn được kiểm tra và ghi nhận ở bước Foundation Tuần 1 theo yêu cầu khảo sát hạ tầng nền tảng.
- **Khả năng tái sử dụng cho Phase 2 & Phase 3:**
  - `foundation.yaml` xuất sẵn (`Export`) tên S3 Bucket và ARN của SNS Topic.
  - Ở **Phase 2**, chỉ cần bổ sung EventBridge Schedule + Lambda báo cáo Error Budget ghi báo cáo lên cùng S3 Bucket và gửi tóm tắt qua cùng SNS Topic.
  - Ở **Phase 3**, trạng thái Error Budget được lưu/đọc (SSM Parameter/DynamoDB/S3) để làm cổng kiểm soát **Release-Freeze** trong CI/CD.
