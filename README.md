# UTS_1023

REST API MVP untuk registrasi perangkat IoT, telemetri, deteksi anomali, alert, insiden, dan audit log.

## Teknologi
- Python Flask
- Flask-SQLAlchemy/SQLAlchemy ORM
- SQLite untuk pengembangan lokal
- Pytest untuk automated testing
- Arsitektur MVC

## Instalasi
1. Clone repository
2. Buat virtual environment
3. Install dependency
4. Jalankan seed
5. Jalankan server

## Endpoint
Lihat `openapi.yaml` atau koleksi Postman/Insomnia.

## Testing
```bash
pytest -v
```

## Contoh Request
POST /api/v1/devices
POST /api/v1/devices/1/telemetry

## Catatan
Data menggunakan simulasi IoT. Tidak dilakukan scanning, eksploitasi, atau pengujian terhadap sistem pihak lain.