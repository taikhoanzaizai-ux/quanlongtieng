# Quân Auto Lồng Tiếng

Ứng dụng Windows để dịch, lồng tiếng, chỉnh phụ đề và dựng video.

## Cài đặt và cập nhật

1. Tải `Quan-Auto-Long-Tieng-Windows.zip` từ [Releases](https://github.com/taikhoanzaizai-ux/quanlongtieng/releases/latest).
2. Với bản cài hiện có, lưu dự án, đóng ứng dụng rồi giải nén gói mới vào thư mục cũ. Giữ nguyên dữ liệu, mô hình, thư viện và các tệp xuất.
3. Mở **Quân Auto Lồng Tiếng.exe**. Từ bản 3.1.4, dùng nút **Cập nhật** trên thanh trên cùng. Sau khi tải và xác minh, ứng dụng tự đóng và mở phiên bản mới.

## Sửa mã và phát hành

- `dist/` chứa giao diện. `engine/` chứa bộ xử lý Python. `desktop/` chứa mã launcher Windows.
- Chỉnh mã, kiểm tra rồi tăng số trong `VERSION` trên `main`. GitHub Actions sẽ biên dịch và phát hành gói Windows theo phiên bản đó. Có thể chạy lại workflow **Phát hành Windows** trong tab Actions.
- Muốn biên dịch trên máy, cài Python 3.11 x64 và chạy `python -m pip install ziglang==0.13.0`, `python desktop/build.py`, sau đó `python desktop/package_release.py`.

Xem thêm [hướng dẫn sử dụng](HUONG_DAN.md).
