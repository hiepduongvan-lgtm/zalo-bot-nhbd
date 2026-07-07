# HƯỚNG DẪN CHATBOT ZALO — NHUNG HƯƠU BỔ ĐÀ

> Dự án thuộc **Phòng Hạ tầng Kỹ thuật (05)** — Bộ máy quản trị HIHA.
> Bot dùng chung "bộ não" Claude và file kiến thức sản phẩm với chatbot
> Facebook đang chạy (`C:\Users\hls\nhung-huou-chatbot`).

---

## ⚠️ ĐIỀU QUAN TRỌNG NHẤT CẦN HIỂU TRƯỚC

Số **0984522337** là tài khoản **Zalo cá nhân**. Zalo **CẤM** gắn phần mềm
tự động vào Zalo cá nhân — dùng tool "chui" sẽ bị **khóa số vĩnh viễn**.

Cách làm **chính thống** (bot này được thiết kế theo cách đó):

1. Tạo **Zalo Official Account (OA)** — trang Zalo chính thức của cửa hàng,
   giống như Fanpage bên Facebook. **Miễn phí.**
2. Dùng số **0984522337** đăng nhập làm **quản trị viên** của OA.
3. Khách nhắn tin vào **OA "Nhung Hươu Bổ Đà"** → bot tự trả lời 24/7.
4. Trên bao bì, tờ rơi, quảng cáo: in **mã QR của OA** để khách quét là
   nhắn được ngay (thay vì cho số cá nhân).

So sánh với bên Facebook để dễ hình dung:

| Bên Facebook | Bên Zalo (tương đương) |
|---|---|
| Fanpage | Zalo OA |
| App trên developers.facebook.com | App trên developers.zalo.me |
| Page Access Token (vĩnh viễn) | Access token **chỉ sống 25 giờ** (bot tự làm mới) |
| App Review xin quyền | **Không cần App Review** — chỉ cần xác thực OA |
| Nhắn lại khách bất kỳ lúc nào (tag) | Chỉ nhắn miễn phí trong **48 giờ** kể từ tin cuối của khách |

---

## KIẾN TRÚC (một câu)

Khách nhắn vào Zalo OA → Zalo báo cho **server** (Render, chạy 24/7) qua
**webhook** → server hỏi **Claude API** (bộ não) → gửi câu trả lời lại khách
→ nếu tin có **số điện thoại** thì lưu vào danh sách khách hàng.

## CÁC FILE TRONG DỰ ÁN

| File | Vai trò | Có cần sửa? |
|---|---|---|
| `product_knowledge.md` | Kiến thức sản phẩm, giá, chính sách | ✅ SỬA — quan trọng nhất |
| `.env` (chép từ `.env.example`) | Chìa khóa bí mật | ✅ Điền 1 lần |
| `app.py` | Người điều phối: nhận webhook, gọi não, gửi trả lời | ❌ |
| `claude_bot.py` | Bộ não Claude | ❌ |
| `zalo_api.py` | Gửi tin Zalo + tự làm mới token | ❌ |
| `store.py` | Trí nhớ hội thoại từng khách | ❌ |
| `leads.py` | Dò số điện thoại → lưu `khach_hang.csv` | ❌ |
| `render.yaml`, `Procfile` | Cấu hình chạy trên mây | ❌ |

---

## BƯỚC 1 — Tạo Zalo Official Account (làm trên điện thoại/máy tính)

1. Vào **https://oa.zalo.me** → "Tạo Official Account ngay".
2. Đăng nhập bằng Zalo của số **0984522337**.
3. Chọn loại **Doanh nghiệp** → ngành hàng phù hợp (Thực phẩm/Sức khỏe).
4. Tên OA: **Nhung Hươu Bổ Đà** (hoặc theo thương hiệu HiHa), thêm ảnh
   đại diện (logo), ảnh bìa, mô tả, địa chỉ.
5. **Xác thực OA** (bắt buộc để nhắn tin thoải mái): nộp Giấy phép kinh doanh
   — file có sẵn tại
   `01-Phong Marketing\Tai-lieu\...\Samnhungviet\Giấy Phép Kinh Doanh (1) (1).pdf`.
   Chờ Zalo duyệt (thường 1–3 ngày làm việc).

> Chưa xác thực thì OA bị giới hạn nhiều (khó tìm kiếm, giới hạn tin nhắn).
> Nên chờ xác thực xong rồi mới chạy bot chính thức.

## BƯỚC 2 — Tạo ứng dụng trên developers.zalo.me

