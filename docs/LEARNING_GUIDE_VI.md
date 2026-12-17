# Hướng dẫn học SFA / RTM theo JD

## 1. Domain và vai trò
RTM (Route-to-Market) là cách hàng từ nhà sản xuất qua nhà phân phối tới điểm bán. SR (Sales Representative) đi tuyến, ghé outlet, ghi nhận đơn hàng; SS (Sales Supervisor) giám sát, ASM (Area Sales Manager) quản lý địa bàn. SFA hỗ trợ kế hoạch ghé thăm và ghi nhận thực thi; DMS quản lý hoạt động nhà phân phối; SAP/ERP quản lý giao dịch doanh nghiệp. Đây là mô hình khái niệm, không phải kiến trúc thật của PACE.

## 2. Thực hành từng bước (4 buổi)
1. **Master data / SFA operations (90 phút):** đọc outlets.csv, phân biệt outlet/route/SR/distributor. Mở master_upload_staging.csv và master_exceptions.csv; tìm O001 trùng, O999 route sai. Sửa staging trong bản copy, kiểm tra unique ID, FK route/distributor/region và ownership. SOP: RTM xác nhận, thử trên môi trường test, lưu file/version/approval, upload, kiểm số dòng trước–sau và spot check. Không ghi đè master production.
2. **Field execution (90 phút):** chạy run_project.py; đọc SQL views. Tự tính compliance = 1523/1680; strike = 1099/1523; productive ratio = 1099/1680. Nhìn route R12, tách nguyên nhân bỏ visit và ghé nhưng không có đơn. Hỏi SS về lịch, vị trí, loại cửa hàng và hàng tồn trước khi đề xuất. ND tính theo SKU từ numeric_distribution.csv; order capture không đồng nghĩa giao hàng.
3. **Reconciliation và support (90 phút):** đọc reconciliation_exceptions.csv; đối chiếu order_id và giá trị. Với missing DMS kiểm tra cutoff/sync/ID; missing SAP kiểm tra posting/cancellation; amount mismatch xem giá, promotion, thuế và đơn vị. Ghi ticket có ID, thời điểm, bước tái hiện, expected/actual, priority, owner, evidence, SLA, retest, close. Không gửi PII hoặc mật khẩu. Đọc tickets.csv chỉ là ví dụ.
4. **BI và phỏng vấn (90 phút):** import CSV vào Power BI; tạo relationships và measures theo blueprint. Kiểm số liệu với SQL rồi tự trình bày 3 insight bằng tiếng Anh. Thêm ảnh Power BI thực tế vào GitHub chỉ sau khi tự dựng.

## 3. Operations playbook
- Access / device: xác minh user, role, territory đã được duyệt; ghi phiên bản app và lỗi đồng bộ, không yêu cầu mật khẩu; dùng quy trình reset chính thức; escalate vendor nếu tái hiện được.
- Price / promotion / target: đọc template, kiểm SKU, date range, overlap, discount, target >=0 và phê duyệt. Test trước upload, so sánh row count và spot-check giá/đơn sau upload. Template chỉ là bản mô phỏng, không đúng format vendor thật.
- UAT: chuẩn bị preconditions, test data, expected và actual. Test positive (SR đúng vùng, price đúng ngày), negative (duplicate outlet, invalid route, expired promo, user sai role), regression (order capture sau release). Không gọi manual case là PASS nếu chưa chạy. 6 automated checks trong results là test dữ liệu; không phải UAT vendor.
- User training: demo SR check route, visit, capture order, sync; SS xem compliance/strike, ASM xem gap vùng. Cho user làm lại và xác nhận theo checklist.

## 4. Interview mini cases
**Why low strike rate?** “I would separate visit compliance from conversion, validate data completeness, segment by route, outlet and SR, then review inventory and pricing with RTM before recommending action.”
**What if sales disagree?** “Reconcile at order ID, align extraction cutoff and status definitions, classify missing versus mismatched records, log evidence and assign ownership.”
**Have you used PACE?** “Not in production. My transferable experience is sales reporting, data quality, Power BI and UAT; I built a synthetic SFA case to learn field execution and reconciliation.”
**How do you test a price upload?** “Validate SKU keys, date ranges, duplicates, approved prices and promotion rules, test in a controlled environment, compare pre/post record counts and verify sample orders.”

## 5. GitHub
Tạo repository sfa-rtm-field-execution-analytics. Upload nội dung thư mục (không upload ZIP nguyên cục); giữ README.md ở gốc. Sau khi chạy lại và tự hiểu kết quả mới đưa lên LinkedIn/CV như personal project on synthetic data. Không đưa số liệu demo thành thành tích công ty.
