# Lili Viettel TTS Backend

Backend FastAPI phục vụ chuyển văn bản thành giọng nói tiếng Việt cho chatbot Lili (ESP32-S3 + INMP441 + MAX98357A) qua Viettel AI TTS.

## Biến môi trường trên Render

- `VIETTEL_TTS_TOKEN`: Token dự án lấy từ Viettel AI
- `VIETTEL_TTS_VOICE`: Giọng mặc định (ví dụ `hn-quynhanh`)
- `VIETTEL_TTS_SPEED`: Tốc độ đọc mặc định (`0.8` - `1.2`, mặc định `1.0`)

## Endpoints

- `GET /health`: Kiểm tra trạng thái service và cấu hình token
- `POST /tts`: Body JSON `{"text": "Xin chào Lili", "voice": "hn-quynhanh", "speed": 1.0}` -> trả về `audio/mpeg`
- `GET /tts?text=Xin%20ch%C3%A0o%20Lili`: Test nhanh trực tiếp trên trình duyệt
