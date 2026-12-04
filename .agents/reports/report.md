# Báo cáo nhóm report

## Phân công

- Người nhận phần kiểm kê và slide tiến độ ngày 03/12/2026: Codex.
- Commit đầu vào: `914e727`.
- Ngày khởi tạo báo cáo: 01/11/2026.
- Phạm vi: Báo cáo, slide và kịch bản bảo vệ.
- Đọc [phân công chung](../GROUPS.md), [quy định báo cáo](../README.md), [TASKS.md](../../TASKS.md) và [yêu cầu dự án](../../PROJECT_REQUIREMENTS.md).

## Nhiệm vụ và ranh giới

- Tài liệu báo cáo/slide/kịch bản bảo vệ trong `docs/`, bảng dẫn chứng và trích dẫn.
- Phối hợp hai nhóm kỹ thuật lấy log/manifest/phiếu chấm và bằng chứng demo; không sửa code thực nghiệm để khớp câu chuyện báo cáo.
- Đề cương chỉ chỉnh theo yêu cầu riêng và quy trình xuất PDF; không tự thay đổi phạm vi nghiên cứu.

Đường dẫn thành phần chưa tồn tại là dự kiến, không phải bằng chứng đã triển khai. Chi tiết giao tiếp và cách nạp mô hình thống nhất tại [ARCHITECTURE.md](../../ARCHITECTURE.md).

## Đầu ra cần bàn giao

- Báo cáo trình bày dữ liệu, phương pháp, thực nghiệm, demo và giới hạn với bằng chứng truy được.
- Slide và kịch bản bảo vệ nhất quán với phần đã chạy; phân biệt số liệu thực với mục tiêu kế hoạch.

**Có thể bắt đầu:** Viết tổng quan/phương pháp và cấu trúc báo cáo từ nguồn đáng tin cậy. Phần kết quả chờ T18/T22; để rõ chỗ chưa có bằng chứng.

**Kiểm tra trọng tâm:**

- Mọi số liệu truy tới log/manifest/run ID; không cộng lặp các tầng dữ liệu hoặc bịa cải thiện.
- Trích dẫn, ngày thực hiện và giới hạn nhất quán với code, dữ liệu và demo.

## Tiến độ từng Txx

Cột trạng thái nền chụp từ `TASKS.md` khi khởi tạo. Nhóm cập nhật tiến độ/kết quả mới của từng Txx; công cụ có sẵn không đồng nghĩa đã chạy với dữ liệu/mô hình thật.

| Mã | Công việc | Phụ thuộc nghiệm thu | Trạng thái nền | Tiến độ trong đợt này / bằng chứng |
| --- | --- | --- | --- | --- |
| T23 | Hoàn thiện báo cáo, bảng kết quả, trích dẫn, slide và kịch bản bảo vệ | T18, T22 | Chưa làm | Đang làm. Đã chuẩn bị slide báo cáo tiến độ dữ liệu. |

## Việc đã làm và đầu ra thực tế

Đầu vào là tám tệp thô của snapshot `intake-2026-11-01-v1`, danh mục nguồn và báo cáo kiểm định trong `data/manifests/`.

| Ngày | Txx / việc đã thực hiện | File / commit / run ID | Kết quả và giới hạn |
| --- | --- | --- | --- |
| 03/12/2026 | T23, báo cáo tiến độ dữ liệu | [Bảng kiểm kê và bốn mẫu](../../docs/bao-cao-tien-do/2026-12-03/Kiem-ke-nguon-va-mau.xlsx) · [Slide và ghi chú trình bày](../../docs/bao-cao-tien-do/2026-12-03/Bao-cao-kiem-ke-nguon.pptx) | 8 nguồn, 527 dòng thô, 0 bản ghi được duyệt huấn luyện. |

## Kiểm tra đã chạy

| Ngày | Lệnh / môi trường | Kết quả thực tế | Log / giới hạn |
| --- | --- | --- | --- |
| 03/12/2026 | Python, đọc JSONL và đối chiếu SHA-256, mở lại XLSX/PPTX | Khớp 8 mã băm, tổng từng loại và 4 mẫu theo dòng gốc. PowerPoint có 1 slide, ghi chú 5 phút. | Kiểm tra cấu trúc và số đếm. Ngôn ngữ và nghĩa còn chờ người duyệt. |

## Vướng mắc và bước tiếp theo

- Phụ thuộc còn thiếu: Kiểm tra từng Txx và đầu vào thực tế khi nhận việc; không suy ra đã đủ từ kế hoạch.
- Thay đổi giao tiếp cần phối hợp: Chưa đề xuất.
- Phần báo cáo thực nghiệm chờ kết quả T18 và T22.

## Review và tích hợp

- Trạng thái nhóm: **Đang làm T23**.
- Review ngày 04/12/2026 (Codex). Đã tái tạo bảng tính và slide từ script kiểm kê, mở lại XLSX/PPTX và kiểm tra các liên kết. Trang “Nguồn mở rộng” tổng hợp hai kho theo manifest.
- Các số đếm phản ánh dữ liệu ứng viên. Việc duyệt nghĩa và nghiệm thu kết quả thực nghiệm còn mở.
- T23 đã có phần báo cáo kiểm kê nguồn, còn chờ nghiệm thu toàn bộ.

## Nhật ký

| Ngày | Người | Nội dung | Bằng chứng |
| --- | --- | --- | --- |
| 01/11/2026 | Codex | Khởi tạo phân công và báo cáo nhóm; chưa thực hiện các nhiệm vụ triển khai | File báo cáo này |
