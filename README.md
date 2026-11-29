# Web ôn tập Tư tưởng Hồ Chí Minh (Streamlit)

Ứng dụng gồm 150 câu hỏi, 3 chế độ:

- **Luyện tập:** chọn đáp án và xem đúng/sai cùng giải thích ngay bên dưới.
- **Thi thử:** trả lời trước, nộp bài sau; ứng dụng tính điểm, thống kê câu sai/bỏ trống và hiển thị giải thích.
- **Ôn câu sai:** xem lại các câu làm sai trong lượt luyện tập hoặc thi thử gần nhất.

Có thể bật xáo trộn thứ tự câu hỏi và thứ tự phương án. Giao diện co giãn cho máy tính và điện thoại.

## Chạy trên máy tính

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Sau khi chạy, mở địa chỉ Local URL Streamlit hiển thị trong terminal (thường là `http://localhost:8501`).

## Deploy bằng GitHub + Streamlit Community Cloud

1. Giải nén ZIP và đưa toàn bộ nội dung thư mục này lên một repository GitHub.
2. Đăng nhập Streamlit Community Cloud bằng GitHub.
3. Chọn **Create app**, chọn repository, branch và file chính `app.py`.
4. Nhấn **Deploy**. Streamlit sẽ cài thư viện từ `requirements.txt`.
5. Sau khi triển khai, mở URL ứng dụng để dùng trên máy tính hoặc điện thoại.

## Chỉnh sửa câu hỏi / đáp án / giải thích

Tất cả dữ liệu nằm trong `questions.json`. Mỗi câu có các trường:

- `id`: số câu từ 1 đến 150.
- `question`: nội dung câu hỏi.
- `options`: danh sách phương án, gồm `source_letter` và `text`.
- `correct`: ký tự đáp án theo bảng đáp án hiện tại.
- `explanation`: giải thích ngắn.
- `warning`: ghi chú cần kiểm tra lại (nếu có).

Nếu giảng viên cung cấp đáp án chính thức khác, hãy sửa trường `correct` tương ứng trong `questions.json`, sau đó commit/push lại GitHub để cập nhật ứng dụng.

## Lưu ý về dữ liệu

- Nội dung câu hỏi được lấy từ `ontap_da_lam_sach.txt`; một số câu có vết lỗi thứ tự dòng do trích xuất PDF đã được ghép lại ở phần câu dẫn khi có đủ căn cứ.
- Đáp án được nhập từ `dap_an_150_cau_tthcm.txt`, không phải toàn bộ 150 đáp án được xác minh độc lập từ PDF hoàn chỉnh. Ứng dụng hiển thị cảnh báo ở các câu 14, 41 và 140 vì có điểm cần đối chiếu.
- Tiến độ học hiện được lưu trong session của Streamlit, không đồng bộ lâu dài giữa các thiết bị hoặc các lần khởi động lại máy chủ.
