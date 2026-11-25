# -*- coding: utf-8 -*-
"""Lấy số liệu cho dải giá đầu bản tin.

- Hôm nay (chạy lúc sáng): BTC, ETH, tổng vốn hóa, BTC.D, Fear & Greed.
- Ngày đã qua (chạy bù): BTC, ETH, vốn hóa BTC, ETH/BTC, Fear & Greed
  (API miễn phí của CoinGecko không có lịch sử tổng vốn hóa).

Mốc chốt số: 06:30 giờ Việt Nam (23:30 UTC hôm trước).
Dùng: python lay_so_lieu.py 2026-11-05   -> in JSON dải giá
"""
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

VN = timezone(timedelta(hours=7))
CG = 'https://api.coingecko.com/api/v3'


_DEM = {}


def _get(url):
    """Gọi API có bộ nhớ đệm trong phiên và thử lại khi bị giới hạn (429)."""
    if url in _DEM:
        return _DEM[url]
    for lan in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'web3-daily-drop/1.0'})
            _DEM[url] = json.load(urllib.request.urlopen(req, timeout=30))
            return _DEM[url]
        except urllib.error.HTTPError as e:
            if e.code != 429 or lan == 2:
                raise
            time.sleep(20 * (lan + 1))


def so(x, le=0):
    """Định dạng số kiểu Việt Nam: 98.420 hoặc 2,1."""
    s = f'{x:,.{le}f}'
    return s.replace(',', '_').replace('.', ',').replace('_', '.')


def phan_tram(x):
    return ('+' if x >= 0 else '−') + so(abs(x), 1) + '%'


def _gan_nhat(chuoi, ms):
    return min(chuoi, key=lambda p: abs(p[0] - ms))[1]


def fear_greed(chot):
    """Giá trị đã công bố tại thời điểm chốt (chỉ số cập nhật lúc 00:00 UTC)."""
    d = _get('https://api.alternative.me/fng/?limit=30')['data']
    moc = chot.timestamp()
    for x in d:
        if int(x['timestamp']) <= moc:
            return int(x['value']), x['value_classification']
    return int(d[-1]['value']), d[-1]['value_classification']


def dai_gia(ngay):
    """ngay: 'YYYY-MM-DD' theo giờ VN. Trả list ô cho dải giá."""
    ngay_vn = datetime.strptime(ngay, '%Y-%m-%d').replace(tzinfo=VN)
    chot = ngay_vn.replace(hour=6, minute=30)
    ms, ms24 = chot.timestamp() * 1000, (chot - timedelta(hours=24)).timestamp() * 1000
    hom_nay = abs((datetime.now(VN) - chot).total_seconds()) < 6 * 3600
    o = []
    gia = {}
    for ma, ten in (('bitcoin', 'BTC'), ('ethereum', 'ETH')):
        c = _get(f'{CG}/coins/{ma}/market_chart?vs_currency=usd&days=12')
        p, p24 = _gan_nhat(c['prices'], ms), _gan_nhat(c['prices'], ms24)
        gia[ten] = (p, _gan_nhat(c['market_caps'], ms))
        bd = (p / p24 - 1) * 100
        o.append({'nh': ten, 'gt': '$' + so(p), 'bd': phan_tram(bd) + ' · 24h', 'huong': 'tang' if bd >= 0 else 'giam'})
    if hom_nay:
        g = _get(f'{CG}/global')['data']
        tong = g['total_market_cap']['usd']
        o.append({'nh': 'TOTAL MARKET CAP', 'gt': '$' + so(tong / 1e12, 2) + 'T',
                  'bd': phan_tram(g['market_cap_change_percentage_24h_usd']),
                  'huong': 'tang' if g['market_cap_change_percentage_24h_usd'] >= 0 else 'giam'})
        o.append({'nh': 'BTC.D', 'gt': so(g['market_cap_percentage']['btc'], 1) + '%', 'bd': 'thị phần vốn hóa'})
    else:
        o.append({'nh': 'BTC MARKET CAP', 'gt': '$' + so(gia['BTC'][1] / 1e12, 2) + 'T', 'bd': 'vốn hóa Bitcoin'})
        o.append({'nh': 'ETH/BTC', 'gt': so(gia['ETH'][0] / gia['BTC'][0], 4), 'bd': 'tỷ giá chéo'})
    v, nhan = fear_greed(chot)
    o.append({'nh': 'FEAR & GREED', 'gt': str(v), 'bd': nhan})
    return o


