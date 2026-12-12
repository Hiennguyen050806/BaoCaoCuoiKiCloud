# Tài liệu Đặc tả SLO (SLO Documentation — Bản nháp v1)

> **Phiên bản:** v1.0 (Tuần 1 — Thiết kế nền tảng)  
> **Dịch vụ mục tiêu:** Sample Serverless API / Application (`sre-slo-sample-app`)  
> **Nền tảng triển khai:** AWS Learner Lab (`us-east-1` / `us-west-2`)  
> **Cửa sổ tuân thủ (Compliance Window):** 30 ngày trượt (30-day rolling window)

---

## 1. Mục tiêu của chương trình SRE dựa trên SLO
Thay vì chỉ đặt ngưỡng cảnh báo tĩnh theo tài nguyên hạ tầng (như CPU > 80%), hệ thống giám sát tập trung vào **độ tin cậy nhìn từ trải nghiệm người dùng** thông qua bộ ba **SLI – SLO – Error Budget** và cơ chế cảnh báo **Multi-Window Burn-rate** theo thực hành Google SRE Workbook.

---

## 2. Định nghĩa SLI, SLO và Error Budget

| Chỉ số | Định nghĩa SLI (Công thức đo) | Nguồn dữ liệu CloudWatch | Mục tiêu SLO (30 ngày) | Error Budget (30 ngày) |
| :--- | :--- | :--- | :---: | :---: |
| **Availability (Tính sẵn sàng)** | $\text{SLI}_{\text{avail}} = \frac{\text{Good Requests}}{\text{Total Requests}} \times 100\%$ <br/> *(Good = Invocation không lỗi / HTTP 2xx–4xx hợp lệ, loại trừ lỗi 5xx và Lambda Error)* | `AWS/Lambda` (`Invocations`, `Errors`) hoặc Custom Namespace `SRE/SampleApp` (`GoodRequests`, `TotalRequests`) | **99.9%** | **0.1%** <br/> (~43.2 phút downtime tương đương / 30 ngày) |
| **Latency (Độ trễ phản hồi)** | $\text{SLI}_{\text{lat}} = \frac{\text{Requests with Duration} \le 500\text{ ms}}{\text{Total Valid Requests}} \times 100\%$ | Custom Namespace `SRE/SampleApp` (`FastRequests`, `TotalRequests`) & `AWS/Lambda` (`Duration` p95/p99) | **99.0%** <br/> *(99% request phản hồi ≤ 500ms)* | **1.0%** <br/> (~7.2 giờ vượt ngưỡng tương đương / 30 ngày) |

### Quy đổi nhanh ngân sách lỗi (Error Budget)
- Với **Availability SLO = 99.9%** ($\text{Error Budget} = 1 - 0.999 = 0.001 = 0.1\%$):
  - Trong 100,000 request trong 30 ngày, hệ thống chỉ được phép tối đa **100 request lỗi**.
- Với **Latency SLO = 99.0%** ($\text{Error Budget} = 1 - 0.990 = 0.01 = 1.0\%$):
  - Trong 100,000 request trong 30 ngày, tối đa **1,000 request** được phép có độ trễ > 500ms.

---

## 3. Chính sách cảnh báo theo Burn-rate (Multi-Window Burn-rate Alerting)

**Burn-rate** đo tốc độ tiêu thụ Error Budget so với tốc độ tiêu thụ đều trong 30 ngày:
$$\text{Burn Rate} = \frac{\text{Error Rate quan sát trong cửa sổ}}{\text{Error Budget mục tiêu}}$$
Ví dụ với Availability SLO 99.9% ($\text{Error Budget} = 0.001$):
- Nếu Burn-rate = **1x** (tỉ lệ lỗi = 0.1%): tiêu hết 100% Error Budget sau đúng **30 ngày**.
- Nếu Burn-rate = **14.4x** (tỉ lệ lỗi = 1.44%): tiêu hết 100% Error Budget chỉ sau **~50 giờ** (đốt **2% budget trong 1 giờ**).
- Nếu Burn-rate = **6x** (tỉ lệ lỗi = 0.6%): tiêu hết 100% Error Budget sau **5 ngày** (đốt **5% budget trong 6 giờ**).

