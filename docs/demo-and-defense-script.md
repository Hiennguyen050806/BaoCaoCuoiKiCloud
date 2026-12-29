# KỊCH BẢN QUAY DEMO VIDEO (<= 10 PHÚT) & BỘ CÂU HỎI VẤN ĐÁP (AUTHORSHIP CHECK)

> **Sinh viên:** Nguyễn Lê Minh Hiển — MSSV: `24110015` — Lớp: `261CLCO332779_04`  
> **Đề tài:** Observability-as-Code: Dashboards, Alarms, and SLOs Defined in CloudFormation (Phase 1)  
> **Thời lượng mục tiêu Video Demo:** **8 phút 30 giây** (an toàn dưới giới hạn `<= 10 phút`)

---

## PHẦN 1: KỊCH BẢN QUAY DEMO VIDEO CHI TIẾT (8 PHÚT 30 GIÂY)

### Chuẩn bị trước khi bấm Record (để video mượt, không bị mất thời gian chờ)
1. Mở sẵn 5 tab trên trình duyệt:
   - **Tab 1:** GitHub Repo `https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud`
   - **Tab 2:** Sơ đồ kiến trúc `docs/architecture.drawio` (hoặc ảnh PNG xuất từ draw.io)
   - **Tab 3:** AWS CloudShell (`us-east-1`, đã `cd BaoCaoCuoiKiCloud` và đã deploy sẵn 2 stacks + chạy sẵn `trigger` trước đó để Dashboard có dữ liệu đẹp)
   - **Tab 4:** CloudWatch → Dashboards → `sre-slo-monitoring-slo-dashboard-dev` (chọn khung `1h`) + CloudWatch Alarms
   - **Tab 5:** Gmail (`hien05082006@gmail.com`) mở sẵn 2 thư minh chứng (`ALARM` và `OK:`)

### Timeline & Lời thoại từng cảnh