def vang(chot):
    """Giá vàng tương lai COMEX (GC=F) tại thời điểm chốt và % thay đổi 24h, từ Yahoo Finance."""
    try:
        c = _get('https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=1h&range=10d')
    except Exception:
        c = _get('https://query2.finance.yahoo.com/v8/finance/chart/GC=F?interval=1h&range=10d')
    c = c['chart']['result'][0]
    ts, gia = c['timestamp'], c['indicators']['quote'][0]['close']
    diem = [(t * 1000, g) for t, g in zip(ts, gia) if g is not None]
    ms, ms24 = chot.timestamp() * 1000, (chot - timedelta(hours=24)).timestamp() * 1000
    truoc = [d for d in diem if d[0] <= ms]
    p = truoc[-1][1] if truoc else diem[-1][1]
    p24 = _gan_nhat([d for d in diem if d[0] <= ms24] or diem, ms24)
    return p, (p / p24 - 1) * 100


def _coinbase(ten, chot):
    """Giá đóng cửa nến 15 phút quanh mốc chốt và 24h trước: [[ms, giá]]. Nguồn dự phòng."""
    ra = []
    for moc in (chot - timedelta(hours=24), chot):
        tu, den = moc - timedelta(hours=2), min(moc + timedelta(minutes=30), datetime.now(VN))
        u = ('https://api.exchange.coinbase.com/products/%s-USD/candles?granularity=900&start=%s&end=%s'
             % (ten, *(t.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') for t in (tu, den))))
        ra += [[(c[0] + 900) * 1000, c[4]] for c in _get(u) if c[0] + 900 <= den.timestamp()]
    return ra


def snapshot(ngay, gio='08:00'):
    """Market Snapshot dạng chữ: BTC, ETH, Vàng, chốt tại `gio` (giờ VN). Trả list (tên, giá, biến động 24h)."""
    ngay_vn = datetime.strptime(ngay, '%Y-%m-%d').replace(tzinfo=VN)
    h, m = (int(x) for x in gio.split(':'))
    chot = ngay_vn.replace(hour=h, minute=m)
    ms, ms24 = chot.timestamp() * 1000, (chot - timedelta(hours=24)).timestamp() * 1000
    # giá đã chốt không đổi nữa: lưu lại để gửi 3 nhóm liên tiếp không phải gọi API 3 lần
    luu = Path(__file__).resolve().parent / 'xuat' / f'gia-{ngay}-{gio.replace(":", "")}.json'
    da_chot = datetime.now(VN) >= chot + timedelta(minutes=3)
    if da_chot and luu.exists():
        return [tuple(x) for x in json.loads(luu.read_text(encoding='utf-8'))]
    ra = []
    for ma, ten in (('bitcoin', 'BTC'), ('ethereum', 'ETH')):
        try:
            c = _get(f'{CG}/coins/{ma}/market_chart?vs_currency=usd&days=12')['prices']
        except Exception as x:  # CoinGecko có thể chặn máy chủ cloud
            print(f'CoinGecko lỗi ({x}), dùng Coinbase cho {ten}', file=sys.stderr)
            c = _coinbase(ten, chot)
        p, p24 = _gan_nhat(c, ms), _gan_nhat(c, ms24)
        ra.append((ten, '$' + so(p), phan_tram((p / p24 - 1) * 100)))
    try:
        g, bd = vang(chot)
        ra.append(('Vàng', '$' + so(g, 1) + '/oz', phan_tram(bd)))
    except Exception as x:  # thiếu vàng thì bỏ dòng vàng, không làm hỏng cả bản tin
        print(f'CẢNH BÁO: không lấy được giá vàng ({x}), bản tin sẽ không có dòng Vàng', file=sys.stderr)
    if da_chot and len(ra) == 3:
        luu.parent.mkdir(exist_ok=True)
        luu.write_text(json.dumps(ra, ensure_ascii=False), encoding='utf-8')
    return ra


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(dai_gia(sys.argv[1]), ensure_ascii=False, indent=1))
