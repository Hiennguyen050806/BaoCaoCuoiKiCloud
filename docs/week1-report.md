# BÁO CÁO TIẾN ĐỘ TUẦN 1 — ĐỀ TÀI ĐIỆN TOÁN ĐÁM MÂY (AWS)

## THÔNG TIN CHUNG
- **Tên đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation *(Phase 1: Xây dựng Monitoring Template cho ứng dụng mẫu theo mô hình SRE dựa trên SLO — Availability/Latency SLOs, Burn-rate Alarms, CloudWatch Dashboard & SLO Documentation)*
- **Định hướng chuyên đề lớn:** An SRE program based on SLOs
- **Hình thức thực hiện:** Cá nhân (1 sinh viên)
- **Sinh viên thực hiện:** **Nguyễn Lê Minh Hiển** — MSSV: **24110015** — Vai trò: Cloud Architect / IaC, AWS Deployment & SLO Documentation
- **Lớp học phần:** `261CLCO332779_04`
- **Giảng viên hướng dẫn:** TS. Huỳnh Xuân Phụng
- **AWS Region sử dụng:** `us-east-1` (US East — N. Virginia)
- **AWS Learner Lab Account ID:** `460825378395` (`4608-2537-8395`)
- **Link Git Repository:** https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud
- **Khung thời gian Tuần 1:** 03/12/2026 – 12/12/2026 (Triển khai AWS: 11/12/2026; Commit & nộp lại trên website: 12/12/2026)

---

## 1. NHẬT KÝ CÔNG VIỆC TUẦN 1 (WEEKLY WORKLOG)
*(Yêu cầu đề bài: mỗi sinh viên tối thiểu 8 giờ/tuần, ghi rõ vai trò và công việc thực tế)*

| Sinh viên | Vai trò | Ngày thực hiện | Công việc chi tiết | Số giờ | Kết quả đầu ra |
| :--- | :--- | :---: | :--- | :---: | :--- |
| Nguyễn Lê Minh Hiển (24110015) | Architect / Research | 11/12/2026 | Nghiên cứu 4 dịch vụ AWS (CloudWatch, CloudFormation, SNS, Lambda) và các ràng buộc AWS Learner Lab (`LabRole`, region, tagging, budget) | 2.0h | Bảng tổng hợp dịch vụ & ràng buộc |
| Nguyễn Lê Minh Hiển (24110015) | Architect / SLO Design | 11/12/2026 | Thiết kế kiến trúc tổng thể Serverless, vẽ Architecture Diagram và xây dựng đặc tả SLI/SLO/Burn-rate bản v1 | 2.5h | `docs/architecture.drawio`, `docs/slo-design-v1.md` |
| Nguyễn Lê Minh Hiển (24110015) | IaC / AWS Deployment | 11/12/2026 | Kiểm tra `LabRole` & Default VPC (`vpc-013ac4d4e7bffd562`) tại `us-east-1`; triển khai CloudFormation `sre-slo-foundation` (S3 + SNS + 5 Tags), xác nhận Email SNS, chụp minh chứng & kiểm tra chi phí (`$0 / $50`) | 2.0h | Stack `CREATE_COMPLETE`, bộ ảnh `evidence/week1/` |
| Nguyễn Lê Minh Hiển (24110015) | Documentation & Git | 11–12/12/2026 | Hoàn thiện báo cáo Tuần 1, chuẩn hóa tài liệu SLO/kiến trúc, kiểm tra quy ước tag/cleanup, đẩy mã nguồn IaC + minh chứng lên GitHub công khai và nộp đầy đủ lên website | 1.5h | `docs/week1-report.md`, `infra/foundation.yaml`, Git commits Tuần 1 |
| **Tổng cộng** | | | | **8.0h** | **Đạt yêu cầu (≥ 8h/tuần)** |

---

## 2. TỔNG QUAN ĐỀ TÀI & LỘ TRÌNH PHÁT TRIỂN