1. Vào **https://developers.zalo.me** → đăng nhập cùng tài khoản Zalo trên.
2. "Tạo ứng dụng mới" → đặt tên ví dụ `NHBD Chatbot`.
3. Vào ứng dụng, ghi lại 2 thứ (điền vào `.env` sau):
   - **App ID** → `ZALO_APP_ID`
   - **Secret key** → `ZALO_APP_SECRET`
4. Menu **Official Account** trong ứng dụng → **liên kết OA** vừa tạo ở Bước 1.
5. Bật/kích hoạt **Official Account API** cho ứng dụng.

## BƯỚC 3 — Chuẩn bị code trên máy

1. Chép cả thư mục `Zalo-Bot-NHBD` này về nơi làm việc, ví dụ
   `C:\Users\hls\zalo-bot-nhbd` (nên để ngoài ổ D tài liệu cho gọn).
2. Chép `.env.example` thành `.env`, điền `ANTHROPIC_API_KEY`
   (dùng chung key với bot Facebook được), `ZALO_APP_ID`, `ZALO_APP_SECRET`.
3. Sửa `product_knowledge.md` nếu giá/chính sách đã thay đổi.
4. Thử "bộ não" ngay không cần Zalo:
   ```
   pip install -r requirements.txt
   python claude_bot.py
   ```
   Gõ câu hỏi như khách hàng, xem bot trả lời có ưng không.

## BƯỚC 4 — Lấy cặp token Zalo LẦN ĐẦU

Token Zalo OA chỉ sống **25 giờ**, kèm theo 1 **refresh token** (sống ~3
tháng) để đổi token mới. Bot đã tự động làm mới, bạn chỉ cần lấy **1 lần đầu**:

1. Vào **https://developers.zalo.me/tools/explorer** (API Explorer).
2. Chọn đúng ứng dụng `NHBD Chatbot`.
3. Bấm lấy **Access Token** → Zalo hiện cửa sổ đăng nhập/cấp quyền → đăng
   nhập bằng tài khoản quản trị OA (số 0984522337) → đồng ý.
4. Zalo trả về `access_token` và `refresh_token` → chép cả 2 vào `.env`:
   `ZALO_ACCESS_TOKEN`, `ZALO_REFRESH_TOKEN`.

> Sau lần đầu này, bot tự đổi token mỗi ~20 giờ và tự lưu. KHÔNG dùng lại
> refresh token cũ (mỗi cái chỉ dùng được 1 lần).

## BƯỚC 5 — Đưa lên mây (Render) chạy 24/7

Giống hệt bot Facebook đã làm:

1. Tạo repo GitHub **riêng** (ví dụ `zalo-bot-nhbd`), đẩy code lên.
   File `.gitignore` đã chặn `.env`, `tokens.json`, file khách — kiểm tra
   lại lần cuối trước khi push.
2. Vào **render.com** → New → **Blueprint** → chọn repo → Render tự đọc
   `render.yaml`.
3. Vào tab **Environment** của service, dán đủ các biến trong `.env`
   (ANTHROPIC_API_KEY, ZALO_APP_ID, ZALO_APP_SECRET, ZALO_ACCESS_TOKEN,
   ZALO_REFRESH_TOKEN, và ZALO_TOKEN_SCRIPT_URL nếu đã làm Bước 7).
4. Deploy xong, mở `https://ten-cua-ban.onrender.com/` — thấy dòng
   "Chatbot Zalo Nhung Huou Bo Da dang chay" là server sống.
5. Vào **uptimerobot.com** tạo monitor HTTP ping URL trên **mỗi 5 phút**
   (chống Render free ngủ → hết cảnh "bot trả lời chậm 30 giây").

## BƯỚC 6 — Khai báo Webhook cho Zalo

1. Vào **developers.zalo.me** → ứng dụng → mục **Webhook**.
2. Điền URL: `https://ten-cua-ban.onrender.com/webhook` → Lưu/Xác nhận.
3. Tick chọn sự kiện, tối thiểu:
   - **user_send_text** (người dùng gửi tin nhắn văn bản) — bắt buộc
   - user_send_image / sticker / file... — nên tick (bot sẽ đáp lịch sự)
4. **Thử ngay:** dùng 1 số Zalo khác (hoặc nhờ người nhà) tìm OA và nhắn
   "Nhung hươu giá bao nhiêu?" → bot phải trả lời trong vài giây.
   - Không thấy trả lời → vào Render xem **Logs** (có in từng bước 💬 ✅).

