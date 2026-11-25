# -*- coding: utf-8 -*-
"""Bản tin sáng Web3 Daily Drop dạng chữ: soạn, soát và gửi Telegram.

  python ban_tin.py dung noi-dung/2026-11-10.json   # soạn + soát, lưu xuat/<ngày>.txt, không gửi
  python ban_tin.py gui  noi-dung/2026-11-10.json   # soạn rồi gửi tới TELEGRAM_CHAT_ID trong .env
  python ban_tin.py tim-chat                        # liệt kê nhóm/kênh bot đã được thêm vào
  python ban_tin.py doi 08:05                       # chờ tối đa 8 phút rồi báo còn bao lâu (dùng trên cloud)
  thêm --han 10:00 vào lệnh gui: quá giờ này (giờ VN) thì không gửi

File nội dung (JSON):
  ngay_iso, tam_diem, vi_mo[], crypto[], phap_ly[], lich[[giờ, sự kiện]]
  mỗi tin: {"tieu_de", "noi_dung", "nguon", "url", "vn": true nếu là tin trong nước}
Market Snapshot (BTC, ETH, Vàng) tự lấy, chốt 06:30 giờ VN.
"""
import html
import json
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

import kiem_tra
import lay_so_lieu

GOC = Path(__file__).resolve().parent
VN = timezone(timedelta(hours=7))

# Chỉ gửi vào các nhóm này (và TELEGRAM_CHAT_ID trong .env của máy người dùng)
NHOM = {'-5401635367': 'Web3 News', '-1004301417072': 'Test bot', '-1004407051673': 'Test AI Daily Update'}


def _giay_toi(gio):
    """Số giây còn lại tới giờ VN này hôm nay (âm nếu đã qua)."""
    h, m = (int(x) for x in gio.split(':'))
    nay = datetime.now(VN)
    return (nay.replace(hour=h, minute=m, second=0, microsecond=0) - nay).total_seconds()


def _che(x):
    """Che token trong thông báo lỗi: địa chỉ Telegram có chứa token."""
    return re.sub(r'\d{6,}:[\w-]{20,}', '<token>', str(x))


def env():
    """Đọc cấu hình: biến môi trường (dùng trên cloud) rồi file .env (dùng trên máy) ghi đè."""
    import os
    d = {k: v for k, v in os.environ.items() if k.startswith('TELEGRAM_')}
    p = GOC / '.env'
    if p.exists():
        for dong in p.read_text(encoding='utf-8').splitlines():
            if '=' in dong and not dong.startswith('#'):
                k, v = dong.split('=', 1)
                d[k.strip()] = v.strip()
    return d


def _c(t):
    """Thoát HTML, giữ <b>...</b> người viết đánh dấu. Bỏ thoát trước để '&amp;' không thành '&amp;amp;'."""
    t = html.escape(html.unescape(t), quote=False)
    return re.sub(r'&lt;(/?)b&gt;', r'<\1b>', t)


def _muc(tieu_de, tin):
    dong = [f'<b>{tieu_de}</b>']
    for x in tin:
        co = '🇻🇳 ' if x.get('vn') else ''
        dong.append(f'• {co}<b>{_c(x["tieu_de"])}:</b> {_c(x["noi_dung"])}')
    return dong


def soan(d):
    ngay = d['ngay_iso']
    dd_mm = f'{ngay[8:10]}/{ngay[5:7]}'
    gio_so = d.get('gio_so_lieu', '08:00')
    snap = d.get('snapshot') or lay_so_lieu.snapshot(ngay, gio_so)
    dong = [f'📊 <b>Web3 Market Update | {dd_mm}</b>', '',
            f'<b>Tâm điểm tin tức:</b> {_c(d["tam_diem"])}', '',
            '<b>Market Snapshot</b>']
    dong += [f'• {ten}: {gia} | {bd}' for ten, gia, bd in snap]
    dong += [f'<i>Data timestamp: {gio_so}, GMT+7</i>', '']
    if d.get('vi_mo'):
        dong += _muc('Macro &amp; Geopolitics', d['vi_mo']) + ['']
    dong += _muc('Ecosystem Developments', d['crypto']) + ['']
    dong += _muc('Regulatory &amp; Policy Updates', d['phap_ly']) + ['']
    dong.append('<b>Lịch đáng chú ý (theo giờ Việt Nam)</b>')
    dong += [f'• {_c(g)} {_c(s)}' for g, s in d['lich']]
    nhom = {}
    for x in d.get('vi_mo', []) + d['crypto'] + d['phap_ly'] + d.get('nguon_them', []):
        if x.get('url'):
            ds = nhom.setdefault(x['nguon'], [])
            if x['url'] not in ds:
                ds.append(x['url'])
    nguon = []
    for ten, ds in nhom.items():
        if len(ds) == 1:
            nguon.append(f'<a href="{html.escape(ds[0])}">{html.escape(ten)}</a>')
        else:
            so_link = ', '.join(f'<a href="{html.escape(u)}">{i}</a>' for i, u in enumerate(ds, 1))
            nguon.append(f'{html.escape(ten)} ({so_link})')
    dong += ['', '<b>Data Source:</b> ' + ' · '.join(['CoinGecko', 'Yahoo Finance'] + nguon), '',
             '<i>Thông tin tham khảo, không phải lời khuyên đầu tư.</i>']
    s = '\n'.join(dong)
    if len(re.sub(r'<[^>]+>', '', s)) > 4000:
        raise SystemExit('Bản tin dài quá giới hạn 4.096 ký tự của Telegram, cần rút gọn.')
    return s


