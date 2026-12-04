# IE501 — Đồ án tốt nghiệp

**Đề tài:** Xây dựng bộ dữ liệu và phương pháp tăng cường dữ liệu cho hệ thống dịch máy tiếng Tày.

**Developing a dataset and data augmentation methods for a machine translation system for the Tay language.**

Dự án nghiên cứu bộ dữ liệu, phương pháp tăng cường dữ liệu và hệ thống dịch máy **Việt ↔ Tày**, kèm ứng dụng minh họa.

| Vai trò | Họ tên | MSSV |
| --- | --- | --- |
| Sinh viên | Phạm Quốc Thắng | 25410304 |
| Sinh viên | Lê Minh Thiện | 25410313 |
| Giảng viên hướng dẫn | ThS. Nguyễn Thành Luân | — |

Hệ đào tạo: Đào tạo từ xa — Trường Đại học Công nghệ Thông tin, ĐHQG TP.HCM.

**Thời gian thực hiện:** 05/11/2026–17/01/2027. Xem kế hoạch 11 tuần công việc tại [TASKS.md](TASKS.md).

## Tài liệu dự án

Trọng tâm báo cáo là bộ dữ liệu Việt ↔ Tày và tác động của dịch ngược sau kiểm soát chất lượng. Nhóm đã chia bộ ứng viên thành train, validation và test để rà soát. Việc chọn mô hình nền và đánh giá tác động của tăng cường dữ liệu còn chờ corpus đã duyệt.

