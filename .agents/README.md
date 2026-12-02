# Quy định phân công và báo cáo theo nhóm

Làm việc trực tiếp trên `master`. Mỗi [nhóm công việc](GROUPS.md) theo dõi các mã Txx trong một báo cáo ở `reports/`.

## Khi bắt đầu triển khai

1. Đọc [AGENTS.md](../AGENTS.md), [PROJECT_CONTEXT.md](../PROJECT_CONTEXT.md), [TASKS.md](../TASKS.md) và phạm vi nhóm trong [GROUPS.md](GROUPS.md).
2. Kiểm tra trạng thái Git và đầu vào thực tế. Mở báo cáo `reports/<nhom>.md` đã khởi tạo, ghi người phụ trách, commit đầu vào và các Txx nhận làm; [mẫu báo cáo](REPORT_TEMPLATE.md) dùng khi cần bổ sung biểu mẫu.
3. Phối hợp schema dữ liệu, API và adapter trước khi sửa các phần giao nhau. Tái sử dụng công cụ hiện có; đường dẫn dự kiến không chứng minh chức năng đã hoạt động.
4. Sau mỗi mốc, cập nhật báo cáo của nhóm với Txx liên quan, file/commit/run ID, lệnh kiểm tra, kết quả, giới hạn và bước tiếp theo.
5. Người tích hợp đọc báo cáo cùng diff/log rồi cập nhật tiến độ chung trong `TASKS.md`; không để mọi nhóm sửa lại toàn bộ bảng tiến độ.

## Quy tắc báo cáo

- Trạng thái nhóm: **Chưa bắt đầu**, **Đang làm**, **Bị chặn**, **Sẵn sàng review**, **Đã tích hợp**. Mỗi Txx trong nhóm vẫn theo dõi mức hoàn thành riêng.
- Chỉ báo cáo việc đã thực hiện. Tạo nhánh, có kế hoạch hoặc chạy mock không phải bằng chứng đã có corpus, mô hình hay kết quả nghiên cứu.
- Lưu lệnh, môi trường, kết quả quan sát và log; không ghi kiểm tra đạt khi chưa chạy. Giữ lại lỗi/giới hạn đã phát hiện.
- Nhóm chỉ cập nhật báo cáo của mình trong `.agents/reports/`; phân công trong `GROUPS.md` chỉ đổi khi điều chỉnh phạm vi.
- Quyết định, giao tiếp và tiêu chí vẫn nằm tại tài liệu dự án tương ứng; báo cáo dẫn tới bằng chứng thay vì chép lại toàn bộ nội dung.
- Giữ đầu vào dùng chung chỉ đọc và tách đầu ra theo từng lần chạy.

## Review và bàn giao

Review diff trên `master`, đối chiếu các Txx với file, log và kết quả kiểm tra thực tế. Ghi kết luận **Đạt / Cần sửa / Chưa đủ bằng chứng**, người/ngày review và việc còn lại. Cập nhật `TASKS.md` theo từng Txx khi có bằng chứng mới.