### 2.1. Sản phẩm dự kiến Phase 1 (4 tuần)
1. **Monitoring Template (CloudFormation IaC):** triển khai tự động hạ tầng ứng dụng mẫu và lớp giám sát trên AWS Learner Lab.
2. **Availability & Latency SLOs:** định nghĩa chuẩn hóa SLI, SLO và Error Budget (cửa sổ 30 ngày).
3. **Burn-rate Alarms:** cảnh báo đa cửa sổ (Fast Burn / Slow Burn) qua CloudWatch Metric Math gửi về Amazon SNS.
4. **CloudWatch Dashboard:** biểu đồ trực quan hóa SLI, SLO, Error Budget và xu hướng Burn-rate.
5. **SLO Documentation:** tài liệu chính sách SLO, quy trình phản ứng cảnh báo và hướng dẫn vận hành.

### 2.2. Định hướng chuyên đề lớn (Phase 2, Phase 3 & Nghiên cứu)
Toàn bộ template CloudFormation và quy ước tài nguyên ở Phase 1 được thiết kế theo hướng **module hóa (`Export` outputs)** để tái sử dụng nguyên vẹn khi mở rộng:
- **Phase 2 (Automated Error Budget Reporting):** bổ sung tác vụ định kỳ tự động tính toán lượng Error Budget tiêu thụ/còn lại và xuất báo cáo vào S3 Bucket nền tảng / gửi SNS.
- **Phase 3 (Release-Freeze Policy):** tự động kích hoạt chính sách đóng băng phát hành khi Error Budget cạn kiệt (≤ 0%).
- **Hướng nghiên cứu:** *"Lựa chọn SLI phản ánh chính xác trải nghiệm người dùng"* — dự kiến xây dựng thí nghiệm đo đạc trên AWS nhằm so sánh độ nhạy và tỉ lệ cảnh báo giả giữa SLI tầng hạ tầng (Lambda Errors/Average Duration) với SLI hướng người dùng (Tail Latency p95/p99, phân loại lỗi 4xx/5xx, tỷ lệ giao dịch thành công).

---

## 3. NGHIÊN CỨU DỊCH VỤ AWS & RÀNG BUỘC AWS LEARNER LAB

### 3.1. Các dịch vụ AWS cốt lõi sử dụng trong đề tài
| Dịch vụ AWS | Vai trò trong hệ thống | Cách áp dụng cụ thể |
| :--- | :--- | :--- |
| **AWS CloudFormation** | Infrastructure as Code (IaC) | Định nghĩa hạ tầng dưới dạng YAML (`foundation.yaml` ở Tuần 1, mở rộng `monitoring.yaml` ở Tuần 2–3), áp dụng Tag nhất quán và dễ dàng dọn dẹp bằng `delete-stack`. |
| **AWS Lambda** | Sample Application (Serverless) | Chạy ứng dụng mẫu ở Tuần 2 hỗ trợ chế độ bình thường / gây lỗi / tạo độ trễ nhân tạo để kiểm thử SLO mà không tốn chi phí EC2 chạy 24/7. |
| **Amazon CloudWatch** | Thu thập SLI, Burn-rate Alarms & Dashboard | Lưu trữ standard/custom metrics, tính toán Error Rate & Burn-rate bằng **Metric Math**, cấu hình **Burn-rate Alarms** và dựng **CloudWatch Dashboard**. |
| **Amazon SNS** | Kênh phân phối cảnh báo | Nhận sự kiện từ CloudWatch Alarms và gửi thông báo Email phân mức độ (`CRITICAL` / `WARNING`) tới người vận hành. |
| **Amazon S3 (Foundation)** | Lưu trữ template & artifacts | Lưu CloudFormation templates, gói triển khai Lambda và báo cáo SLO (tái sử dụng cho Phase 2); bật mã hóa AES256, Versioning và chặn truy cập công khai. |

### 3.2. Tuân thủ ràng buộc AWS Learner Lab
| Ràng buộc đề bài | Giải pháp tuân thủ đã thực hiện |
| :--- | :--- |
| Chỉ dùng `us-east-1` hoặc `us-west-2` | Cố định toàn bộ tài nguyên và lệnh triển khai tại region **`us-east-1`** (N. Virginia). |
| Dùng `LabRole` / `LabInstanceProfile`, **không tạo IAM User/Role mới** | Không khai báo `AWS::IAM::Role` hoặc `AWS::IAM::User` trong template; tái sử dụng `arn:aws:iam::460825378395:role/LabRole` đã kiểm tra sẵn. |
| Giới hạn EC2 (`nano`–`large`, ≤ 9 instances, ≤ 32 vCPU) & EBS ≤ 100 GB | Chọn kiến trúc **Serverless (Lambda)** nên sử dụng **0 EC2 instance / 0 GB EBS**, tối ưu chi phí và không vi phạm giới hạn tài nguyên. |
| Bắt buộc gắn Tag `Project` / `Owner` | Gắn tự động 5 tag (`Project`, `Owner`, `Environment`, `ManagedBy`, `Phase`) thông qua CloudFormation cho toàn bộ tài nguyên. |
| Dừng/xóa tài nguyên sau phiên lab & báo cáo chi phí | Kiểm tra ngân sách cuối phiên (`Used $0 of $50`), không có tài nguyên tính phí theo giờ chạy ngầm. |