SO = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣']


def _ampm(gio):
    """'08:30' -> '08:30 AM'; giữ nguyên nếu đã có AM/PM."""
    if 'M' in gio.upper():
        return gio
    h, m = (int(x) for x in gio.split(':'))
    return f'{(h % 12) or 12:02d}:{m:02d} {"AM" if h < 12 else "PM"}'


def soan_ke_chuyen(d):
    """Kiểu 'Daily Drop': tiêu đề lớn, mở đầu, Market Check, 3–5 câu chuyện đánh số có nguồn."""
    ngay = d['ngay_iso']
    gio = _ampm(d.get('gio', '08:05'))
    gio_so = d.get('gio_so_lieu', '08:00')
    snap = d.get('snapshot') or lay_so_lieu.snapshot(ngay, gio_so)
    dong = [f'<b>[WEB3 DAILY DROP | {ngay[8:10]}/{ngay[5:7]}/{ngay[:4]} | {gio}]</b>', '',
            f'🚨 <b>{_c(d["tieu_de_lon"]).upper()}</b>', _c(d['mo_dau']), '',
            '📊 <b>MARKET CHECK</b>']
    dong += [f'{ten}: {gia} ({bd} 24h)' for ten, gia, bd in snap]
    dong.append(f'<i>Số liệu lúc {_ampm(gio_so)}</i>')
    for i, t in enumerate(d['tin']):
        dong += ['', f'{SO[i]} <b>{_c(t["tieu_de"]).upper()}</b>']
        dong += [_c(x) for x in t['doan']]
        if t.get('url'):
            dong.append(f'<i>Nguồn: <a href="{html.escape(t["url"])}">{html.escape(t["nguon"])}</a>, {html.escape(t["ngay_nguon"])}</i>')
    if d.get('lich'):
        dong += ['', '🗓 <b>LỊCH HÔM NAY (GIỜ VIỆT NAM)</b>'] + [f'{_c(g)} · {_c(s)}' for g, s in d['lich']]
    dong += ['', '<i>Thông tin tham khảo, không phải lời khuyên đầu tư.</i>']
    s = '\n'.join(dong)
    if len(re.sub(r'<[^>]+>', '', s)) > 4000:
        raise SystemExit('Bản tin dài quá giới hạn 4.096 ký tự của Telegram, cần rút gọn.')
    return s


def dung(p):
    d = json.loads(Path(p).read_text(encoding='utf-8'))
    loi = kiem_tra.kiem(kiem_tra.gom_chu(d), kiem_tra.gom_chu(d, bo_nhan=True))
    if loi:
        raise SystemExit(f'{Path(p).name}: không qua bộ lọc:\n  ' + '\n  '.join(loi))
    cu = []
    nam = int(d['ngay_iso'][:4])
    hom_nay = datetime.strptime(d['ngay_iso'], '%Y-%m-%d')
    for t in d.get('tin', []):
        m = re.fullmatch(r'(\d{1,2})/(\d{1,2})', t.get('ngay_nguon', '').strip())
        if m and (hom_nay - datetime(nam, int(m.group(2)), int(m.group(1)))).days > 1:
            cu.append(f'{t["tieu_de"]} ({t["ngay_nguon"]})')
    if cu:
        raise SystemExit('Tin cũ hơn 24h, phải thay:\n  ' + '\n  '.join(cu))
    s = soan_ke_chuyen(d) if 'tin' in d else soan(d)
    ra = GOC / 'xuat' / f'{Path(p).stem}.txt'
    ra.parent.mkdir(exist_ok=True)
    ra.write_text(s, encoding='utf-8')
    return s


