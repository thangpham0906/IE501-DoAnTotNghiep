# Dữ liệu trong kho đồ án

| Tệp | Nguồn và cách xử lý | Giấy phép của nguồn |
| --- | --- | --- |
| `raw/huggingface/HeyDunaX/`, `interim/hf-tay-vi-6797450-45da252-v1/HeyDunaX/` | Bộ Tày–Việt của Tran, Nhan Duy, Ngo, Anh Phuong và Truong, Dat Thanh (2025). Hai tệp JSONL chuyển định dạng từ Parquet, giữ thứ tự và văn bản. [Nguồn HeyDunaX](https://huggingface.co/datasets/HeyDunaX/tay-vietnamese-nmt/tree/6797450bddb4838a2ab64ee52b005ed046f11f5e) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) |
| `interim/asr-fleurs-vi/` | FLEURS của Conneau và cộng sự. Năm mẫu tiếng Việt thuộc tập validation, gồm WAV nguồn và bản chuyển PCM 16-bit. [Nguồn và thông tin xử lý](../docs/asr/fleurs-vi-tiny.json) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

Các manifest ghi cả những tệp hiện có trên máy nhóm và đang chờ xác nhận quyền chia sẻ. Có thể tra đường dẫn nguồn, revision, số dòng và SHA-256 của hai bộ Tày–Việt trong [manifest nhập liệu](manifests/hf-tay-vi-6797450-45da252-v1.json) và [manifest JSONL](manifests/hf-tay-vi-6797450-45da252-v1-jsonl.json).

## Quyền đăng lại công khai

| Nguồn được hỏi | Nguồn nhóm xác nhận có quyền đăng lại công khai |
| --- | --- |
| VOV4, Thanhdat3010/tay-vi-datasets, `glosbe`, `scripture`, `textbook`, `jw`, `local_news`, `folk_songs`, `dictionary` | `none` |

Ngày 03/12/2026, nhóm ghi nhận chưa có căn cứ xác nhận quyền đăng lại công khai cho chín nguồn trên.