---

## 4. THIẾT KẾ KIẾN TRÚC & ĐẶC TẢ SLO SƠ BỘ (V1)

### 4.1. Sơ đồ kiến trúc tổng thể (Architecture Diagram)
![Architecture Diagram](../evidence/week1/07-architecture-diagram.png)

**Tóm tắt luồng hoạt động chính:**
1. Mã nguồn hạ tầng (`infra/`) được quản lý trên GitHub và triển khai thông qua **AWS CloudFormation**.
2. Tuần 1 triển khai lớp **Foundation** gồm S3 Artifacts Bucket, SNS Alert Topic (gắn đầy đủ 5 tag), đồng thời xác minh **Default VPC** (`vpc-013ac4d4e7bffd562`) và **IAM `LabRole`**.
3. Tuần 2–3 triển khai **Sample Lambda Application** sử dụng `LabRole`, đẩy dữ liệu đo lường lên **CloudWatch Metrics & Logs**.
4. **CloudWatch Metric Math** đánh giá liên tục tốc độ đốt Error Budget (Burn-rate) và kích hoạt **CloudWatch Alarms** gửi qua **SNS Topic** đến Email người vận hành.
5. **CloudWatch Dashboard** tổng hợp trực quan các chỉ số SLI, SLO, Error Budget và trạng thái cảnh báo.

**Lý do không đặt Lambda trong Private Subnet VPC:** Lambda chạy ngoài VPC mặc định có thể giao tiếp trực tiếp với CloudWatch và SNS mà không cần cấp phát **NAT Gateway** (tránh phát sinh chi phí cố định theo giờ không cần thiết trên AWS Learner Lab).

### 4.2. Đặc tả SLI / SLO / Burn-rate sơ bộ (Bản v1)
*(Chi tiết đầy đủ xem tại file [`docs/slo-design-v1.md`](slo-design-v1.md))*

| Loại SLO | Định nghĩa SLI | Mục tiêu SLO (30 ngày) | Error Budget | Ngưỡng Burn-rate dự kiến |
| :--- | :--- | :---: | :---: | :--- |
| **Availability** | Tỉ lệ request thành công (không lỗi hệ thống/Lambda Error) trên tổng số request | **99.9%** | **0.1%** (~43.2 phút/30 ngày) | **Fast Burn:** 14.4x (1h & 5m) → Critical<br/>**Slow Burn:** 6.0x (6h & 30m) → Warning |
| **Latency** | Tỉ lệ request hợp lệ có thời gian xử lý ≤ 500ms trên tổng số request hợp lệ | **99.0%** | **1.0%** (~7.2 giờ/30 ngày) | **Fast Burn:** 14.4x (1h & 5m) → Critical |

---

## 5. THIẾT LẬP HẠ TẦNG NỀN TẢNG (FOUNDATION) & CHIẾN LƯỢC TAGGING

### 5.1. Quy ước đặt tên (Naming Convention) & Tagging Strategy
- **Naming Convention:** `<project>-<component>-<env>` (chữ thường, dấu gạch ngang), riêng S3 thêm `<account-id>-<region>` để đảm bảo duy nhất toàn cầu.
- **Tagging bắt buộc trên 100% tài nguyên:**
  - `Project`: `sre-slo-monitoring`
  - `Owner`: `NguyenLeMinhHien-24110015`
  - `Environment`: `dev`
  - `ManagedBy`: `CloudFormation`
  - `Phase`: `Week1-Foundation`

