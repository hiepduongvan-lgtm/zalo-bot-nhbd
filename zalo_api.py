"""
zalo_api.py — Nói chuyện với máy chủ Zalo
------------------------------------------
2 việc chính:
1. Gửi tin nhắn trả lời khách (API tin Tư vấn — miễn phí trong 48 giờ
   kể từ tin nhắn cuối cùng của khách).
2. Tự động làm mới access token: token Zalo OA chỉ sống ~25 GIỜ,
   phải dùng refresh token đổi lấy token mới. Mỗi lần đổi, Zalo cấp
   refresh token MỚI và huỷ cái cũ -> file này tự lưu lại tokens.json
   và (nếu cấu hình) sao lưu lên Google Apps Script để không mất khi
   server Render khởi động lại.

Bạn KHÔNG cần sửa file này.
"""

import json
import os
import sys
import threading
import time
from pathlib import Path

import requests

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

APP_ID = os.environ.get("ZALO_APP_ID", "")
APP_SECRET = os.environ.get("ZALO_APP_SECRET", "")
# URL Apps Script để sao lưu token (tùy chọn nhưng RẤT NÊN có — xem HUONG_DAN.md)
TOKEN_SCRIPT_URL = os.environ.get("ZALO_TOKEN_SCRIPT_URL", "")

API_GUI_TIN = "https://openapi.zalo.me/v3.0/oa/message/cs"
API_LAM_MOI_TOKEN = "https://oauth.zaloapp.com/v4/oa/access_token"

TOKEN_FILE = Path(__file__).with_name("tokens.json")
_khoa = threading.Lock()

# Token đang dùng trong bộ nhớ. "luc_lay" = thời điểm lấy access token (giây).
_tokens = {"access_token": "", "refresh_token": "", "luc_lay": 0.0}


# ---------------------------------------------------------------- nạp token
def _nap_token_luc_khoi_dong():
    """Thứ tự ưu tiên: tokens.json (mới nhất) -> bản sao lưu Apps Script -> .env"""
    # 1. File cục bộ
    try:
        if TOKEN_FILE.exists():
            du_lieu = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
            if du_lieu.get("refresh_token"):
                _tokens.update(du_lieu)
                print("🔑 Đã nạp token từ tokens.json")
                return
    except Exception as e:
        print(f"[token] Không đọc được tokens.json: {e}")

    # 2. Bản sao lưu trên Google Apps Script
    if TOKEN_SCRIPT_URL:
        try:
            r = requests.get(TOKEN_SCRIPT_URL, params={"loai": "zalo_token"}, timeout=20)
            du_lieu = r.json()
            if du_lieu.get("refresh_token"):
                _tokens.update({
                    "access_token": du_lieu.get("access_token", ""),
                    "refresh_token": du_lieu["refresh_token"],
                    "luc_lay": float(du_lieu.get("luc_lay", 0)),
                })
                print("🔑 Đã nạp token từ bản sao lưu Apps Script")
                return
        except Exception as e:
            print(f"[token] Không lấy được bản sao lưu: {e}")

    # 3. Biến môi trường (lần chạy đầu tiên)
    _tokens["access_token"] = os.environ.get("ZALO_ACCESS_TOKEN", "")
    _tokens["refresh_token"] = os.environ.get("ZALO_REFRESH_TOKEN", "")
    _tokens["luc_lay"] = time.time() if _tokens["access_token"] else 0.0
    if _tokens["refresh_token"]:
        print("🔑 Đã nạp token từ biến môi trường (.env)")
    else:
        print("⚠️ CHƯA có token Zalo — điền ZALO_ACCESS_TOKEN, ZALO_REFRESH_TOKEN vào .env")


def _luu_token():
    """Ghi token ra file + sao lưu lên Apps Script (nếu có)."""
    try:
        TOKEN_FILE.write_text(json.dumps(_tokens, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        print(f"[token] Không ghi được tokens.json: {e}")
    if TOKEN_SCRIPT_URL:
        try:
            requests.post(TOKEN_SCRIPT_URL,
                          json={"loai": "zalo_token", **_tokens}, timeout=20)
        except Exception as e:
            print(f"[token] Không sao lưu được lên Apps Script: {e}")
    # In refresh token mới ra log để có thể cứu bằng tay nếu mọi cách đều hỏng
    print(f"🔑 REFRESH TOKEN MỚI (lưu dự phòng): {_tokens['refresh_token']}")


def _lam_moi_token() -> bool:
    """Đổi refresh token lấy access token mới. Trả về True nếu thành công."""
    if not _tokens["refresh_token"]:
        print("⚠️ Không có refresh token để làm mới!")
        return False
    try:
        r = requests.post(
            API_LAM_MOI_TOKEN,
            headers={"secret_key": APP_SECRET,
                     "Content-Type": "application/x-www-form-urlencoded"},
            data={"app_id": APP_ID,
                  "refresh_token": _tokens["refresh_token"],
                  "grant_type": "refresh_token"},
            timeout=20,
        )
        du_lieu = r.json()
        if du_lieu.get("access_token"):
            _tokens["access_token"] = du_lieu["access_token"]
            _tokens["refresh_token"] = du_lieu.get("refresh_token",
                                                   _tokens["refresh_token"])
            _tokens["luc_lay"] = time.time()
            _luu_token()
            print("✅ Đã làm mới access token Zalo")
            return True
        print(f"[token] Zalo từ chối làm mới: {du_lieu}")
        return False
    except Exception as e:
        print(f"[token] Lỗi khi làm mới: {e}")
        return False


def _lay_access_token() -> str:
    """Lấy access token còn hạn. Token sống 25h -> chủ động làm mới sau 20h."""
    with _khoa:
        qua_han = time.time() - _tokens["luc_lay"] > 20 * 3600
        if (not _tokens["access_token"]) or qua_han:
            _lam_moi_token()
        return _tokens["access_token"]


# ---------------------------------------------------------------- gửi tin
def gui_tin_nhan(user_id: str, van_ban: str) -> bool:
    """Gửi tin nhắn văn bản trả lời khách (tin Tư vấn, trong khung 48h)."""
    van_ban = (van_ban or "").strip()[:2000]  # Zalo giới hạn ~2000 ký tự
    if not van_ban:
        return False

    payload = {"recipient": {"user_id": user_id},
               "message": {"text": van_ban}}

    for lan in (1, 2):
        token = _lay_access_token()
        if not token:
            return False
        try:
            r = requests.post(API_GUI_TIN,
                              headers={"access_token": token,
                                       "Content-Type": "application/json"},
                              json=payload, timeout=20)
            kq = r.json()
        except Exception as e:
            print(f"[gửi tin] Lỗi mạng: {e}")
            return False

        ma_loi = kq.get("error", 0)
        if ma_loi == 0:
            print(f"✅ Đã trả lời khách {user_id}")
            return True

        # Token hết hạn/không hợp lệ -> làm mới rồi thử lại đúng 1 lần
        if lan == 1 and ma_loi in (-216, -124, -204):
            print(f"[gửi tin] Token lỗi ({ma_loi}), đang làm mới...")
            with _khoa:
                _lam_moi_token()
            continue

        print(f"[gửi tin] Zalo báo lỗi {ma_loi}: {kq.get('message')}")
        return False
    return False


# Nạp token ngay khi file được import
_nap_token_luc_khoi_dong()