| Tài liệu | Nội dung |
| --- | --- |
| [Đề cương đã đăng ký](docs/DeCuongDATN_25410304_25410313.pdf) | Tên đề tài, mục tiêu, nội dung đề xuất và kế hoạch với trường |
| [Danh mục dữ liệu](data/README.md) | Nguồn, bản gộp và ba tập ứng viên Việt–Tày kèm kết quả kiểm tra trùng |
| [Web demo dịch Việt ↔ Tày](#web-demo-dịch-việt--tày) | Cách chạy và so sánh hai checkpoint ViTày trên cùng câu |
| [Báo cáo tiến độ](docs/bao-cao-tien-do/) | Slide và bảng mẫu dành cho giảng viên, lưu theo ngày báo cáo |
| [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) | Bối cảnh, phạm vi và các quyết định cần thống nhất |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Thành phần hệ thống, luồng dữ liệu và cấu trúc mã nguồn dự kiến |
| [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md) | Yêu cầu chức năng, chất lượng và tiêu chí nghiệm thu |
| [TASKS.md](TASKS.md) | Trạng thái hiện tại, công việc, phụ thuộc và bằng chứng hoàn thành |
| [.agents/README.md](.agents/README.md) | Quy định báo cáo/review theo nhóm; [phân công theo nhóm và báo cáo](.agents/GROUPS.md) |
| [Quy trình xây dựng dữ liệu](docs/QUY_TRINH_XAY_DUNG_DU_LIEU.md) | Từng bước tạo file trong `data/`, lệnh đã chạy, kết quả và nội dung báo cáo tiến độ |
| [AGENTS.md](AGENTS.md) | Hướng dẫn dành cho agent làm việc với repo |

## Bắt đầu

### Pipeline dữ liệu

Đã có pipeline dữ liệu dùng thư viện chuẩn Python >= 3.10, kiểm tra trên Python 3.12.3. Chạy từ thư mục gốc:

```bash
python3 -m unittest discover -s src/tests/data_pipeline -t . -p 'test_*.py'
```

Đã chạy lại luồng VOV4 106 bài → 97 ứng viên tài liệu → 174 câu đơn ngữ và đối chiếu khớp byte. Các bước xử lý, lệnh chạy lại và điều kiện đưa dữ liệu vào `processed/` nằm trong [hướng dẫn dữ liệu](docs/QUY_TRINH_XAY_DUNG_DU_LIEU.md).

### Pipeline mô hình, tăng cường và đánh giá

Mã huấn luyện, suy luận, dịch ngược và đánh giá đã được đưa vào `master`. Các bài kiểm thử mô hình dùng fixture và chạy trên CPU. Cài nhóm phụ thuộc riêng cho pipeline rồi chạy từ thư mục gốc:

```bash
python -m pip install -r requirements-models.txt
OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  python -m unittest discover -s src/tests -t . -p 'test_*.py'
```

Pipeline còn lỗi phân loại kết quả kiểm thử, bảo vệ dữ liệu thô và kiểm tra điều kiện duyệt/rò rỉ. Trạng thái tích hợp và các giới hạn đã ghi tại [báo cáo pipeline](.agents/reports/translation-pipeline.md). Việc huấn luyện và đánh giá thực nghiệm còn chờ corpus đủ điều kiện. Thông tin môi trường đã đo nằm tại [hồ sơ phần cứng](docs/HARDWARE_PROFILE.md).

### Web demo dịch Việt ↔ Tày

Ứng dụng web phục vụ dịch máy hai chiều Việt - Tày và thử nghiệm giọng nói tiếng Việt với engine giả lập (Mock), tuân thủ đặc tả [SPECS_WEB_DEMO.md](docs/SPECS_WEB_DEMO.md) và hợp đồng [ARCHITECTURE.md](ARCHITECTURE.md). Giao diện người dùng chạy cùng origin với backend, phục vụ tĩnh không phụ thuộc CDN bên ngoài.

**Trạng thái review ngày 06/11/2026: Đạt phạm vi demo mock.** Codex đã đối chiếu mã, log kiểm thử và mở kiểm tra ảnh mobile/giọng nói; các phát hiện C01–C24 đã được xử lý. Kết quả chi tiết, bằng chứng 97 unit, 14 HTTP, 151 backend, 23 pipeline, 20 hồi quy PNG và 9 hành trình browser nằm trong [báo cáo nhóm](.agents/reports/web-demo.md).

**Chạy hai mô hình để so sánh.** Tại gốc repo, kích hoạt môi trường Python 3.12 (trên máy demo dùng `source .venv-asr/bin/activate`). Khi khởi động ở chế độ `pipeline`, nếu thiếu `best_model.bin`, `config.json` hoặc `spm.model` trong `MODEL_BUNDLE_PATH`, web tự gọi `hf download` để lấy toàn bộ bản phát hành E0 (khoảng 1,44 GB, gồm checkpoint của 10 epoch). Khi đã có đủ ba tệp và chúng khớp SHA-256, web nạp model từ máy và có thể chạy offline.

```bash
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.13.0+cpu
python -m pip install -r requirements-web-ml.txt
make start-web
```

Web cũng nạp `mavietduc/ViTay-translation` từ `models/mavietduc-vitay` (khoảng 168 MB, tự tải bằng `hf` nếu thiếu tệp). Trong tab **Văn bản**, nhập câu, chọn mô hình rồi bấm **Dịch văn bản**. Chuyển sang mô hình còn lại và bấm dịch lần nữa. Kết quả trước vẫn hiển thị để đối chiếu cùng câu và chiều dịch. Với mavietduc, khi đầu ra Việt → Tày lặp cụm trên câu nguồn tối đa bốn từ khác nhau, demo thử giải mã lại để tìm điểm kết thúc câu sớm hơn. Quy tắc này khiến kết quả demo có thể khác cách giải mã mặc định của tác giả.

Sau khi cài xong, chạy `make start-web` (hoặc `make start web`) rồi mở `http://127.0.0.1:8000`. Script dùng môi trường Python đang kích hoạt, hoặc tìm `.venv-asr` rồi `.venv` trong repo. Để chọn cổng khác, chạy `./bin/start-web.sh --port 8080`. Nhấn Ctrl+C để dừng.

Trong lúc tải và nạp model, `/api/health` trả `translation.state=loading`. Khi trạng thái chuyển sang `ready`, web đã kiểm tra tệp theo [manifest E0](configs/vitay_e0.json) và có thể nhận yêu cầu dịch. Nếu tải lỗi, xem log máy chủ và khởi động lại để thử tiếp. Mô hình E0 tháng 8 có thể trả câu lặp hoặc chỉ có dấu câu. Whisper cho đầu vào giọng nói có cấu hình riêng.

#### 1. Yêu cầu môi trường
- Python >= 3.11 (đã kiểm chứng trên Python 3.12.3)
- Node.js >= 18 (đã kiểm chứng trên Node v24.21.0)

#### 2. Cài đặt và chạy chế độ mô phỏng
```bash
# Thiết lập môi trường Python
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-web-dev.txt
python -m pip check

# Khởi chạy máy chủ Web Demo (phục vụ cả API và giao diện tại http://127.0.0.1:8000)
export TRANSLATION_ENGINE_TYPE=mock
export ASR_ENGINE_TYPE=mock
python -m uvicorn src.web_app.main:app --host 127.0.0.1 --port 8000
```

**Chạy Whisper trên CPU.** Chuẩn bị weights Tiny đa ngôn ngữ từ [OpenAI Whisper](https://github.com/openai/whisper/blob/v20250625/whisper/__init__.py) tại `models/asr/tiny.pt`. Đã kiểm tra trong venv sạch trên Linux x86-64, Python 3.12. Từ gốc repo, kích hoạt venv rồi chạy:

```bash
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.13.0+cpu
python -m pip install -r requirements-web-ml.txt -r requirements-web-dev.txt
export ASR_ENGINE_TYPE=whisper TRANSLATION_ENGINE_TYPE=mock ASR_DEVICE=cpu
export WHISPER_MODEL_PATH=models/asr/tiny.pt
export WHISPER_MODEL_SHA256=65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22b9
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -m uvicorn src.web_app.main:app --host 127.0.0.1 --port 8000
```

API kiểm tra checksum khi nạp. Trong tab giọng nói, chọn WAV PCM 16-bit, mono, 16 kHz và rà transcript trước khi dịch. Để kiểm tra API với một WAV tiếng Việt có lời nói, đặt `ASR_TEST_WAV` bằng đường dẫn file và chạy `python -m pytest src/tests/web_app_integration/test_whisper.py` trong môi trường có bộ phụ thuộc web-dev và ML. [Kết quả khảo sát ASR](docs/asr/fleurs-vi-tiny.json).

Khi server Whisper đang chạy và 5 WAV đã chuẩn bị theo [quy trình dữ liệu](docs/QUY_TRINH_XAY_DUNG_DU_LIEU.md#mẫu-âm-thanh-khảo-sát-web), chạy `python scripts/evaluate_web_asr.py` từ gốc repo để tái tính WER theo manifest. Lệnh kiểm tra SHA-256 từng WAV, phiên bản weights và nhãn engine, sau đó xuất transcript, số lỗi và mẫu số.

Kiểm tra giao tiếp của bundle dịch qua `python -m pytest src/tests/web_app_integration/test_translation.py` khi đặt `TRANSLATION_ENGINE_TYPE=pipeline` và `MODEL_BUNDLE_PATH`. Test gửi yêu cầu ở cả hai chiều, kiểm tra metadata và trạng thái sẵn sàng. Với E0 cũ, dùng `MODEL_BUNDLE_PATH=models/vitay-e0`. Kết quả chất lượng của đợt huấn luyện IE501 sẽ được đánh giá riêng.

#### 3. Sử dụng ứng dụng trên trình duyệt
Mở trình duyệt và truy cập: **`http://127.0.0.1:8000/`**

- **Tab Văn bản (Dịch hai chiều):**
  - Hỗ trợ hai chiều dịch: **Tiếng Việt → Tiếng Tày** (`vi-tay`) và **Tiếng Tày → Tiếng Việt** (`tay-vi`).
  - Phím tắt: nhấn `Ctrl+Enter` (hoặc `Cmd+Enter`) trong ô nhập liệu để dịch nhanh.
  - Chuẩn hóa ký tự: Tự động chuẩn hóa Unicode NFC và cắt tỉa 25 ký tự khoảng trắng theo chuẩn `White_Space`. Đếm ký tự chính xác theo Unicode code points (bao gồm cả ký tự ngoài BMP và emoji).
  - Nút Đảo chiều (Swap): Hoán đổi an toàn hai ô văn bản khi kết quả khớp snapshot nguồn; dọn sạch metadata và thời gian xử lý của chiều cũ; không tự ý kích hoạt gửi yêu cầu.
  - Nút Sao chép (Copy): Tự động sao chép kết quả vào Clipboard kèm thông báo phản hồi (hoặc hướng dẫn bôi đen sao chép thủ công nếu bị từ chối quyền).
  - Nhãn MÔ PHỎNG: Hiển thị nhãn mô phỏng và thông số độ trễ suy luận, thời gian hàng đợi khi chạy mock engine.

- **Tab Giọng nói (Thử nghiệm ASR tiếng Việt & Dịch tiếng Tày):**
  - Hỗ trợ 2 chế độ: **Thu âm trực tiếp** qua micro và **Tải lên tệp WAV**.
  - Quy chuẩn tệp âm thanh: Tệp WAV PCM signed 16-bit, tần số lấy mẫu 16.000 Hz, 1 kênh mono, thời lượng tối đa 30 giây, dung lượng tối đa 10 MiB.
  - Luồng tương tác có kiểm soát: Nhận dạng âm thanh qua ASR → Văn bản nhận dạng xuất hiện trong ô Transcript → **Người dùng tự do chỉnh sửa** → Bấm nút "Dịch sang tiếng Tày (vi-tay)" để dịch bản ghi đã chỉnh sửa. Ứng dụng **tuyệt đối không tự động dịch** sau ASR nhằm bảo đảm người dùng luôn kiểm duyệt được nội dung. Nút Dịch chỉ được bật khi có kết quả ASR thành công từ âm thanh hiện hành.
  - Yêu cầu ngữ cảnh bảo mật: Ghi âm micro yêu cầu kết nối bảo mật (`https://` hoặc `localhost` / `127.0.0.1`). Trên kết nối HTTP mạng nội bộ LAN, giao diện sẽ hướng dẫn người dùng chuyển sang tải lên tệp WAV.

#### 4. Chạy kiểm thử tự động
Hệ thống cung cấp các bộ kiểm thử tách bạch theo từng tầng công nghệ:

```bash
# 1. Bộ kiểm thử backend web Python (core, audio, runner, API, hồi quy C05-C15)
python -m pytest src/tests/web_app/ -v --tb=short

# 2. Bộ kiểm thử pipeline dữ liệu thư viện chuẩn Python stdlib
python3 -S -m unittest discover -s src/tests/data_pipeline -t . -p 'test_*.py'

# 3. Bộ kiểm thử đơn vị frontend UI (audio PCM, phiên thu âm, text_utils, API client, translation, voice)
npm run test:unit --prefix src/web_app/ui

# 4. Bộ kiểm thử tích hợp HTTP (static, REST API mock, upload WAV trên cổng test riêng)
npm run test:http --prefix src/web_app/ui

# 5. Kiểm thử trình duyệt nhúng Orca (dùng CLI theo ORCA_CLI_COMMAND trong phiên Orca; WEB_SCREENSHOT_DIR đổi thư mục ảnh)
npm run test:browser --prefix src/web_app/ui

# 6. Hồi quy helper PNG và kiểm chứng 9 ảnh browser hiện hành
node --test scripts/screenshot_png.test.mjs
```

Các lệnh chạy từ gốc repo sau khi kích hoạt môi trường Python ở bước cài đặt. `npm test --prefix src/web_app/ui` gộp unit và HTTP; không bao gồm browser hoặc hồi quy PNG. Bộ browser tự mở server mock trên cổng riêng và đóng tài nguyên sau khi chạy; ảnh bắt buộc thiếu, hỏng hoặc đơn sắc làm bước kiểm thử thất bại. Helper PNG chỉ hỗ trợ RGB/RGBA 8-bit đục, không interlace; vẫn cần mở ảnh để đối chiếu nội dung UI.

#### 5. Các endpoint API khả dụng (§4)
- `GET http://127.0.0.1:8000/`: Phục vụ giao diện người dùng `index.html`.
- `GET http://127.0.0.1:8000/api/health`: Trạng thái sẵn sàng của hệ thống, metadata engine và các hạn mức vận hành.
- `GET http://127.0.0.1:8000/api/models`: Danh mục bundle mô hình đang phục vụ.
- `POST http://127.0.0.1:8000/api/translate`: Suy luận dịch văn bản hai chiều (`vi-tay` và `tay-vi`).
- `POST http://127.0.0.1:8000/api/asr/transcribe`: Nhận dạng giọng nói tiếng Việt từ tệp WAV PCM 16kHz mono.

Xem [kiểm kê dữ liệu](data/manifests/inventory.json), [danh mục nguồn](data/manifests/source_registry.json) và [kết quả kiểm tra](data/manifests/validation_report.json). Dữ liệu và log hiện lưu cục bộ, được `.gitignore` loại khỏi Git trong khi xác minh nguồn và điều kiện sử dụng; bản clone chỉ có manifest sẽ không tự có corpus. Các số lượng chi tiết và việc còn lại được quản lý tại [TASKS.md](TASKS.md).

## Tài liệu tham khảo

- [Đề cương chi tiết đồ án – bản nội bộ](docs/DeCuongDATN_25410304_25410313.pdf)
- [Bản Markdown để chỉnh đề cương](docs/DeCuongDATN_25410304_25410313.md)
- [Các mục đã sửa và hướng dẫn xuất PDF](docs/REVIEW_DE_CUONG.md)
- [Danh sách GVHD và thông tin](reference/Danh%20sách%20GVHD%20và%20thông%20tin.md)
