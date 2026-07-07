"""
store.py — Bộ nhớ hội thoại của chatbot
----------------------------------------
Lưu lịch sử nói chuyện với từng khách vào file khach_zalo.json để bot
"nhớ" khách đã hỏi gì trước đó (không hỏi lại từ đầu).

⚠️ Render gói free có ổ đĩa TẠM (khởi động lại là mất file này) — không sao,
đây chỉ là trí nhớ ngắn hạn cho mượt hội thoại. Số điện thoại khách (quan
trọng) đã được leads.py lưu riêng.

Bạn KHÔNG cần sửa file này.
"""

import json
import threading
import time
from pathlib import Path

FILE_BO_NHO = Path(__file__).with_name("khach_zalo.json")
_khoa = threading.Lock()

# Giữ tối đa bao nhiêu lượt hỏi-đáp gần nhất cho mỗi khách
SO_LUOT_NHO = 10


def _doc() -> dict:
    try:
        if FILE_BO_NHO.exists():
            return json.loads(FILE_BO_NHO.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _ghi(du_lieu: dict):
    try:
        FILE_BO_NHO.write_text(
            json.dumps(du_lieu, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        print(f"[bộ nhớ] Không ghi được file: {e}")


def ghi_tin_khach(uid: str, tin_khach: str, tra_loi_bot: str):
    """Lưu thêm 1 lượt hỏi-đáp của khách uid."""
    with _khoa:
        du_lieu = _doc()
        khach = du_lieu.get(uid, {"hoi_thoai": []})
        khach["hoi_thoai"].append({"khach": tin_khach, "bot": tra_loi_bot})
        khach["hoi_thoai"] = khach["hoi_thoai"][-SO_LUOT_NHO:]
        khach["lan_cuoi"] = time.time()
        du_lieu[uid] = khach
        _ghi(du_lieu)


def lay_lich_su(uid: str) -> list:
    """Trả về lịch sử dạng messages cho Claude API."""
    with _khoa:
        khach = _doc().get(uid)
    if not khach:
        return []
    messages = []
    for luot in khach["hoi_thoai"]:
        messages.append({"role": "user", "content": luot["khach"]})
        messages.append({"role": "assistant", "content": luot["bot"]})
    return messages