### Bảng cấu hình cảnh báo dự kiến (Tuần 2–3)

| Mức độ cảnh báo | Loại SLO | Burn-rate | Cửa sổ dài (Long) | Cửa sổ ngắn (Short) | Budget tiêu thụ | Kênh SNS / Hành động |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Critical (Page)** | Availability (99.9%) | **14.4x** | 1 giờ | 5 phút | 2% / 1h | Gửi SNS Email `[CRITICAL]` — Can thiệp ngay |
| **Warning (Ticket)** | Availability (99.9%) | **6.0x** | 6 giờ | 30 phút | 5% / 6h | Gửi SNS Email `[WARNING]` — Kiểm tra trong ca |
| **Critical (Page)** | Latency (99.0%, ≤500ms) | **14.4x** | 1 giờ | 5 phút | 2% / 1h | Gửi SNS Email `[CRITICAL]` — Kiểm tra suy giảm hiệu năng |

> **Lý do dùng cặp cửa sổ (Long + Short):** Cửa sổ dài đảm bảo sự cố đủ lớn để đáng báo động; cửa sổ ngắn đảm bảo sự cố **vẫn đang tiếp diễn** (giảm cảnh báo giả / alert fatigue khi sự cố đã tự phục hồi). Trong CloudWatch, cặp điều kiện này có thể triển khai bằng **Composite Alarm** kết hợp 2 Metric Math Alarms (1 cho Long window, 1 cho Short window).

### Công thức CloudWatch Metric Math dự kiến (cho Availability 99.9%)
- `m1`: `Errors` (Sum trong chu kỳ cửa sổ)
- `m2`: `Invocations` (Sum trong chu kỳ cửa sổ)
- `e1` (Error Rate): `IF(m2 > 0, m1 / m2, 0)`
- `e2` (Burn Rate): `e1 / 0.001`
- Ngưỡng kích hoạt Alarm:
  - Fast Burn Alarm: `e2 >= 14.4`
  - Slow Burn Alarm: `e2 >= 6.0`

---

## 4. Kế hoạch kiểm thử SLO ở Tuần 2–4
- **Kịch bản bình thường (Baseline):** Gửi traffic ổn định với tỉ lệ lỗi 0% và độ trễ ~100ms → Dashboard hiển thị SLI = 100%, Burn-rate = 0x, tất cả Alarm ở trạng thái `OK`.
- **Kịch bản Fast Burn (Fault Injection):** Bật chế độ gây lỗi ≥ 5% trên Lambda (vượt xa ngưỡng 1.44%) trong 5–10 phút → Fast Burn Alarm chuyển `ALARM` và gửi Email qua SNS.
- **Kịch bản Latency Degradation:** Bật độ trễ nhân tạo 700ms cho ≥ 20% request → Latency Burn-rate Alarm kích hoạt `ALARM` và hiển thị rõ trên CloudWatch Dashboard.

---

## 5. Định hướng mở rộng (Phase 2, Phase 3 & Hướng nghiên cứu)
- **Phase 2 (Automated Error Budget Reporting):** Thêm Lambda chạy định kỳ (hằng ngày/tuần) truy vấn CloudWatch Metrics để tính lượng Error Budget còn lại, lưu báo cáo JSON/HTML lên S3 Bucket nền tảng và gửi bản tin qua SNS.
- **Phase 3 (Release-Freeze Policy):** Tích hợp quy tắc khi Error Budget còn lại ≤ 0% sẽ tự động bật cờ `release_freeze=true` để chặn các bản phát hành tính năng mới (chỉ cho phép bản vá độ tin cậy/bảo mật).
- **Hướng nghiên cứu (Research Direction):** *"Lựa chọn SLI phản ánh sát nhất trải nghiệm người dùng"* — thiết kế thực nghiệm so sánh trên AWS giữa các SLI phía hạ tầng (Lambda Errors/Duration trung bình) với SLI phía trải nghiệm người dùng (tail latency p95/p99, phân loại lỗi 4xx vs 5xx, tỷ lệ request tốt theo từng loại nghiệp vụ).
