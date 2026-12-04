# Dữ liệu trong kho đồ án

**Bộ ứng viên hiện tại** gồm [27.498 cặp](interim/vitay-candidates-v2/pairs.jsonl). [Train](interim/vitay-candidates-v2/train.jsonl), [validation](interim/vitay-candidates-v2/validation.jsonl) và [test](interim/vitay-candidates-v2/test.jsonl) dùng bản v2. [Manifest v2](interim/vitay-candidates-v2/manifest.json) ghi nguồn, dòng chuyển tập và checksum.

| Tệp | Nguồn và cách xử lý | Giấy phép của nguồn |
| --- | --- | --- |
| `raw/huggingface/HeyDunaX/`, `interim/hf-tay-vi-6797450-45da252-v1/HeyDunaX/` | Bộ Tày–Việt của Tran, Nhan Duy, Ngo, Anh Phuong và Truong, Dat Thanh (2025). Hai tệp JSONL chuyển định dạng từ Parquet, giữ thứ tự và văn bản. [Nguồn HeyDunaX](https://huggingface.co/datasets/HeyDunaX/tay-vietnamese-nmt/tree/6797450bddb4838a2ab64ee52b005ed046f11f5e) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| Hai mục từ trong `interim/vitay-candidates-v2/` | Đinh Thị Liên và Nguyễn Thị Ngọc Anh (2017), *Hệ thống biểu tượng trong Then Tày*, tr. 198. [Bài nghiên cứu](https://jst.tnu.edu.vn/jst/article/download/837/pdf) | [Chính sách của tạp chí cho bài báo, CC BY-NC-ND 4.0](https://jst.tnu.edu.vn/jst/about/submissions) |
| `interim/asr-fleurs-vi/` | FLEURS của Conneau và cộng sự. Năm mẫu tiếng Việt thuộc tập validation, gồm WAV nguồn và bản chuyển PCM 16-bit. [Nguồn và thông tin xử lý](../docs/asr/fleurs-vi-tiny.json) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `raw/huggingface/Thanhdat3010/`, `interim/hf-tay-vi-6797450-45da252-v1/Thanhdat3010/` | Ba tập train, validation và test. [Nguồn Thanhdat3010](https://huggingface.co/datasets/Thanhdat3010/tay-vi-datasets/tree/45da252cc1dbc03d2fbb81b0d3a006f5c0b527ca) | `none` |
| `raw/vov4/` | Bài viết VOV4. Hồ sơ nguồn ghi `permission_required`. | `none` |
| `raw/glosbe/`, `raw/scripture/`, `raw/textbook/`, `raw/jw/`, `raw/local_news/`, `raw/folk_songs/`, `raw/dictionary/` | Bảy nguồn trong [danh mục dữ liệu ban đầu](manifests/source_registry.json). | `none` |

Trong cột giấy phép, `none` nghĩa là hồ sơ hiện có chưa ghi tên giấy phép.

Bảng [JSONL](interim/hf-tay-vi-6797450-45da252-v1/pairs.jsonl) và [CSV](interim/hf-tay-vi-6797450-45da252-v1/pairs.csv) chứa 27.496 cặp ứng viên sau khi lọc trùng hai nguồn Hugging Face. Đường dẫn nguồn, revision, số dòng và SHA-256 được ghi trong [manifest nhập liệu](manifests/hf-tay-vi-6797450-45da252-v1.json) và [manifest JSONL](manifests/hf-tay-vi-6797450-45da252-v1-jsonl.json).

Ba tập của phiên bản chỉ gồm hai nguồn Hugging Face nằm trong [splits-v1](interim/hf-tay-vi-6797450-45da252-v1/splits-v1/). [Manifest chia tập](interim/hf-tay-vi-6797450-45da252-v1/splits-v1/manifest.json) ghi số cặp, checksum và kết quả kiểm tra trùng.
