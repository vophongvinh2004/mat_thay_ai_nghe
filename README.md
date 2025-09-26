# mat thay ai nghe

Giao diện song song giúp người nói và người ký hiệu cộng tác trên cùng màn hình. Ứng dụng kết hợp chuyển giọng nói tiếng Việt thành văn bản bằng mô hình Wav2Vec2 và nhận dạng ký hiệu tay thông qua mô hình Teachable Machine chạy trên trình duyệt.

## Kiến trúc tổng quan

```
7_RINGS/
├── machine_translation/           # Backend Flask xử lý STT, Mediapipe và phục vụ SPA
│   ├── app.py                     # Các endpoint REST, phục vụ build frontend, quản lý hội thoại
│   ├── requirements.txt           # Danh sách phụ thuộc Python
│   └── static/tm_model/           # Mô hình Teachable Machine (model.json, metadata.json, weights.bin)
├── translation-frontend/          # Frontend React + Vite + Tailwind
│   ├── package.json               # Script build/dev và phụ thuộc npm
│   └── src/                       # Mã nguồn React, xử lý camera/micro, gọi API
└── README.md                      # (tài liệu này)
```

### Thành phần chính

- **Backend (Flask)**
  - Endpoint `/upload`: nhận file audio WebM, chuyển sang WAV 16 kHz bằng `pydub` (cần `ffmpeg`), suy luận với mô hình `nguyenvulebinh/wav2vec2-base-vietnamese-250h` để trả về văn bản.
  - Endpoint `/predict`: nhận frame từ camera, trích xuất keypoints bằng Mediapipe Holistic.
  - Endpoint `/conversation/reset`, `/conversation/fallback-message`: quản lý nhật ký hội thoại.
  - Phục vụ build React (`translation-frontend/dist`) nếu tồn tại và cung cấp mô hình ký hiệu tại `/static/tm_model/*`.
- **Frontend (React + Vite)**
  - `App.tsx` quản lý camera, micro, hiển thị hội thoại, và gọi API backend.
  - Model Teachable Machine được tải từ CDN (`@tensorflow/tfjs@1.3.1`, `@teachablemachine/pose@0.8`) để nhận diện ký hiệu ngay trên trình duyệt và đẩy tin nhắn vào chat.
  - `src/services/api.ts` cấu hình URL API (mặc định `http://127.0.0.1:5000`).

## Yêu cầu hệ thống

| Thành phần | Phiên bản khuyến nghị |
|------------|-----------------------|
| Python     | 3.10 hoặc 3.11        |
| Node.js    | 18 LTS hoặc 20 LTS    |
| npm        | 9+                    |
| ffmpeg     | Bản build cho Windows, đã thêm vào PATH | 

Ngoài ra cần kết nối Internet cho lần chạy đầu tiên (tải mô hình HuggingFace và script CDN).

## Thiết lập môi trường

### 1. Backend (Flask)

```powershell
cd F:\7_RINGS
python -m venv machine_translation\.venv
machine_translation\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r machine_translation\requirements.txt
```

**Lưu ý ffmpeg:**
1. Tải bản build Windows từ <https://www.gyan.dev/ffmpeg/builds/>.
2. Giải nén (ví dụ) vào `C:\Tools\ffmpeg`.
3. Thêm `C:\Tools\ffmpeg\bin` vào biến môi trường PATH (user hoặc system).
4. Mở PowerShell mới và kiểm tra `ffmpeg -version`.

### 2. Frontend (React)

```powershell
cd F:\7_RINGS\translation-frontend
npm install
```

Mặc định frontend gọi API ở `http://127.0.0.1:5000`. Nếu backend chạy ở địa chỉ khác, tạo file `.env` trong `translation-frontend/` với giá trị:

```
VITE_API_BASE_URL=http://<host>:<port>
```

## Chạy ứng dụng

### Phương án A – Serve production build bằng Flask

1. Build frontend:
   ```powershell
   cd F:\7_RINGS\translation-frontend
   npm run build
   ```
2. Khởi chạy backend (phục vụ luôn bundle React):
   ```powershell
   cd F:\7_RINGS
   machine_translation\.venv\Scripts\Activate.ps1
   python machine_translation\app.py
   ```
3. Mở trình duyệt tới <http://127.0.0.1:5000>.

### Phương án B – Chạy frontend dev server

1. Mở hai cửa sổ terminal.
2. Backend:
   ```powershell
   cd F:\7_RINGS
   machine_translation\.venv\Scripts\Activate.ps1
   python machine_translation\app.py
   ```
3. Frontend dev (hot reload):
   ```powershell
   cd F:\7_RINGS\translation-frontend
   npm run dev -- --host
   ```
4. Truy cập URL do Vite in ra (ví dụ <http://127.0.0.1:5173>). Đảm bảo `VITE_API_BASE_URL` trỏ đúng về backend.

## Lần chạy đầu tiên

- Flask sẽ tải mô hình Wav2Vec2 (~1 GB) từ HuggingFace, mất vài phút.
- Frontend tải `tf.min.js` và `teachablemachine-pose.min.js` qua CDN; cần Internet.
- Thư mục `machine_translation/static/tm_model/` chứa mô hình ký hiệu (Teachable Machine). Bạn có thể thay thế nội dung bằng mô hình mới nếu muốn huấn luyện lại.

## Troubleshooting

| Vấn đề | Nguyên nhân | Cách khắc phục |
|--------|-------------|----------------|
| `FileNotFoundError: [WinError 2]` khi `/upload` | Thiếu `ffmpeg` trong PATH | Cài đặt và thêm `ffmpeg/bin` vào PATH, mở terminal mới và kiểm tra `ffmpeg -version`. |
| Giao diện báo "Không thể tải mô hình ký hiệu" | Thiếu Internet hoặc thiếu thư mục `static/tm_model` | Kiểm tra kết nối mạng, đảm bảo các file `model.json`, `metadata.json`, `weights.bin` tồn tại. |
| Tin nhắn không xuất hiện khi nói | `/upload` trả lỗi (thường do ffmpeg) | Xem log backend, xử lý lỗi ffmpeg, sau đó thử lại. |
| Không nhận camera/micro | Trình duyệt chưa cấp quyền | Kiểm tra quyền truy cập thiết bị hoặc thử trên Chrome/Edge mới. |
| Frontend báo lỗi CORS | API chạy khác host/port | Đặt `VITE_API_BASE_URL` phù hợp hoặc cấu hình proxy (nếu cần). |

## Tuỳ biến và mở rộng

- **Thay mô hình ký hiệu:** xuất mô hình mới từ Teachable Machine (Pose) và thay ba file trong `machine_translation/static/tm_model/`.
- **Đổi favicon/tên trang:** chỉnh `translation-frontend/index.html` (thẻ `<link rel="icon">` và `<title>`).
- **Điểm cuối hội thoại:** sử dụng `/conversation/fallback-message` để thêm tin nhắn thủ công từ thiết bị khác.

## Lời cảm ơn

- [nguyenvulebinh/wav2vec2-base-vietnamese-250h](https://huggingface.co/nguyenvulebinh/wav2vec2-base-vietnamese-250h) cho phần Speech-to-Text.
- Mediapipe, TensorFlow.js và Teachable Machine cho nhận diện ký hiệu tay.

## Lời chúc

-Chúc các anh chị 7_RINGS thi tốt ạ