| Mốc thời gian | Màn hình hiển thị | Lời thoại ngắn gọn (đọc tự nhiên, đúng trọng tâm) |
| :---: | :--- | :--- |
| **0:00 – 0:45** | **Tab 1 & Tab 2** (GitHub + Sơ đồ kiến trúc) | *"Xin chào thầy, em là Nguyễn Lê Minh Hiển, MSSV 24110015. Đề tài của em là Observability-as-Code: xây dựng bộ mẫu giám sát SRE dựa trên SLO bằng AWS CloudFormation trên AWS Learner Lab `us-east-1`. Thay vì cảnh báo theo ngưỡng CPU truyền thống dễ gây cảnh báo giả, hệ thống định nghĩa Availability SLO 99.9%, Latency SLO 99.0% (`<= 500ms`), và sử dụng Multi-Window Burn-rate Alarms."* |
| **0:45 – 1:45** | **Tab 2** (Chỉ vào từng lớp trong sơ đồ kiến trúc) | *"Hệ thống gồm 2 CloudFormation stacks với 16 tài nguyên: Stack 1 `sre-slo-foundation` tạo S3 bucket bật AES256, Block Public Access, TLS-only policy và SNS Topic rồi Export ARN. Stack 2 `sre-slo-monitoring` tạo SSM Parameter Store lưu cấu hình SLO, Sample Lambda App tái sử dụng động `LabRole` không tạo IAM mới, 9 CloudWatch Alarms và Dashboard v2. Toàn bộ là Serverless nên chi phí giữ ở mức `$0.00`."* |
| **1:45 – 3:00** | **Tab 3** (CloudShell) chạy:<br>`python3 scripts/validate_templates.py`<br>`python3 -m unittest discover -s tests -v`<br>`bash scripts/deploy_all.sh` | *"Em chứng minh tính tái tạo và idempotent của IaC: đầu tiên chạy validator tĩnh kiểm tra cú pháp, LabRole, Tags và 4 unit tests cho Lambda EMF — tất cả đều PASS. Tiếp theo chạy `deploy_all.sh` triển khai cả 2 stacks và in ra 7 Stack Outputs gồm tên S3, SNS Topic ARN và SSM Parameter `/sre-slo-monitoring/dev/slo-config`."* |
| **3:00 – 4:15** | **Tab 3** (CloudShell) chạy:<br>`bash scripts/security_audit.sh` | *"Tiếp theo em chạy script kiểm toán bảo mật tự động `security_audit.sh` trực tiếp trên AWS. Kết quả đạt 8/8 PASS: S3 mã hóa AES256, chặn public access 4/4, chính sách chặn HTTP thường chỉ cho HTTPS/TLS, bật Versioning, Lambda dùng `LabRole`, LogGroup retention 7 ngày, SSM Parameter Store và đủ 5 Mandatory Tags."* |
| **4:15 – 5:45** | **Tab 3** (chạy `run_week3_e2e.sh status`) → **Tab 4** (CloudWatch Alarms & Dashboard v2) | *"Ở phần kiểm thử End-to-End, khi chạy kịch bản tiêm lỗi và độ trễ `trigger`, Lambda in log JSON theo chuẩn CloudWatch EMF xuất 6 custom metrics vào namespace `SRE/SampleApp`. Trên CloudWatch Dashboard v2, thầy có thể thấy rõ: Availability & Latency Burn-rate vượt xa ngưỡng `14.4x`, Widget #7 hiển thị chính xác `% Error Budget Remaining` 30 ngày (sau khi em sửa lỗi Metric Math `MAX` sang biểu thức `IF` lồng nhau)."* |
| **5:45 – 6:45** | **Tab 4** (Phóng to Widget #8) → **Tab 5** (Gmail `ALARM` & `OK:`) | *"Điểm nghiên cứu nổi bật nằm ở Widget #8: trong cùng kịch bản tiêm độ trễ, chỉ số trung bình tầng hạ tầng Infra Average Duration chỉ khoảng `227ms` (dưới ngưỡng 500ms, rất dễ bỏ sót lỗi), nhưng chỉ số hướng người dùng `p95`/`p99` nhảy lên `750ms` và lập tức kích hoạt Composite Alarm gửi email `ALARM` về Gmail. Khi chạy kịch bản `recover` gửi traffic sạch trong 5 phút, cửa sổ ngắn `5m` trở về `OK` giúp Composite Alarm tự động Fast Reset và gửi ngay email phục hồi `OK:`."* |
| **6:45 – 8:00** | **AWS Billing / Cost Explorer** → **Tab 3** (chạy `cleanup_all.sh --include-foundation`) | *"Về chi phí, màn hình Billing xác nhận tổng chi phí thực tế trong cả 4 tuần là `$0.00`. Cuối cùng, em chạy `cleanup_all.sh --include-foundation` để xóa sạch toàn bộ tài nguyên theo đúng thứ tự phụ thuộc `monitoring` trước, làm rỗng S3 rồi xóa `foundation`, bảo đảm không phát sinh chi phí ngầm sau khi End Lab."* |
| **8:00 – 8:30** | **Tab 1 / Slide kết luận** | *"Tóm lại, Phase 1 đã hoàn thành đầy đủ IaC, bảo mật 8/8, kiểm thử E2E và nghiên cứu so sánh SLI, sẵn sàng tái sử dụng để mở rộng sang Phase 2 (Automated Error Budget Reporting) và Phase 3 (Release-Freeze Policy). Cảm ơn thầy đã theo dõi!"* |

---

## PHẦN 2: BỘ 10 CÂU HỎI VẤN ĐÁP (AUTHORSHIP CHECK) & CÁCH TRẢ LỜI GHI ĐIỂM

1. **Tại sao chọn Serverless (Lambda) thay vì EC2 + Application Load Balancer?**
   - Khớp đúng 4 dịch vụ yêu cầu (CloudFormation, Lambda, CloudWatch, SNS), không tốn chi phí cố định theo giờ (EC2/ALB/NAT Gateway) nên chi phí duy trì `$0.00` trên Learner Lab, và dễ dọn dẹp sạch 100% bằng `delete-stack`.
2. **Tại sao không gắn Lambda vào Private Subnet của VPC?**
   - Lambda ngoài VPC có thể đẩy log/metric thẳng lên CloudWatch mà không cần NAT Gateway (tiết kiệm ~$0.045/giờ + data transfer) và giảm cold-start. Default VPC (`vpc-013ac4d4e7bffd562`) vẫn được kiểm tra đầy đủ ở Tuần 1.
3. **Em xử lý quy định không được tạo IAM User/Role mới trên Learner Lab thế nào?**
   - Trong `infra/monitoring.yaml` không có tài nguyên `AWS::IAM::Role` hay `User`; Lambda tái sử dụng `LabRole` có sẵn qua tham chiếu động `!Sub 'arn:aws:iam::${AWS::AccountId}:role/LabRole'` (không hard-code Account ID) và được kiểm tra tự động bằng cả `validate_templates.py` lẫn `security_audit.sh`.
4. **CloudWatch EMF (Embedded Metric Format) là gì và tại sao dùng nó trong `src/sample_app.py`?**
   - Là chuẩn log JSON có khối `_aws.CloudWatchMetrics`. Lambda chỉ cần `print(..., flush=True)` ra CloudWatch Logs là CloudWatch tự trích xuất thành 6 custom metrics trong `SRE/SampleApp` — không cần gọi API `PutMetricData`, giảm độ trễ và tránh lỗi thiếu quyền.
5. **Tại sao phải dùng `FILL(m1, 0)` trong CloudWatch Metric Math?**
   - Vì metric lỗi (`Errors`, `SlowRequests`) là metric thưa: khi hệ thống khỏe không có lỗi, CloudWatch không ghi điểm dữ liệu `0`, dẫn đến công thức chia bị `INSUFFICIENT_DATA`. `FILL(m1, 0)` điền `0` để biểu thức tính Burn-rate luôn liên tục.
6. **Con số Burn-rate `14.4x` và `6.0x` lấy từ đâu?**
   - Theo sách Google SRE Workbook với cửa sổ 30 ngày (`720 giờ`): `14.4x` trong 1 giờ đốt đúng `14.4 / 720 = 2%` Error Budget (cạn sau ~2 ngày → CRITICAL); `6.0x` trong 6 giờ đốt `6 × 6 / 720 = 5%` Error Budget (cạn sau 5 ngày → WARNING).
7. **Tại sao Composite Alarm lại kết hợp 2 cửa sổ `ALARM(1h) AND ALARM(5m)`?**
   - Cửa sổ dài (`1h`) lọc nhiễu tránh báo giả (Alert Fatigue); cửa sổ ngắn (`5m`) đảm bảo lỗi *đang xảy ra* và tạo cơ chế **Fast Reset**: khi sửa xong lỗi, chỉ cần 5 phút sạch lỗi là cửa sổ `5m` về `OK` → Composite Alarm tự động chuyển `ALARM -> OK` và gửi email `OK:` qua `OKActions`.
8. **Công thức tính `% Error Budget Remaining` ở Widget #7 và lỗi thực tế em từng gặp là gì?**
   - Công thức: `100 - BurnRate_1h / 7.2` (vì `100% / 720h = 1 / 7.2`). Khi deploy thật Tuần 3, CloudWatch báo lỗi `Unsupported operand type(s) for MAX: 'Array(Scalar, TimeSeries)'` do dùng `MAX([0, e_araw])`; em đã sửa trong `infra/monitoring.yaml` bằng biểu thức `IF` lồng nhau `IF(ai > 0, IF(e_araw > 0, e_araw, 0), 100)` (commit `387138e`).
9. **Thứ tự xóa stack trong `cleanup_all.sh` có gì đặc biệt?**
   - Phải xóa `sre-slo-monitoring` **trước** (vì đang `Fn::ImportValue` SNS Topic ARN từ `foundation`), sau đó xóa toàn bộ object/versions trong S3 `ArtifactsBucket` (vì bucket bật Versioning không thể xóa nếu còn object/delete marker), cuối cùng mới xóa `sre-slo-foundation`.
10. **Làm thế nào để mở rộng Phase 1 sang Phase 2 & Phase 3 mà vẫn tái sử dụng IaC?**
    - Phase 1 đã Export sẵn S3 Bucket, SNS Topic ARN và lưu cấu hình SLO trên SSM Parameter Store. Phase 2 chỉ cần thêm EventBridge Schedule + Lambda Reporter xuất báo cáo Error Budget định kỳ vào chính S3/SNS này; Phase 3 thêm bước đọc trạng thái Error Budget trong CI/CD để tự động **Release Freeze** khi ngân sách lỗi `<= 0%`.
