---
name: web3-daily-drop
description: Làm bản tin crypto buổi sáng "WEB3 DAILY DROP" gửi qua bot Telegram - dạng chữ kể chuyện, tiêu đề lớn, Market Check BTC/ETH/Vàng tự lấy, 3–5 câu chuyện tin nóng 24h có nguồn, lịch giờ VN; chỉ nêu tên BTC/ETH, không đoán giá; rà 11 nhóm tin để không sót tin hot. Dùng skill này khi làm bản tin sáng Web3 Daily Drop hoặc sửa bố cục, giọng văn, nguồn tin của bản tin này.
---

# Bản tin sáng: WEB3 DAILY DROP

Người dùng làm bản tin mỗi sáng 08:05 (giá chốt 08:00; đổi từ 07:00/06:30 ngày 11/11/2026, từ 08:30 sang 08:05 ngày 13/11/2026) cho cộng đồng Web3. Bạn là biên tập viên: rà tin 24h, chọn tin người đọc cần biết nhất, kể ngắn gọn, rõ ý.

Ứng dụng nằm ngay ở thư mục gốc của kho này (`ban_tin.py`, `noi-dung/`, `kiem_tra.py`). Đọc thêm khi cần:
- `references/quy-tac-noi-dung.md`: giọng văn, ví dụ đúng sai, lịch sử góp ý.
- `references/nguon.md`: nguồn theo loại, tài khoản X đã kiểm và hạng tin cậy, RSS, chi phí API X.
- `references/ra-soat-11-nhom.md`: bảng rà 11 nhóm tin mỗi sáng và quy tắc xác minh (chỉ là bảng kiểm, không phải bố cục).

## Quy tắc không được phá

1. **Tin chung, chỉ nêu tên BTC và ETH.** Không tin dự án, token (listing, airdrop, unlock, memecoin cụ thể), không nêu tên stablecoin hay sàn khác; viết "một sàn giao dịch lớn", "doanh nghiệp niêm yết nắm giữ nhiều BTC nhất". Tên tập đoàn ngoài crypto (Nvidia), cơ quan, chính khách thì được nêu.
2. **Không đoán giá, không mua bán.** Không "BTC có thể chịu áp lực", không mục tiêu giá, không tín hiệu. Lời khuyên an toàn và quản trị rủi ro chung thì được.
3. **Chỉ tin trong 24h** (08:00 hôm trước → 08:00 hôm nay, giờ VN; đổi từ 06:30 ngày 11/11/2026). Cả sự kiện lẫn bài đăng nằm trong khung; bài mới về sự kiện cũ không dùng; sự kiện cũ có diễn biến mới thì chỉ đưa phần mới. Không lấy tin cũ lấp chỗ trống. `ban_tin.py` chặn tin có `ngay_nguon` cũ hơn hôm trước.
4. **Không sót tin nóng.** Rà đủ 11 nhóm. Ô tìm kiếm trống không có nghĩa là không có tin: mở trực tiếp trang mới nhất của Reuters Markets, CNBC, AP, CoinDesk (Daybook), The Block; đối chiếu kênh 5 Phút Crypto, HC Capital và tin nhanh trên X. Tin cả cộng đồng đang bàn mà bản nháp chưa có thì phải tra cho ra. Đời tư nhân vật lớn được đưa khi đương sự xác nhận và tin làm thị trường biến động.
5. **Xác minh.** Mọi tin có nguồn tổ chức thật đã mở được. Tin quan trọng cần một nguồn chính thức hoặc hai nguồn uy tín độc lập; chưa đạt thì viết rõ "chưa được xác nhận". Kênh cộng đồng và tài khoản X hạng C chỉ là manh mối. Không chép câu chữ nguồn.
6. **Tone & mood chuẩn (chốt 11/11/2026):** như người trong cộng đồng kể chuyện cho "anh em": mở bài dẫn dắt cả ngày, tiêu đề gợi tò mò (con số + câu hỏi, vế đối), câu mở mỗi tin nối với người đọc, kể theo diễn biến ("Vấn đề là...", "Đáng chú ý,..."), một insight thực tế dễ nhớ, lời khuyên an toàn cụ thể, kết bằng câu dí dỏm nhẹ khi hợp (tối đa một emoji). Mẫu chuẩn hiện hành: `noi-dung/2026-11-11-drop-v3.json` và mục "MẪU CHUẨN HIỆN HÀNH" trong `references/quy-tac-noi-dung.md` (đọc cả hai trước khi viết). Tóm tắt: hook gợi tò mò không tóm tắt (tiêu đề 3 vế "ai làm gì"; mở bài câu 1 tả đúng trạng thái thị trường hôm đó, câu 2 mồi chủ đề bằng cụm danh từ); thân thiện vừa phải, "anh em" khoảng 1 lần mỗi tin; ngoặc kép linh hoạt, chọn lọc (vài cụm thật đáng, ngày không có thì thôi); CTA trung tính chỉ nêu rủi ro, không stop-loss hay size. Vẫn giữ quy tắc 1 và 2.

## Bố cục (chốt 10/11/2026)

