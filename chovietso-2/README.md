# Chợ Việt Số — Data Analytics Agent

Ứng dụng web mẫu phục vụ bài DA301: tiếp nhận CSV, chuẩn bị dữ liệu, tạo bảng sạch/cách ly/bản dư, EDA cơ bản, KPI có thể nhận diện và chẩn đoán sơ bộ.

## Công nghệ
- HTML, CSS, JavaScript thuần
- Python + Flask (toàn bộ backend dùng Python; không sử dụng Ruby)
- Pandas để xử lý dữ liệu
- SQLite lưu lịch sử chạy cục bộ

## Chạy trên macOS / Linux
1. Cài Python 3.10 trở lên.
2. Mở Terminal tại thư mục dự án.
3. Chạy `chmod +x start_localhost.sh`.
4. Chạy `./start_localhost.sh`.
5. Mở `http://127.0.0.1:5000`.

Hoặc chạy thủ công:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

## Triển khai Vercel
- Đưa nội dung thư mục `chovietso` lên GitHub.
- Trong Vercel, đặt Root Directory đúng vào thư mục chứa `server.py`, `requirements.txt`, `pyproject.toml` và `vercel.json`. Nếu repository có một thư mục con tên `chovietso` bao quanh các tệp này, chọn Root Directory là `chovietso`; nếu các tệp nằm ngay ở gốc repository, để `./`.
- Để Vercel tự nhận diện Flask; `pyproject.toml` khai báo `tool.vercel.entrypoint = "server:app"`. Không đặt Build Command hoặc Output Directory tùy chỉnh.
- Vercel serverless dùng `/tmp` cho tệp tạm. SQLite và tệp kết quả ở đây không phải kho lưu trữ lâu dài; muốn lưu bền vững cần database và object storage bên ngoài.

## Các thư mục
- `api/`: điểm vào API cho Vercel
- `config/`: cấu hình giới hạn tải lên
- `database/`: SQLite và lịch sử chạy
- `modules/skills/`: 4 skill chuẩn bị dữ liệu, EDA, KPI, chẩn đoán
- `web/`: giao diện người dùng
- `agent.py`: tích hợp các skill
- `server.py`: Flask backend
- `demo.py`: chạy Agent từ thư mục CSV
- `start_localhost.sh`: khởi động nhanh trên macOS/Linux
- `vercel.json`: cấu hình triển khai
- `app_server.py`: điểm vào Flask bổ sung bằng Python; dự án không còn tệp Ruby và không cần cài Ruby

## Bảo mật
Đã có giới hạn upload, chỉ nhận CSV, làm sạch tên tệp, tạo tên lưu ngẫu nhiên, không bật debug, không cho tải đường dẫn tùy ý và thêm một số HTTP security headers. Đây là lớp bảo vệ cơ bản, không thể bảo đảm “không thể bị xâm nhập”. Khi triển khai thật cần HTTPS, xác thực người dùng, phân quyền, giới hạn tốc độ, quét tệp, quản lý secrets và database/storage an toàn.

## Giới hạn so với đề DA301
Đề yêu cầu đọc `DATA_DICTIONARY.md`, `schema_mapping.json`, các bảng danh mục, xử lý toàn bộ dữ liệu, so sánh Q3/Q4 năm 2025, ít nhất 4 biểu đồ, kiểm thử ít nhất 8 trường hợp, replay batch và kiểm tra độc lập KPI. Các tệp dữ liệu/từ điển đó chưa được cung cấp trong lần gửi này, nên ứng dụng hiện là nền tảng có thể nạp CSV và phân tích tổng quát, chưa thể tự tuyên bố hoàn thành toàn bộ bài thi. Cần bổ sung đúng bộ dữ liệu và quy tắc của đề để hoàn thiện.
