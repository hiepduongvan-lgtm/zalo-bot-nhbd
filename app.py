"""
app.py — Server chatbot Zalo OA cho NHUNG HƯƠU BỔ ĐÀ
-----------------------------------------------------
Khách nhắn tin vào Zalo OA -> Zalo báo cho server này (webhook)
-> server hỏi "bộ não" Claude (claude_bot.py) -> gửi câu trả lời lại cho khách
-> nếu tin nhắn có số điện thoại thì lưu khách vào khach_hang.csv (leads.py).

Bạn KHÔNG cần sửa file này. Cấu hình nằm hết trong file .env
"""

import os
import sys
import threading
import time

import requests
from flask import Flask, request
from dotenv import load_dotenv

# In tiếng Việt trên Windows không bị lỗi mã hoá
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

load_dotenv()

from claude_bot import tra_loi
from leads import xu_ly_lead
import store
import zalo_api

app = Flask(__name__)


# Mã xác thực domain với Zalo (lấy từ trang Xác thực domain trên developers.zalo.me)
ZALO_VERIFY_CODE = os.environ.get(
    "ZALO_VERIFY_CODE", "SFEdEAV5BYvEoRiFjFzhBbxJ-0gofI9MC30n")


@app.route("/", methods=["GET"])
def trang_chu():
    """Trang kiểm tra sức khoẻ — Render, UptimeRobot và Zalo (xác thực domain)
    sẽ gọi vào đây."""
    return (
        "<html><head>"
        f'<meta name="zalo-platform-site-verification" content="{ZALO_VERIFY_CODE}" />'
        "</head><body>Chatbot Zalo Nhung Huou Bo Da dang chay</body></html>"
    ), 200


@app.route("/webhook", methods=["GET"])
def webhook_kiem_tra():
    """Zalo chỉ cần URL trả về 200 khi bấm 'Kiểm tra' trong trang cấu hình."""
    return "ok", 200


@app.route("/webhook", methods=["POST"])
def webhook_nhan_su_kien():
    """Nhận sự kiện từ Zalo. Trả 200 NGAY rồi xử lý trong luồng riêng
    (Claude cần vài giây suy nghĩ, không để Zalo chờ lâu)."""
    data = request.get_json(silent=True) or {}
    event = data.get("event_name", "")

    if event == "user_send_text":
        threading.Thread(target=xu_ly_tin_nhan, args=(data,), daemon=True).start()
    elif event in ("user_send_image", "user_send_sticker", "user_send_file",
                   "user_send_audio", "user_send_video", "user_send_location"):
        uid = (data.get("sender") or {}).get("id")
        if uid:
            threading.Thread(target=xu_ly_tin_khong_phai_chu,
                             args=(uid,), daemon=True).start()
    # Các sự kiện khác (follow, unfollow...) tạm bỏ qua
    return "ok", 200


def xu_ly_tin_nhan(data: dict):
    """Xử lý 1 tin nhắn văn bản của khách."""
    uid = (data.get("sender") or {}).get("id")
    noi_dung = (data.get("message") or {}).get("text", "")
    if not uid or not noi_dung.strip():
        return

    print(f"💬 Khách {uid}: {noi_dung}")

    # 1. Dò số điện thoại -> lưu khách
    xu_ly_lead(f"Zalo {uid}", noi_dung, "Chatbot Zalo")

    # 2. Lấy lịch sử hội thoại để bot nhớ ngữ cảnh
    lich_su = store.lay_lich_su(uid)

    # 3. Hỏi bộ não Claude
    cau_tra_loi = tra_loi(noi_dung, lich_su)

    # 4. Ghi nhớ lượt hội thoại + gửi trả lời cho khách
    store.ghi_tin_khach(uid, noi_dung, cau_tra_loi)
    zalo_api.gui_tin_nhan(uid, cau_tra_loi)


def xu_ly_tin_khong_phai_chu(uid: str):
    """Khách gửi ảnh/sticker/file... — trả lời lịch sự vì bot chỉ đọc được chữ."""
    zalo_api.gui_tin_nhan(
        uid,
        "Dạ em đã nhận được ạ. Anh/chị vui lòng nhắn thêm nội dung bằng chữ "
        "hoặc để lại số điện thoại để bên em tư vấn nhanh nhất nhé ạ!",
    )


def _giu_server_thuc():
    """Render gói free ngủ sau 15 phút không có ai gọi -> tự ping chính mình.
    (Vẫn nên cài thêm UptimeRobot ping mỗi 5 phút cho chắc.)"""
    url = os.environ.get("RENDER_EXTERNAL_URL")
    if not url:
        return
    while True:
        time.sleep(300)
        try:
            requests.get(url, timeout=15)
        except Exception as e:
            print(f"[giữ thức] {e}")


if os.environ.get("RENDER_EXTERNAL_URL"):
    threading.Thread(target=_giu_server_thuc, daemon=True).start()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