### 5.2. Hạ tầng nền tảng đã triển khai thực tế ở Tuần 1
1. **IAM `LabRole`:** Đã kiểm tra và xác nhận ARN `arn:aws:iam::460825378395:role/LabRole` cùng 7 policy được cấp sẵn bởi Learner Lab (không tạo mới bất kỳ IAM User/Role nào).
2. **Mạng nền tảng (VPC):** Đã kiểm tra Default VPC `vpc-013ac4d4e7bffd562` (IPv4 CIDR `172.31.0.0/16`, trạng thái `Available`) tại `us-east-1`.
3. **CloudFormation Stack `sre-slo-foundation`** (triển khai lúc `2026-12-11 19:23:09 UTC+0700` từ [`infra/foundation.yaml`](../infra/foundation.yaml), trạng thái **`CREATE_COMPLETE`**):
   - **Amazon S3 Bucket:** `sre-slo-monitoring-artifacts-460825378395-us-east-1` (`arn:aws:s3:::sre-slo-monitoring-artifacts-460825378395-us-east-1`) — bật mã hóa AES256, bật Versioning, bật Block All Public Access, Lifecycle Rule xóa phiên bản cũ sau 30 ngày, gắn đầy đủ 5 user-defined tags.
   - **Amazon SNS Topic:** `sre-slo-monitoring-slo-alerts-dev` (`arn:aws:sns:us-east-1:460825378395:sre-slo-monitoring-slo-alerts-dev`) — Display Name `SLO Alerts (dev)`, gắn đầy đủ 5 tags, đã xác nhận Email Subscription (`hien05082006@gmail.com` — trạng thái **`Confirmed`**).
   - **CloudFormation Exports (3 exports):** `sre-slo-monitoring-dev-ArtifactsBucketName`, `sre-slo-monitoring-dev-ArtifactsBucketArn`, `sre-slo-monitoring-dev-SloAlertTopicArn` sẵn sàng để stack Tuần 2–3 gọi lại bằng `Fn::ImportValue`.
4. **Quản lý mã nguồn (Git):** Đẩy toàn bộ template IaC, tài liệu SLO, sơ đồ kiến trúc và minh chứng lên https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud kèm `.gitignore` loại trừ credentials AWS.

---

## 6. MINH CHỨNG THỰC THI (EVIDENCE) & BÁO CÁO CHI PHÍ TUẦN 1

> **Ghi chú kiểm tra:** Toàn bộ ảnh chụp dưới đây được chụp toàn màn hình trực tiếp từ tài khoản AWS Learner Lab (`4608-2537-8395`), hiển thị đầy đủ **Account ID**, **Region (`us-east-1`)** và **thời gian thực hiện trên thanh taskbar**.

### 6.1. Kiểm tra IAM `LabRole` (không tạo mới IAM Role)
![IAM LabRole](../evidence/week1/01-labrole-iam.jpg)
*Hình 6.1: IAM Role `LabRole` có sẵn trên AWS Learner Lab — Account ID `4608-2537-8395` | Region: Global (`us-east-1`) | Thời gian: 19:26 ngày 11/12/2026.*

### 6.2. Kiểm tra Default VPC tại `us-east-1`
![Default VPC](../evidence/week1/02-default-vpc.jpg)
*Hình 6.2: Default VPC `vpc-013ac4d4e7bffd562` (CIDR `172.31.0.0/16`, trạng thái `Available`) — Account ID `4608-2537-8395` | Region: `us-east-1` | Thời gian: 19:27 ngày 11/12/2026.*

### 6.3. Triển khai thành công CloudFormation Stack `sre-slo-foundation`
![CloudFormation Stack Complete](../evidence/week1/03-cfn-stack-complete.jpg)
*Hình 6.3: CloudFormation Stack `sre-slo-foundation` đạt `CREATE_COMPLETE` lúc 19:23:09 UTC+0700 cùng 6 Outputs & Exports — Account ID `4608-2537-8395` | Region: `us-east-1` | Thời gian: 19:27 ngày 11/12/2026.*

### 6.4. Amazon S3 Artifacts Bucket & Tagging (`Project`, `Owner`)
![S3 Bucket Tags](../evidence/week1/04-s3-bucket-tags.jpg)
*Hình 6.4: S3 Bucket `sre-slo-monitoring-artifacts-460825378395-us-east-1` với 5 User-defined tags (`Project=sre-slo-monitoring`, `Owner=NguyenLeMinhHien-24110015`, `Environment=dev`, `ManagedBy=CloudFormation`, `Phase=Week1-Foundation`) và Default encryption — Thời gian: 19:28 ngày 11/12/2026.*

