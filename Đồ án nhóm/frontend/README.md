# Sentiview AI - Frontend

Frontend React application cho hệ thống phân tích cảm xúc tiếng Việt.

## Công nghệ

- **React 18** - UI framework
- **Vite** - Build tool và dev server
- **React Router** - Routing
- **Chart.js** - Data visualization
- **Axios** - HTTP client
- **PapaParse** - CSV processing

## Cài đặt

```bash
cd "Đồ án nhóm/frontend"
npm install
```

## Chạy Development Server

```bash
npm run dev
```

Frontend sẽ chạy tại `http://localhost:5173`

## Build Production

```bash
npm run build
```

Output sẽ ở thư mục `dist/`

## Preview Production Build

```bash
npm run preview
```

## Cấu hình

Tạo file `.env` từ `.env.example` và cấu hình:

```env
VITE_API_URL=/api
```

Mặc định, frontend sử dụng proxy để kết nối với backend tại `http://localhost:8000`.

## Cấu trúc

```
frontend/
├── src/
│   ├── pages/          # Các trang chính
│   │   ├── Home.jsx
│   │   ├── Dashboard.jsx
│   │   ├── Predict.jsx
│   │   ├── Batch.jsx
│   │   ├── Analysis.jsx
│   │   ├── PlatformManager.jsx
│   │   ├── Chatbot.jsx
│   │   ├── Report.jsx
│   │   └── Settings.jsx
│   ├── App.jsx         # Main app component
│   ├── main.jsx        # Entry point
│   ├── api.js          # API client
│   └── styles.css      # Global styles
├── index.html
├── vite.config.js      # Vite configuration
└── package.json
```

## Tính năng

- ✅ Phân tích cảm xúc đơn lẻ
- ✅ Xử lý hàng loạt (CSV)
- ✅ Dashboard với biểu đồ
- ✅ Topic modeling & Keyword extraction
- ✅ Chatbot AI với RAG
- ✅ Quản lý crawler đa nền tảng
- ✅ Báo cáo và thống kê
- ✅ Cài đặt và cấu hình

## API Integration

Frontend giao tiếp với backend qua các endpoints được định nghĩa trong `src/api.js`.

Xem thêm: `Đồ án nhóm/API_DOCUMENTATION.md`

