# Ghi chú rà soát và báo cáo tiến độ

**Mã nguồn bám đúng hướng đề tài. Điểm lệch là tiến độ:** web và nhận dạng giọng nói đã có demo, trong khi phần cốt lõi là **bộ dữ liệu đã kiểm định và thực nghiệm dịch ngược trên dữ liệu thật** vẫn chưa sẵn sàng. Mình đã đối chiếu mã với đề cương và chạy lại các bước kiểm tra trên `master`. [Mục tiêu đề tài](PROJECT_CONTEXT.md)

| Phần | Kết quả rà soát |
|---|---|
| **Xây dựng bộ dữ liệu** | Manifest ghi **527 bản ghi thô, 0 bản ghi được duyệt**. Chạy lại bước làm sạch trả `no_approved_data`. Với dữ liệu giả, công cụ duyệt có thể ghi đè một tệp thô khác và gắn trạng thái đủ điều kiện huấn luyện bằng các giá trị mặc định. Bước làm sạch cũng xuất mục từ và cặp câu chung một tệp. [Manifest](data/manifests/validation_report.json#L9) · [Mã kiểm duyệt](src/data_pipeline/curate_cli.py#L232) · [Mã làm sạch](src/data_pipeline/clean_dedup.py#L73) |
| **Dịch ngược và chống rò rỉ** | Mình tái hiện được hai lỗi trên dữ liệu giả. Bước kiểm tra đầu vào E0 chấp nhận cặp có `training_approved=False`. Một câu đơn ngữ cùng tài liệu với tập validation vẫn lọt vào tập dịch ngược và báo **0 mẫu rò rỉ**. Hai lỗi này có thể làm sai kết luận thực nghiệm. [Mã kiểm tra đầu vào](src/augmentation/pipeline.py#L33) · [Mã sinh dữ liệu dịch ngược](src/augmentation/back_translation.py#L308) |
| **So sánh phương pháp** | Đã có đối chứng **E2 và E1-M cùng số mẫu**, đúng thiết kế. A1/A2 hiện cố định bỏ quy tắc tỷ lệ độ dài và lặp từ, trong khi đề cương yêu cầu chọn hai quy tắc dựa trên dữ liệu phát triển. Luồng chạy đủ sáu cấu hình hiện được kiểm chứng trên dữ liệu kiểm thử. [Mã lấy mẫu](src/augmentation/sampler.py#L156) · [Luồng kiểm thử sáu cấu hình](src/models/run_mock_experiments.py#L496) |
| **Web và giọng nói** | Đúng vai trò minh họa. Whisper đã được thử với âm thanh tiếng Việt. Web hỗ trợ cả chế độ mô phỏng và chế độ `pipeline` dùng checkpoint ViTày E0. [Kết quả Whisper](docs/asr/fleurs-vi-tiny.json) · [Mã chọn engine](src/web_app/services/translation/factory.py#L57) |

Tại lần rà soát ban đầu, bộ kiểm thử pipeline có **172/173 ca đạt**. Ca lỗi nằm ở việc phân loại kết quả kiểm thử mô hình. Các lỗi dữ liệu trong bảng được tái hiện bằng kiểm tra riêng. [Ca kiểm thử lỗi](src/tests/evaluation/test_evaluation.py#L848)

**Việc cần ưu tiên là sửa điều kiện duyệt và chống rò rỉ, đồng thời tổ chức kiểm duyệt một lô cặp câu có nguồn.** Khi có các tập dữ liệu đủ điều kiện, nhóm mới có cơ sở chạy baseline hai chiều và đo tác động của dịch ngược, lọc chất lượng. Đó là phần trả lời trực tiếp câu hỏi nghiên cứu trong tên đề tài.

---

Mình đã tìm được một nguồn đáng khảo sát. Bộ **Tày–Vietnamese Parallel Dataset** trên Hugging Face có **22.849 dòng**, gồm **20.554 dòng train** và **2.295 dòng validation**. Trang công bố ghi giấy phép **CC BY-NC 4.0**. Phần xem trước có cả từ, cụm từ và câu hoàn chỉnh, nên 22.849 là quy mô ứng viên. [Trang công bố](https://huggingface.co/datasets/HeyDunaX/tay-vietnamese-nmt) · [Số dòng từng tập](https://datasets-server.huggingface.co/size?dataset=HeyDunaX%2Ftay-vietnamese-nmt)

Bản kiểm kê có [slide báo cáo 5 phút](docs/bao-cao-tien-do/2026-12-03/Bao-cao-kiem-ke-nguon.pptx) và trang **Nguồn mở rộng** trong [bảng Excel](docs/bao-cao-tien-do/2026-12-03/Kiem-ke-nguon-va-mau.xlsx).

Khi báo cáo, bạn có thể chốt với thầy: **“Nhóm đã tìm được nguồn ngoài có hơn 22 nghìn dòng. Nhóm đề xuất rà thử 30 mẫu ở nhiều vị trí trong tập train để ước lượng tỷ lệ câu hoàn chỉnh và đúng nghĩa. Từ kết quả đó, nhóm sẽ chốt quy mô khả thi và thời gian cần người duyệt.”**

---

Theo đề cương đăng ký, **trọng tâm báo cáo là bộ dữ liệu Việt–Tày mà nhóm xây dựng và bằng chứng cho thấy dịch ngược, lọc chất lượng ảnh hưởng thế nào đến kết quả dịch**. Khi trình bày với thầy, nên tổ chức báo cáo quanh ba câu hỏi. [Mục tiêu đề tài](docs/DeCuongDATN_25410304_25410313.md#L21)

| Câu hỏi thầy cần thấy câu trả lời | Bằng chứng nên đưa ra |
|---|---|
| **1. Nhóm đã xây dựng được bộ dữ liệu nào, và vì sao có thể tin dùng?** | Một bảng ghi rõ nguồn, số mục từ, số cặp câu, số câu đơn ngữ và số đã duyệt. Mở một ví dụ cụ thể để thầy xem văn bản gốc, vị trí trích, hai vế Việt–Tày, người duyệt và lý do giữ hoặc loại. |
| **2. Nhóm tăng cường dữ liệu như thế nào?** | Minh họa đường đi của một câu Tày có nguồn → mô hình dịch ngược tạo vế Việt → kiểm tra chất lượng → quyết định đưa vào tập huấn luyện. Cho thầy xem cả một mẫu được giữ và một mẫu bị loại, kèm lý do. |
| **3. Phương pháp đó có tác dụng gì?** | Trình bày kết quả riêng cho Việt → Tày và Tày → Việt. So sánh **E0 với E1** để đo tác động của việc thêm dữ liệu dịch ngược. So sánh **E2 với E1-M** để đo tác động của lọc khi hai bên thêm cùng số mẫu. Kèm điểm BLEU, chrF, đánh giá của người chấm và vài câu dịch cụ thể để giải thích kết quả. |

**Nếu báo cáo tiến độ với thầy ngay bây giờ, nên dành nhiều thời gian nhất cho câu hỏi 1.** Snapshot ban đầu có **527 bản ghi thô**, gồm **106 bài VOV4** và **421 ứng viên song ngữ**. Trong 421 ứng viên có **150 dòng mục từ** và **271 dòng gắn nhãn cặp câu**. Số bản ghi đã xác nhận đủ điều kiện huấn luyện hiện là **0**. Vì vậy, tài liệu có giá trị nhất cho buổi gặp là **bảng kiểm kê nguồn và một lô mẫu có thể mở ra đối chiếu**. Việc cần thống nhất với thầy là nguồn nào khả thi, ai có thể kiểm duyệt Việt–Tày và quy mô nào phù hợp với thời gian còn lại. [Kiểm kê dữ liệu](data/manifests/validation_report.json#L8) · [Mốc kiểm duyệt trong đề cương](docs/DeCuongDATN_25410304_25410313.md#L53)

**Khi bảo vệ cuối kỳ**, dành phần lớn thời gian cho **bộ dữ liệu đã duyệt, bảng so sánh thực nghiệm và phân tích lỗi dịch**. Đặt web và giọng nói ở cuối để minh họa cách sử dụng hệ thống.