### 6.5. Amazon SNS Alert Topic & Email Subscription (`Confirmed`)
![SNS Topic Confirmed](../evidence/week1/05-sns-topic-tags.jpg)
*Hình 6.5: SNS Topic `sre-slo-monitoring-slo-alerts-dev` với Email Subscription `hien05082006@gmail.com` đã xác nhận (`Confirmed`) — Account ID `4608-2537-8395` | Region: `us-east-1` | Thời gian: 19:32 ngày 11/12/2026.*

### 6.6. Báo cáo chi phí & Trạng thái tài nguyên cuối phiên Tuần 1
![Billing and Budget Week 1](../evidence/week1/06-cost-billing-week1.jpg)
*Hình 6.6: Màn hình ngân sách AWS Academy Learner Lab (`ALLv2EN-US-LTI13-197937`) cuối phiên Tuần 1 hiển thị `Used $0 of $50` — Thời gian: 19:34 ngày 11/12/2026.*

- **Chi phí phát sinh Tuần 1:** **`$0.00 / $50.00`** (ngân sách AWS Learner Lab còn nguyên 100%).
- **Trạng thái tài nguyên & Cleanup cuối phiên:** Không có EC2 instance, NAT Gateway hay dịch vụ tính phí theo giờ nào đang chạy; hạ tầng nền tảng chỉ gồm S3 bucket rỗng và SNS Topic (chi phí `0 USD`) sẵn sàng cho Tuần 2 và có thể dọn sạch bất cứ lúc nào bằng lệnh `aws cloudformation delete-stack --stack-name sre-slo-foundation` trước khi bấm **End Lab**.

---

## 7. KHAI BÁO SỬ DỤNG AI & KẾ HOẠCH TUẦN 2

### 7.1. Khai báo minh bạch việc sử dụng công cụ AI (AI Assistance Disclosure)
- **Công cụ đã sử dụng:** Antigravity (AI Coding Assistant)
- **Các phần có AI hỗ trợ:**
  - Tra cứu công thức Multi-window Burn-rate theo thực hành Google SRE và cách biểu diễn bằng CloudWatch Metric Math.
  - Hỗ trợ sinh khung cấu trúc template CloudFormation `infra/foundation.yaml`, sơ đồ kiến trúc `docs/architecture.drawio` và dàn ý tài liệu Tuần 1.
- **Phần sinh viên tự thực hiện, kiểm chứng và chịu trách nhiệm:**
  - Tự rà soát toàn bộ từng khối cấu hình trong `infra/foundation.yaml` (encryption AES256, public access block, lifecycle, tagging và tuân thủ `LabRole`).
  - Tự triển khai thực tế trên tài khoản AWS Learner Lab (`4608-2537-8395`, region `us-east-1`), xác nhận Email SNS, kiểm tra tag/VPC/chi phí, chụp đầy đủ ảnh minh chứng và quản lý phiên bản trên GitHub.
  - Sinh viên hiểu rõ và sẵn sàng giải thích toàn bộ thiết kế kiến trúc, công thức SLO/Burn-rate cũng như từng dòng cấu hình trong buổi vấn đáp.

### 7.2. Kế hoạch Tuần 2 (Core Implementation & Component Testing)
1. Viết mã nguồn **Sample Lambda Application** (`src/sample_app.py`) hỗ trợ kịch bản bình thường, tiêm lỗi (error injection) và tiêm độ trễ (latency injection).
2. Viết CloudFormation template `infra/monitoring.yaml` tái sử dụng `LabRole` (`arn:aws:iam::460825378395:role/LabRole`) và `Fn::ImportValue` từ `sre-slo-foundation` để triển khai Lambda, CloudWatch Custom Metrics/EMF, Burn-rate Alarms và kết nối SNS Topic.
3. Thực hiện kiểm thử từng thành phần (component testing): tiêm lỗi/độ trễ giả lập để xác nhận CloudWatch Alarm chuyển sang `ALARM` và gửi Email cảnh báo thật qua SNS.
