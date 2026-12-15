# Chạy MangaT từ mã nguồn: hướng dẫn nhanh cho người mới

Dành cho người mới, trên máy Linux có giao diện desktop. Làm theo 5 bước để mở app và dịch một trang. Chi tiết đầy đủ (bộ cài Windows/Ubuntu, extension Chrome, embedding) nằm trong [Cài và sử dụng MangaT](INSTALL.md).

## 1. Chuẩn bị

Cần Git, curl, kết nối mạng và khoảng vài GB trống cho môi trường Python và model.

```bash
sudo apt install git curl fonts-dejavu-core fonts-noto-cjk libxcb-cursor0 libxkbcommon-x11-0
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sau khi cài `uv`, mở terminal mới để nhận PATH. Python 3.12 do `uv` tự chọn, không cần cài riêng.

## 2. Lấy mã và cài phụ thuộc

```bash
git clone --branch custom https://github.com/leelam1210/MangaT.git
cd MangaT
bash scripts/install_linux.sh
```

Lệnh trên lấy nhánh `custom` của fork này (có thêm ngắt dòng Myanmar/Lào). Nếu đã clone rồi, chạy `git switch custom` để chuyển sang nhánh đó.

Muốn nhận cập nhật từ bản gốc của tác giả, thêm remote `upstream` rồi gộp vào nhánh `custom`:

```bash
git remote add upstream https://github.com/TaiThanDen/MangaT.git
git fetch upstream
git merge upstream/main
```

Nếu `runtime/pyproject.toml` hoặc `runtime/uv.lock` thay đổi sau khi gộp, chạy lại `bash scripts/install_linux.sh`.

Lệnh này cài thư viện theo `uv.lock` vào `.venv` và có thể chạy lại nếu bị ngắt giữa chừng. Máy có card NVIDIA thì xem mục chọn `cuda13.0` hoặc `cuda12.6` trong [INSTALL.md](INSTALL.md#2-cài-app-từ-terminal). Không chắc thì giữ mặc định CPU.

### macOS (Apple Silicon, thử nghiệm)

Script `install_linux.sh` chỉ chạy trên Linux x86-64, nên trên Mac thay bước 1 và 2 bằng các lệnh sau. Chưa kiểm chứng trên Mac thật. Mac Intel chưa được xác nhận.

```bash
brew install git uv
git clone --branch custom https://github.com/leelam1210/MangaT.git
cd MangaT/runtime
uv sync --no-default-groups --group metal
```

Sau đó mở app bằng `uv run python -m desktop_qt_ui.main` trong thư mục `runtime` rồi làm tiếp từ bước 4. Bước 3 bên dưới dành cho Linux. Font Myanmar và Lào đã có trong `runtime/fonts/`.

## 3. Mở app

```bash
cd runtime
bash Unix-Start.sh
```

Dùng `bash` phía trước vì script có thể chưa có quyền thực thi (`Permission denied`). Cửa sổ MangaT hiện sau vài giây. Để dừng app, đóng cửa sổ hoặc nhấn **Ctrl+C** trong terminal đã chạy lệnh (Ctrl+C đóng cửa sổ; nếu đang dịch, app có thể mất vài giây để dừng).

Không muốn gõ lệnh: sau khi cài xong, tìm **MangaT** trong menu ứng dụng của Ubuntu (script cài đã tạo sẵn mục này), có thể ghim vào thanh Dock.

Nếu cửa sổ không hiện trên Wayland, thử:

```bash
QT_QPA_PLATFORM=xcb bash Unix-Start.sh
```

Nếu Qt báo thiếu plugin `xcb`, cài lại hai gói `libxcb-cursor0` và `libxkbcommon-x11-0` ở bước 1.

## 4. Thêm khóa dịch

App cần một trình dịch bạn có quyền dùng, ví dụ Gemini hoặc OpenAI.

1. Mở **API Management** trong app.
2. Chọn trình dịch, nhập khóa API và lưu.
3. Chọn cùng trình dịch trong cài đặt dịch.

Khóa được lưu cục bộ trên máy của bạn (cấu hình API và tệp `.env` trong thư mục `runtime`), không gửi đi đâu ngoài nhà cung cấp bạn chọn. Không dán khóa vào chat, issue hay commit. Khi dùng API trực tuyến, nội dung trang đang dịch được gửi tới nhà cung cấp bạn chọn.

## 5. Dịch một trang

1. Thêm ảnh hoặc thư mục ảnh vào danh sách.
2. Chọn **ngôn ngữ đích**. Danh sách hiện tạm thời chỉ có **Anh, Việt, Myanmar, Lào**.
3. Bấm dịch. Lần đầu có thể chậm vì app tải model phát hiện chữ, OCR và xóa chữ.
4. Kết quả lưu ở thư mục đầu ra bạn chọn trong app.

Thời gian một trang chủ yếu nằm ở lúc chờ nhà cung cấp dịch trả lời, nên có thể lâu hơn bạn nghĩ. Chạy bằng CPU thì phát hiện và OCR mất thêm vài chục giây.

## Tiếng Myanmar và tiếng Lào

- Font **Noto Sans Myanmar** và **Noto Sans Lao** (Regular, Bold) đã có sẵn trong `runtime/fonts/`, nên không cần cài font hệ thống. Giấy phép nằm trong `runtime/fonts/NOTO-README.txt`.
- Ngắt dòng dùng thư viện `burmesenlp` và `laonlp` (cài cùng bước 2).
- Với MYA và LAO, chữ dịch được vẽ bằng font Noto, mặc định **đậm và nghiêng** khi app không nhận ra kiểu chữ gốc.
- Prompt dịch riêng nằm ở `runtime/dict/prompt_myanmar.yaml` và `runtime/dict/prompt_lao.yaml`.

## Lỗi thường gặp

| Hiện tượng | Cách xử lý |
| --- | --- |
| `Permission denied` khi chạy `./Unix-Start.sh` | Chạy `bash Unix-Start.sh`. |
| Không thấy cửa sổ app | Thử Alt+Tab, hoặc chạy với `QT_QPA_PLATFORM=xcb` như bước 3. |
| `No .venv ... was found` | Chưa cài xong, chạy lại `bash scripts/install_linux.sh` từ thư mục gốc. |
| Lỗi 503 "high demand" khi dịch | Phía nhà cung cấp quá tải. App tự thử lại, hoặc đổi sang model khác. |
| Máy đơ khi dịch | App tự giảm tải khi CPU hoặc RAM vượt 85%, chờ nó tiếp tục. |

Log của mỗi lần chạy nằm trong `runtime/result/log_*.txt`. Đính kèm đoạn log liên quan khi báo lỗi, nhưng xóa mọi khóa API trước khi gửi.
