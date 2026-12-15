# Ngày 01: Giải phẫu vòng lặp AI Agent (ReAct Loop)

## 1. Lý thuyết cốt lõi

Một mô hình ngôn ngữ lớn (LLM) thông thường chỉ nhận văn bản và trả ra văn bản. Để biến LLM thành một **AI Agent** có khả năng tự suy luận, tương tác với dữ liệu bên ngoài và tự sửa lỗi, hệ thống được tổ chức theo kiến trúc **ReAct (Reason + Act)** gồm **4 mảnh ghép**:

1. **Brain (Bộ não LLM):** Nhận toàn bộ lịch sử hội thoại/hành động (`memory`) để suy luận bước tiếp theo: quyết định gọi công cụ (`action`) hoặc chốt câu trả lời cuối cùng (`final_answer`).
2. **Tools (Công cụ):** Các hàm Python độc lập thực hiện tác vụ cụ thể (tra cứu giá, tính toán, truy vấn dữ liệu...) mà LLM không thể tự làm chính xác.
3. **Memory (Bộ nhớ ngắn hạn):** Danh sách (`list`) lưu trữ xuyên suốt câu hỏi của người dùng, hành động Agent đã gọi và kết quả quan sát được (`observation`) qua từng vòng lặp.
4. **Agent Loop (Vòng lặp điều phối):** Vòng lặp `while` đóng vai trò trung tâm điều phối: đưa `memory` cho `Brain` suy nghĩ -> thực thi `Tool` -> nhận `Observation` -> cập nhật ngược lại vào `memory` cho đến khi hoàn thành nhiệm vụ.

### Cơ chế an toàn & Tự sửa lỗi (Guardrails & Self-Correction)
* **Lưu cả thất bại vào Memory:** Khi Agent gọi sai tên công cụ, hệ thống không bỏ qua (`continue`) và không để chương trình sập (`KeyError`), mà ghi nhận thông báo lỗi kèm danh sách công cụ hợp lệ vào `memory`. Nhờ đó, ở vòng lặp kế tiếp Agent nhận biết được sai sót để tự điều chỉnh.
* **Giới hạn số bước (`max_steps`):** Ngăn chặn vòng lặp vô tận khi bộ não gặp lỗi logic hoặc suy nghĩ luẩn quẩn, giúp tiết kiệm tài nguyên và chi phí gọi API.

---

## 2. Kết quả thực hành (`agent_loop.py`)

* Xây dựng thành công vòng lặp ReAct từ đầu bằng Python thuần (không dùng framework).
* Xử lý luồng tác vụ đa bước: `Tra giá gốc sản phẩm` -> `Tính giá sau giảm giá` -> `Tổng hợp câu trả lời`.
* Tích hợp cơ chế kiểm tra công cụ hợp lệ (`action in TOOLS`) và giới hạn vòng lặp tối đa (`max_steps = 5`).
