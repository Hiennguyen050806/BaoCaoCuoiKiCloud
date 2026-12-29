# HƯỚNG DẪN TỰ LÀM TUẦN 4 (FINAL TESTING, COST EXPLORER, CLEANUP & DEMO VIDEO)

Tuần 4 là tuần cuối cùng của **Phase 1**: xác minh bản vá Widget #7 trên Dashboard v2, ghi nhận chi phí tổng kết trên **AWS Cost Explorer** (theo Service & Tag), dọn dẹp sạch 100% tài nguyên cuối kỳ và quay **Demo Video (`<= 10 phút`)**.

> **QUY TẮC CHỤP ẢNH:** Chụp **TOÀN MÀN HÌNH** (không cắt sửa), thấy rõ **Account ID (`4608-2537-8395`)**, **Region (`us-east-1`)** và thời gian.

---

## BƯỚC 1: Mở AWS CloudShell & Kéo code Tuần 4 mới nhất (2 phút)
1. Mở AWS Academy Learner Lab → **Start Lab** → bấm **AWS** → kiểm tra góc trên phải là **US East (N. Virginia) `us-east-1`**.
2. Mở **CloudShell** (`>_`) và chạy:
   ```bash
   rm -rf BaoCaoCuoiKiCloud
   git clone https://github.com/Hiennguyen050806/BaoCaoCuoiKiCloud.git
   cd BaoCaoCuoiKiCloud
   python3 scripts/validate_templates.py
   python3 -m unittest discover -s tests -v
   ```

## BƯỚC 2: Deploy bản vá Widget #7 & Kiểm thử Tổng thể End-to-End (10 phút)
1. Dựng lại toàn bộ hệ thống (bản đã sửa lỗi `MAX([0, TimeSeries])` sang `IF` lồng nhau ở commit `387138e`):
   ```bash
   bash scripts/deploy_all.sh
   bash scripts/security_audit.sh
   ```
   *(Nếu bạn vừa dựng mới lại `sre-slo-foundation`, nhớ mở Gmail bấm **Confirm subscription** nếu có thư mới).*
2. Chạy kiểm thử tổng thể tạo dữ liệu cho Dashboard v2:
   ```bash
   bash scripts/run_week3_e2e.sh trigger
   ```
   - Đợi **~3 phút**, rồi chạy tiếp:
     ```bash
     bash scripts/run_week3_e2e.sh recover
     ```
   - Đợi **~5 phút**, chạy `bash scripts/run_week3_e2e.sh status` để thấy trạng thái phục hồi `OK`.
3. Mở **CloudWatch → Dashboards → `sre-slo-monitoring-slo-dashboard-dev`** (chọn khung **`1h`**), cuộn xuống **Widget #7 (*Estimated 30-Day Error Budget Remaining %*)** và **Widget #8 (*Research Comparison*)**:
   - Xác nhận Widget #7 hiển thị **biểu đồ đường `%` bình thường** (hết hoàn toàn lỗi `Unsupported operand type`).
   - 📸 **ẢNH 01 (`evidence/week4/01-dashboard-v2-widget7-fixed.png`):** Chụp toàn màn hình CloudWatch Dashboard v2 hiển thị đầy đủ Widget #7 & Widget #8.

## BƯỚC 3: Quay Demo Video (`<= 10 phút`) ngay khi hệ thống đang chạy!
- Trước khi dọn dẹp tài nguyên, hãy bật phần mềm quay màn hình (OBS / Windows Game Bar `Win + Alt + R` / Zoom) và quay theo kịch bản chi tiết trong file `docs/demo-and-defense-script.md` (dài **7–9 phút**, tuyệt đối không quá 10 phút).
- Lưu file video đặt tên: `demo-sre-slo-phase1-24110015.mp4` (hoặc upload YouTube Unlisted / Google Drive theo yêu cầu nộp bài của thầy).

## BƯỚC 4: Kiểm tra Chi phí Tổng kết trên AWS Cost Explorer / Billing (3 phút)
1. Trên AWS Console, tìm và mở **Billing and Cost Management** → **Cost Explorer** (hoặc **Bills** nếu Learner Lab giới hạn Cost Explorer).
2. Xem chi phí theo **Service** (và lọc theo Tag `Project = sre-slo-monitoring` nếu Cost Allocation Tags đã bật) xác nhận tổng chi phí cuối kỳ là **`$0.00`** (hoặc rất nhỏ).
   - 📸 **ẢNH 02 (`evidence/week4/02-cost-explorer-final.png`):** Chụp toàn màn hình trang **Bills / Cost Explorer** hiển thị tổng chi phí cuối kỳ + Account ID.

## BƯỚC 5: Dọn dẹp Sạch 100% Tài nguyên Cuối Kỳ (`cleanup_all.sh --include-foundation`) (5 phút)
1. Quay lại **CloudShell**, chạy lệnh xóa sạch cả 2 stack (`sre-slo-monitoring` trước → xóa sạch object S3 → `sre-slo-foundation`):
   ```bash
   bash scripts/cleanup_all.sh --include-foundation
   aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --region us-east-1
   ```
   - Kết quả `list-stacks` không còn stack nào của dự án (`"StackSummaries": []`).
   - 📸 **ẢNH 03 (`evidence/week4/03-final-cleanup-cloudshell.png`):** Chụp toàn màn hình CloudShell hiển thị `cleanup_all.sh --include-foundation` thành công và `list-stacks` trống.
2. Mở **CloudFormation → Stacks** trên AWS Console xác nhận danh sách active stacks trống sạch.
   - 📸 **ẢNH 04 (`evidence/week4/04-cloudformation-clean-console.png`):** Chụp toàn màn hình CloudFormation Console sạch sẽ cuối kỳ.
3. Bấm **End Lab** trên AWS Academy Learner Lab.

---

Sau khi có 4 ảnh (`01` → `04`), gửi lên để mình gắn vào `docs/week4-report.md` và `docs/final-report.md` rồi đẩy lên GitHub là hoàn tất 100%!