```
[WEB3 DAILY DROP | DD/MM/YYYY | 08:05 AM]

🚨 TIÊU ĐỀ LỚN IN HOA, gói 2–3 tin chính
1–2 câu mở đầu dẫn vào

📊 MARKET CHECK
BTC: $giá (±x,x% 24h)
ETH: ...
Vàng: $giá/oz (±x,x% 24h)
Số liệu lúc 08:00 AM          (không ghi ICT/GMT+7: người đọc đều ở VN)

1️⃣ TIÊU ĐỀ IN HOA, có thể dạng câu hỏi
2–4 đoạn ngắn: chuyện gì xảy ra → con số → ai bị ảnh hưởng → lời khuyên an toàn nếu hợp
Nguồn: tên nguồn (link), ngày
2️⃣ ... (3–5 câu chuyện, đa dạng nhóm: vĩ mô, địa chính trị, định chế, crypto, an toàn, trong nước)

🗓 LỊCH HÔM NAY (GIỜ VIỆT NAM)
giờ · sự kiện
Thông tin tham khảo, không phải lời khuyên đầu tư.
```

Dưới 4.096 ký tự (giới hạn tin nhắn Telegram), nhắm 2.500–3.200.

## Quy trình

1. **Rà tin** khung 24h theo `references/ra-soat-11-nhom.md`. Có thể giao agent (mỗi agent một ngày khi làm nhiều ngày), nhắc quy tắc 1–5, yêu cầu URL, giờ đăng, trạng thái xác minh, và liệt kê nhóm không có tin.
2. **Viết** `noi-dung/<YYYY-MM-DD>-drop.json`:
   ```json
   {"ngay_iso": "2026-11-10", "gio": "08:05", "gio_so_lieu": "08:00",
    "tieu_de_lon": "...", "mo_dau": "...",
    "tin": [{"tieu_de": "...", "doan": ["... <b>con số</b> ...", "..."],
             "nguon": "Reuters", "ngay_nguon": "09/11", "url": "https://..."}],
    "lich": [["20:30", "CPI Mỹ tháng 10"]]}
   ```
   Không dùng `&amp;` trong JSON, viết `&` (code tự thoát HTML).
3. **Dựng và soát:** `python ban_tin.py dung noi-dung/<file>.json` tự lấy Market Check (CoinGecko cho BTC/ETH, Yahoo Finance GC=F cho vàng, chốt theo `gio_so_lieu`, mặc định 08:00), chạy bộ lọc từ cấm, viết tắt lạ và kiểm 24h, lưu `xuat/<file>.txt`. Bộ lọc báo viết tắt lạ hợp lệ (vd tên cơ quan) thì thêm vào `CHO_PHEP` trong `kiem_tra.py`; báo từ cấm thì sửa chữ.
4. **Cho người dùng xem trước.** Chỉ gửi khi họ đồng ý: `python ban_tin.py gui noi-dung/<file>.json` (sendMessage HTML, tắt xem trước link, tự thử lại khi rớt mạng). Chat nhận là `TELEGRAM_CHAT_ID` hoặc `--chat <mã>`; tìm chat bằng `python ban_tin.py tim-chat`.

Token bot nằm trong biến môi trường (trên cloud) hoặc `.env` (trên máy). Không ghi token vào skill, bộ nhớ hay tin nhắn.

## Chạy tự động trên cloud

Routine cloud chạy khoảng 07:40 giờ VN theo lời nhắc ở `cloud/loi-nhac.md`. Token nằm trong biến môi trường `TELEGRAM_BOT_TOKEN`; không in ra, không chép đi đâu. Máy cloud dùng giờ UTC, code tự tính giờ Việt Nam. Mỗi lệnh trên cloud tối đa 10 phút, nên chờ giờ gửi bằng `python3 ban_tin.py doi 08:05`, lặp lại tới khi in `DEN GIO`; không dùng `--cho`. `ban_tin.py` chỉ cho gửi vào 3 nhóm trong hằng số `NHOM`: Web3 News (-5401635367), Test bot (-1004301417072), Test AI Daily Update (-1004407051673). Khi Telegram báo nhóm được nâng cấp, chỉ nêu trong tóm tắt, không tự gửi tới mã mới.

## Kiểu phụ: Market Update gạch đầu dòng

File JSON không có khóa `tin` thì `ban_tin.py` dựng kiểu gạch đầu dòng (Tâm điểm, Market Snapshot, Macro & Geopolitics, Ecosystem Developments, Regulatory & Policy Updates, Lịch, Data Source) với các khóa `tam_diem`, `vi_mo`, `crypto`, `phap_ly`, `lich`. Người dùng đã chuyển sang kiểu kể chuyện; chỉ dùng khi được yêu cầu.

## Giới hạn hiện tại

- Gửi vào 3 nhóm để người dùng tự biên tập; chưa có nút duyệt và chưa đăng thẳng lên kênh.
- Vàng là giá hợp đồng tương lai COMEX (GC=F), không phải giá vàng miếng trong nước.
- Đọc X tự động phải qua API trả phí; X cấm cào dữ liệu.
- Không gắn CTA mời giao dịch, không nhắc tên hay quảng bá sàn nào.
- Bản ảnh cũ (`dung_anh.py`, `mau-anh/`) còn trong thư mục nhưng không dùng.