## BƯỚC 7 — (NÊN LÀM) Sao lưu token bằng Google Apps Script

Render free **khởi động lại là mất file** `tokens.json`. Nếu lúc đó refresh
token trong Environment đã cũ (vì bot đã đổi nhiều lần) thì bot đứng hình.
Cách chống: sao lưu token lên Google — bot đã hỗ trợ sẵn, chỉ cần:

1. Vào **script.google.com** → New project → dán đoạn sau:

   ```javascript
   // Lưu/đọc token Zalo cho chatbot NHBD
   function doPost(e) {
     var d = JSON.parse(e.postData.contents);
     if (d.loai === "zalo_token") {
       PropertiesService.getScriptProperties()
         .setProperty("zalo_token", JSON.stringify(d));
     }
     return ContentService.createTextOutput("ok");
   }
   function doGet(e) {
     var t = PropertiesService.getScriptProperties()
       .getProperty("zalo_token") || "{}";
     return ContentService.createTextOutput(t)
       .setMimeType(ContentService.MimeType.JSON);
   }
   ```

2. **Deploy → New deployment → Web app**, "Who has access" = **Anyone**.
3. Chép URL `/exec` được cấp → dán vào biến `ZALO_TOKEN_SCRIPT_URL`
   trên Render (và `.env` ở máy). Xong — bot tự sao lưu mỗi lần đổi token.

> Phương án chữa cháy nếu quên làm bước này: refresh token mới nhất luôn
> được in trong **Logs** của Render (dòng `🔑 REFRESH TOKEN MỚI`), chép nó
> vào Environment rồi khởi động lại service.

---

## QUY TẮC 48 GIỜ CỦA ZALO (khác Facebook — cần nhớ)

- OA chỉ được **trả lời miễn phí trong 48 giờ** kể từ tin nhắn gần nhất
  của khách (gọi là "tin Tư vấn", tối đa 8 tin cho mỗi lượt khách nhắn).
- Quá 48 giờ muốn chủ động nhắn khách → phải dùng tin **ZNS trả phí** và
  template được duyệt. Vì vậy **bot này chưa làm tính năng "theo đuổi
  khách sau 24h"** như bên Facebook — sẽ nâng cấp sau nếu cần (dùng ZNS).
- Bài học: bot nên **xin số điện thoại sớm** (đã cài trong tính cách bot)
  để nhân viên gọi lại được kể cả khi hết khung 48h.

## XEM DANH SÁCH KHÁCH ĐỂ LẠI SỐ ĐIỆN THOẠI

- Khách nhắn kèm SĐT → tự ghi vào `khach_hang.csv` (nguồn "Chatbot Zalo").
- ⚠️ Trên Render free, file CSV **mất khi server khởi động lại**. Trước mắt
  nên kiểm tra định kỳ; bước nâng cấp tiếp theo là ghi thẳng vào Google
  Sheet giống hạ tầng đã có của bot Facebook (thêm 1 Apps Script doPost
  ghi vào Sheet — làm tương tự Bước 7).

## SỰ CỐ THƯỜNG GẶP

| Hiện tượng | Nguyên nhân & cách xử lý |
|---|---|
| Nhắn OA mà bot im lặng | Webhook chưa lưu đúng URL, hoặc chưa tick `user_send_text`. Xem Logs Render có nhận sự kiện không. |
| Logs báo lỗi -216 / -124 liên tục | Token hỏng cả cặp → lấy lại token mới bằng API Explorer (Bước 4), cập nhật Environment, restart. |
| Bot trả lời chậm ~30 giây ở tin đầu | Render free đang "ngủ" → kiểm tra UptimeRobot còn ping không. |
| Bot tư vấn sai giá | Sửa `product_knowledge.md` → push GitHub → Render tự deploy lại. |
| Zalo báo "vượt giới hạn tin" | Đã gửi quá 8 tin tư vấn cho 1 lượt khách nhắn, hoặc quá khung 48h. |
| OA không tìm thấy trên Zalo | OA chưa được xác thực (Bước 1.5). |

## BẢO MẬT

- KHÔNG đưa `.env`, `tokens.json`, `khach_hang.csv` lên GitHub (đã gitignore).
- KHÔNG dán token/API key vào chỗ công khai. Secret key của app Zalo lộ ra
  là người khác chiếm được OA.
- Refresh token in trong Logs Render chỉ mình bạn xem được (tài khoản Render).
