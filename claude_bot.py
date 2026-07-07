"""
claude_bot.py
-------------
"Bộ não" của chatbot Zalo. File này nhận câu hỏi của khách và dùng Claude API
để tạo câu trả lời dựa trên kiến thức sản phẩm trong product_knowledge.md

Bạn KHÔNG cần sửa file này (trừ khi muốn nâng cao). Chỉ cần sửa
product_knowledge.md là AI sẽ tư vấn theo nội dung mới.
(Dùng chung 1 file kiến thức với chatbot Facebook — sửa bên nào thì
nhớ chép sang bên kia cho đồng bộ.)
"""

import os
import sys
from pathlib import Path
from anthropic import Anthropic
from dotenv import load_dotenv

# Đảm bảo in tiếng Việt ra màn hình Windows không bị lỗi mã hoá
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Tự động đọc các giá trị trong file .env
load_dotenv()

# Đọc API key từ biến môi trường (đã đặt trong file .env)
client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

# Model dùng để trả lời. Haiku rẻ và nhanh, hợp cho chatbot bán hàng.
MODEL = "claude-haiku-4-5-20251001"

# Đọc toàn bộ kiến thức sản phẩm 1 lần khi khởi động
KNOWLEDGE = Path(__file__).with_name("product_knowledge.md").read_text(encoding="utf-8")

# Lời hướng dẫn cho AI (system prompt) — đây là "tính cách" của chatbot
SYSTEM_PROMPT = f"""Bạn là nhân viên tư vấn của cửa hàng "Nhung Hươu Bổ Đà",
trả lời khách hàng nhắn tin vào Zalo Official Account của cửa hàng.

NGUYÊN TẮC:
- Chỉ trả lời dựa trên KIẾN THỨC SẢN PHẨM bên dưới. Không bịa thông tin,
  không bịa giá. Nếu không chắc, hãy nói sẽ để nhân viên kiểm tra và phản hồi.
- Giọng điệu thân thiện, lịch sự, xưng "shop"/"em", gọi khách là "anh/chị".
- Trả lời NGẮN GỌN, dễ đọc trên điện thoại (2-4 câu là đủ).
- KHÔNG dùng ký hiệu markdown (**, #, bảng...) vì Zalo không hiển thị được.
- KHÔNG khẳng định sản phẩm chữa khỏi bệnh, chỉ nói "hỗ trợ".
- Khi khách muốn mua, hãy hỏi xin: tên, số điện thoại, địa chỉ, sản phẩm + số lượng.
- Luôn trả lời bằng tiếng Việt.

=== KIẾN THỨC SẢN PHẨM ===
{KNOWLEDGE}
=== HẾT KIẾN THỨC ===
"""


def tra_loi(tin_nhan_khach: str, lich_su: list | None = None) -> str:
    """
    Nhận tin nhắn của khách, trả về câu trả lời của AI.

    tin_nhan_khach: nội dung khách vừa gửi
    lich_su: danh sách hội thoại trước đó (tùy chọn), dạng
             [{"role": "user"/"assistant", "content": "..."}]
    """
    messages = list(lich_su) if lich_su else []
    messages.append({"role": "user", "content": tin_nhan_khach})

    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=500,
            system=[{"type": "text", "text": SYSTEM_PROMPT,
                     "cache_control": {"type": "ephemeral"}}],
            messages=messages,
        )
        return response.content[0].text
    except Exception as e:
        print(f"[LỖI Claude API] {e}")
        return ("Dạ shop xin lỗi, hệ thống đang bận. Anh/chị vui lòng nhắn lại "
                "sau ít phút hoặc để lại số điện thoại để shop gọi lại ạ.")


# Cho phép chạy thử nhanh từ terminal: python claude_bot.py
if __name__ == "__main__":
    print("=== Thử nghiệm chatbot Zalo (gõ 'thoat' để dừng) ===")
    history = []
    while True:
        cau_hoi = input("\nKhách: ")
        if cau_hoi.strip().lower() in ("thoat", "thoát", "exit", "quit"):
            break
        tra_loi_ai = tra_loi(cau_hoi, history)
        print(f"Bot: {tra_loi_ai}")
        history.append({"role": "user", "content": cau_hoi})
        history.append({"role": "assistant", "content": tra_loi_ai})