def gui(p, chat=None):
    e = env()
    tok, chat = e.get('TELEGRAM_BOT_TOKEN'), chat or e.get('TELEGRAM_CHAT_ID')
    if not tok or not chat:
        raise SystemExit('Thiếu TELEGRAM_BOT_TOKEN hoặc TELEGRAM_CHAT_ID trong .env')
    cho_phep = set(NHOM)
    if (GOC / '.env').exists() and e.get('TELEGRAM_CHAT_ID'):
        cho_phep.add(e['TELEGRAM_CHAT_ID'])
    if str(chat) not in cho_phep:
        raise SystemExit(f'Không gửi: {chat} không nằm trong danh sách nhóm cho phép.')
    s = dung(p)
    for lan in range(3):
        try:
            r = requests.post(f'https://api.telegram.org/bot{tok}/sendMessage', timeout=60, json={
                'chat_id': chat, 'text': s, 'parse_mode': 'HTML',
                'link_preview_options': {'is_disabled': True}})
            break
        except requests.exceptions.ConnectionError as x:
            if lan == 2:
                raise SystemExit('Không kết nối được Telegram: ' + _che(x)) from None
            time.sleep(5 * (lan + 1))
        except requests.exceptions.RequestException as x:  # có thể đã gửi rồi, không tự gửi lại
            raise SystemExit('Telegram không trả lời, kiểm tra nhóm trước khi gửi lại: ' + _che(x)) from None
    j = r.json()
    if not j.get('ok'):
        raise SystemExit(f'Telegram từ chối: {j.get("description")}')


def tim_chat():
    tok = env().get('TELEGRAM_BOT_TOKEN')
    try:
        up = requests.get(f'https://api.telegram.org/bot{tok}/getUpdates', timeout=30).json()['result']
    except requests.exceptions.RequestException as x:
        raise SystemExit('Không kết nối được Telegram: ' + _che(x)) from None
    thay = {}
    for u in up:
        for k in ('message', 'channel_post', 'my_chat_member', 'edited_message', 'edited_channel_post'):
            if k in u:
                c = u[k]['chat']
                thay[c['id']] = f'{c.get("type")}: {c.get("title") or c.get("username") or c.get("first_name")}'
    for i, t in thay.items():
        print(i, t)
    if not thay:
        print('Chưa thấy nhóm/kênh nào. Thêm bot vào nhóm hoặc kênh rồi gửi một tin, hoặc bấm Start trong chat riêng.')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh, thamso = sys.argv[1], sys.argv[2:]
    chat = None
    if '--chat' in thamso:  # gửi tới chat khác TELEGRAM_CHAT_ID, vd nhóm test
        i = thamso.index('--chat')
        chat = thamso[i + 1]
        del thamso[i:i + 2]
    if '--han' in thamso:  # quá giờ này thì thôi, tránh gửi bản tin sáng vào buổi chiều
        i = thamso.index('--han')
        han = thamso[i + 1]
        del thamso[i:i + 2]
        if _giay_toi(han) < 0:
            raise SystemExit(f'Đã quá {han} giờ VN, không gửi.')
    if '--cho' in thamso:  # chờ tới giờ VN này (vd 08:05) rồi mới gửi; đã dựng xong trước đó
        i = thamso.index('--cho')
        gio_cho = thamso[i + 1]
        del thamso[i:i + 2]
        cho = _giay_toi(gio_cho)
        if 0 < cho <= 3 * 3600:
            for p in thamso:
                dung(p)  # dựng và soát trước khi chờ để lỗi lộ ra sớm
            print(f'Chờ {int(cho // 60)} phút tới {gio_cho} rồi gửi...', flush=True)
            time.sleep(cho)
    if lenh == 'doi':  # mỗi lần chờ tối đa 8 phút vì cloud giới hạn 10 phút một lệnh
        con = _giay_toi(thamso[0])
        if con > 0:
            time.sleep(min(con, 480))
            con = _giay_toi(thamso[0])
        print('DEN GIO' if con <= 0 else f'CON {int(con // 60) + 1} PHUT')
        sys.exit()
    if lenh == 'tim-chat':
        tim_chat()
    for p in thamso:
        if lenh == 'dung':
            print(dung(p))
        elif lenh == 'gui':
            gui(p, chat)
            print(Path(p).stem, 'đã gửi')
