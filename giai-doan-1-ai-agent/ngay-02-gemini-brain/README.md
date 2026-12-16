# Ngày 02 (16/12/2026) — Kết nối Bộ não LLM thật & Structured Outputs

## 1. Mục tiêu
Thay thế hàm giả lập `mock_llm_brain` (dùng kịch bản cứng `if/else` ở Ngày 01) bằng mô hình ngôn ngữ lớn thực tế (**Gemini API** thông qua SDK `google-genai`), kết hợp ép kiểu đầu ra có cấu trúc (**Structured Outputs**) để Agent tự suy luận đa bước, gọi công cụ và xử lý lỗi tự động.

## 2. Kiến trúc & Luồng dữ liệu

```text
User Query + Memory ──▶ System Prompt + Pydantic Schema ──▶ Gemini API (gemini-3.5-flash-lite)
                                                                      │
                                                           (JSON thuần túy 100%)
                                                                      ▼
Vòng lặp ReAct ◀── Python Dict (model_dump) ◀── Pydantic Validation (model_validate_json)
