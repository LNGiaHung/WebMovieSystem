# Cấu Hình Port - WebMovieSystem

## Tổng Quan Các Port

| Service | Port | Mô Tả | File Config |
|---------|------|-------|-------------|
| **Backend (Node.js)** | `5000` | Server API chính | `ServerTCH/config/envVar.js` |
| **Frontend (Vite)** | `5173` | React dev server | `TCH_Movie/vite.config.js` |
| **Aspect Service** | `8000` | FastAPI microservice | `aspect_service/app.py` |
| **PostgreSQL** | `5432` | Database | `ServerTCH/config/envVar.js` |

## Chi Tiết Từng Service

### 1. Backend (ServerTCH) - Port 5000

**File:** `ServerTCH/config/envVar.js`
```javascript
PORT: process.env.PORT || 5000
```

**Cách thay đổi:**
- Set environment variable: `PORT=3000`
- Hoặc sửa trong `.env` file: `PORT=3000`

**URL:** `http://localhost:5000`

---

### 2. Frontend (TCH_Movie) - Port 5173

**File:** `TCH_Movie/vite.config.js`
- Vite dev server mặc định chạy trên port `5173`
- Proxy config trỏ đến backend port `5000`

**Cách thay đổi:**
- Set trong `package.json`: `"dev": "vite --port 3000"`
- Hoặc trong `vite.config.js`:
```javascript
server: {
  port: 3000,
  // ...
}
```

**URL:** `http://localhost:5173`

**API Base URL:**
- Dev: `http://localhost:5000/api/v1` (từ `TCH_Movie/src/api/axios.js`)
- Production: `https://tchserver.edwardxd.site/api/v1`

---

### 3. Aspect Service - Port 8000

**File:** `aspect_service/app.py`
```python
port = int(os.getenv("PORT", 8000))
```

**Cách thay đổi:**
- Set environment variable: `PORT=9000`
- Hoặc trong `docker-compose.yml`:
```yaml
ports:
  - "9000:9000"
environment:
  - PORT=9000
```

**URL:** `http://localhost:8000`

**Endpoints:**
- Health: `http://localhost:8000/health`
- Predict: `http://localhost:8000/predict`

**Config trong Backend:**
- `ServerTCH/config/envVar.js`: `ASPECT_SERVICE_URL: process.env.ASPECT_SERVICE_URL || "http://localhost:8000"`

---

### 4. PostgreSQL - Port 5432

**File:** `ServerTCH/config/envVar.js`
```javascript
POSTGRES_PORT: process.env.POSTGRES_PORT || 5432
```

**URL:** `localhost:5432`

---

## Kiểm Tra Port Đang Sử Dụng

### Windows (PowerShell)
```powershell
# Kiểm tra port 5000
netstat -ano | findstr :5000

# Kiểm tra port 5173
netstat -ano | findstr :5173

# Kiểm tra port 8000
netstat -ano | findstr :8000
```

### Linux/Mac
```bash
# Kiểm tra port 5000
lsof -i :5000

# Kiểm tra port 5173
lsof -i :5173

# Kiểm tra port 8000
lsof -i :8000
```

---

## Thay Đổi Port Nếu Bị Trùng

### Nếu Port 5000 bị chiếm (Backend)

**Option 1: Thay đổi Backend port**
1. Tạo file `.env` trong `ServerTCH/`:
```env
PORT=3000
```

2. Hoặc set environment variable:
```bash
# Windows
set PORT=3000

# Linux/Mac
export PORT=3000
```

3. Cập nhật Frontend proxy trong `TCH_Movie/vite.config.js`:
```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:3000', // Thay đổi từ 5000
      changeOrigin: true,
      secure: false
    }
  }
}
```

### Nếu Port 5173 bị chiếm (Frontend)

**Option 1: Thay đổi Frontend port**
1. Sửa `TCH_Movie/package.json`:
```json
"scripts": {
  "dev": "vite --port 3001"
}
```

2. Hoặc trong `vite.config.js`:
```javascript
server: {
  port: 3001,
  // ...
}
```

### Nếu Port 8000 bị chiếm (Aspect Service)

**Option 1: Thay đổi Aspect Service port**
1. Set environment variable:
```bash
# Windows
set PORT=9000

# Linux/Mac
export PORT=9000
```

2. Cập nhật Backend config trong `ServerTCH/config/envVar.js` hoặc `.env`:
```env
ASPECT_SERVICE_URL=http://localhost:9000
```

3. Cập nhật `docker-compose.yml` nếu dùng Docker:
```yaml
ports:
  - "9000:9000"
environment:
  - PORT=9000
```

---

## Khuyến Nghị

✅ **Giữ nguyên các port mặc định** nếu không bị trùng:
- Backend: `5000`
- Frontend: `5173`
- Aspect Service: `8000`
- PostgreSQL: `5432`

✅ **Nếu cần thay đổi**, đảm bảo:
1. Cập nhật tất cả các file config liên quan
2. Cập nhật environment variables
3. Cập nhật Docker compose (nếu có)
4. Restart tất cả services

---

## Quick Start Commands

```bash
# Start Backend (port 5000)
cd ServerTCH
npm start

# Start Frontend (port 5173)
cd TCH_Movie
npm run dev

# Start Aspect Service (port 8000)
cd aspect_service
python app.py
# hoặc
uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## Troubleshooting

### Port đã được sử dụng
**Error:** `Error: listen EADDRINUSE: address already in use :::5000`

**Giải pháp:**
1. Tìm process đang dùng port:
   ```bash
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <PID> /F
   
   # Linux/Mac
   lsof -i :5000
   kill -9 <PID>
   ```

2. Hoặc thay đổi port như hướng dẫn ở trên

### Service không kết nối được
1. Kiểm tra service đã start chưa
2. Kiểm tra port có đúng không
3. Kiểm tra firewall/antivirus có block không
4. Kiểm tra URL trong config có đúng không


