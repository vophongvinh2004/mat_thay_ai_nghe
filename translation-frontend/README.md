# Translation Frontend (React + Tailwind + TypeScript)

Frontend skeleton dành cho việc xây dựng giao diện mới của ứng dụng đa phương thức (Speech-to-Text & Hand Sign).

## Yêu cầu

- Node.js 18+ và npm

## Cài đặt

```powershell
Set-Location -Path f:\7_RINGS\translation-frontend
npm install
```

## Chạy chế độ phát triển

```powershell
npm run dev
```

Vite sẽ mở trên `http://localhost:5173`. Dùng `-- --host` nếu muốn truy cập từ thiết bị khác.

## Build sản phẩm

```powershell
npm run build
```

Artifacts sẽ nằm trong thư mục `dist/`.

## Cấu trúc nổi bật

- `src/App.tsx`: Placeholder layout sử dụng Tailwind để chờ tích hợp UI thực.
- `src/index.css`: import directive của Tailwind và global style cơ bản.
- `tailwind.config.js`: cấu hình scan class cho Vite + TypeScript.

## Thư viện & phong cách

- [Tailwind CSS](https://tailwindcss.com) cho utility-first styling.
- [@heroicons/react](https://github.com/tailwindlabs/heroicons) cho icon thanh lịch.
- Typography sử dụng Inter (thân bài) và Playfair Display (tiêu đề), bảng màu tối giản: Sand `#F5F1ED`, Ink `#2C2C2C`, Ivory `#FFFFFF`.

Bạn có thể tách component, thêm state management hoặc hooks tùy theo nhu cầu thiết kế tiếp theo.
