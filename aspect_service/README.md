# Aspect Term Extraction Microservice

Microservice để extract aspect terms từ text tiếng Việt sử dụng model BiGRU-CRF.

## 🚀 Tính năng

- RESTful API với FastAPI
- Extract aspects từ text đơn hoặc batch
- Health check endpoint
- Model reloading không cần restart
- Docker support
- CORS enabled để gọi từ các domain khác

## 📋 Yêu cầu

- Python 3.10+
- PyTorch
- Model file: `full_model_pipeline.pt`

## 🛠️ Cài đặt

### 1. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 2. Đảm bảo có model file

Copy file `full_model_pipeline.pt` vào thư mục `aspect_service/` hoặc chỉ định đường dẫn qua environment variable `MODEL_PATH`.

### 3. Chạy service

```bash
# Development mode
python app.py

# Hoặc với uvicorn
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Service sẽ chạy tại: `http://localhost:8000`

## 🐳 Docker

### Build và chạy với Docker

```bash
# Build image
docker build -t aspect-service .

# Run container
docker run -p 8000:8000 -v $(pwd)/../full_model_pipeline.pt:/app/full_model_pipeline.pt aspect-service
```

### Sử dụng Docker Compose

```bash
docker-compose up -d
```

## 📡 API Endpoints

### 1. Health Check

```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cpu",
  "timestamp": "2024-01-01T12:00:00"
}
```

### 2. Predict (Single)

```bash
POST /predict
Content-Type: application/json

{
  "text": "Bộ phim này có diễn xuất tốt và kỹ xảo đẹp",
  "return_tokens": false
}
```

Response:
```json
{
  "aspects": ["diễn xuất", "kỹ xảo"],
  "text": "Bộ phim này có diễn xuất tốt và kỹ xảo đẹp",
  "tokens": null,
  "labels": null,
  "timestamp": "2024-01-01T12:00:00"
}
```

### 3. Predict Batch

```bash
POST /predict/batch?return_tokens=false
Content-Type: application/json

[
  "Phim có cốt truyện hay",
  "Diễn viên diễn xuất tốt"
]
```

Response:
```json
[
  {
    "aspects": ["cốt truyện"],
    "text": "Phim có cốt truyện hay",
    "timestamp": "2024-01-01T12:00:00"
  },
  {
    "aspects": ["diễn viên", "diễn xuất"],
    "text": "Diễn viên diễn xuất tốt",
    "timestamp": "2024-01-01T12:00:00"
  }
]
```

### 4. Reload Model

```bash
POST /reload?model_path=full_model_pipeline.pt
```

## 🔌 Sử dụng từ Server Movie

### Python Example

```python
import requests

def extract_aspects(text: str):
    response = requests.post(
        "http://aspect-service:8000/predict",
        json={"text": text}
    )
    return response.json()["aspects"]

# Sử dụng
aspects = extract_aspects("Phim có diễn xuất tốt")
print(aspects)  # ["diễn xuất"]
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

async function extractAspects(text) {
    const response = await axios.post('http://aspect-service:8000/predict', {
        text: text
    });
    return response.data.aspects;
}

// Sử dụng
extractAspects("Phim có diễn xuất tốt")
    .then(aspects => console.log(aspects)); // ["diễn xuất"]
```

### cURL Example

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "Phim có diễn xuất tốt"}'
```

## ⚙️ Environment Variables

- `PORT`: Port để chạy service (default: 8000)
- `MODEL_PATH`: Đường dẫn đến model file (default: full_model_pipeline.pt)

## 📊 API Documentation

Khi service chạy, truy cập:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🧪 Testing

Chạy file example client:

```bash
python client_example.py
```

## 🔒 Production Notes

1. **CORS**: Hiện tại cho phép tất cả origins. Trong production nên chỉ định domain cụ thể:
   ```python
   allow_origins=["https://your-movie-server.com"]
   ```

2. **Security**: Thêm authentication nếu cần:
   ```python
   from fastapi import Depends, HTTPException, Security
   from fastapi.security import APIKeyHeader
   ```

3. **Rate Limiting**: Thêm rate limiting để tránh abuse:
   ```python
   from slowapi import Limiter
   ```

4. **Logging**: Cấu hình logging phù hợp cho production

5. **Monitoring**: Thêm monitoring và metrics (Prometheus, etc.)

## 🐛 Troubleshooting

### Model không load được
- Kiểm tra đường dẫn model file
- Kiểm tra quyền đọc file
- Kiểm tra format của model file

### Out of Memory
- Giảm batch size trong predict_batch
- Sử dụng CPU thay vì GPU nếu không có đủ VRAM

### CORS errors
- Kiểm tra CORS settings trong code
- Đảm bảo request headers đúng

## 📝 License

MIT

