# Vietlott Analytics

Website responsive thống kê 90 ngày, Mega 6/45 và Power 6/55. Chỉ tham khảo, không dự báo kết quả.

## Đăng website
1. Tạo repository GitHub mới, tải toàn bộ nội dung thư mục này lên (bao gồm thư mục `.github`).
2. Settings → Pages → Deploy from a branch → `main` / `(root)` → Save.
3. Settings → Actions → General: cho phép Actions chạy. Trong Workflow permissions, bật Read and write permissions nếu workflow không thể push.
4. Actions → Update Vietlott results → Run workflow để kiểm tra. Theo dõi log; chỉ khi script đọc được dữ liệu chính thức mới ghi JSON.
5. Truy cập địa chỉ GitHub Pages của repository. Website sẽ tải JSON nếu đã có dữ liệu; nếu không sẽ cho nhập CSV thủ công.

## Cập nhật
GitHub Actions chạy kiểm tra 19:30 giờ Việt Nam mỗi ngày (12:30 UTC). Lịch có thể trễ. Không có kết quả mới thì không được tự tạo số.

**Quan trọng:** Bộ trích xuất trong `scripts/update_results.py` là bản thử nghiệm có kiểm tra lỗi, chưa được xác nhận hoạt động với cấu trúc trang Vietlott hiện hành. Trang có thể không hiển thị liên kết kỳ quay ở HTML tĩnh hoặc thay đổi cách trình bày. Khi đó workflow báo lỗi và không ghi dữ liệu bịa. Cần kiểm tra log, chỉnh bộ trích xuất theo HTML thực tế hoặc dùng nguồn dữ liệu được cấp phép. Không được xem đây là hệ thống cập nhật đã vận hành thành công.

## Định dạng dữ liệu thủ công
`DD/MM/YYYY, 01 02 03 04 05 06` (một kỳ mỗi dòng). CSV/TXT cũng được hỗ trợ.

## Bảo mật và độ tin cậy
Không có đăng nhập, không có thanh toán. Không lưu dữ liệu trên server. Các bộ số gợi ý không làm tăng xác suất trúng thưởng.
