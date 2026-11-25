# -*- coding: utf-8 -*-
"""Bộ lọc trước khi gửi: từ cấm (lời khuyên giao dịch, dự báo giá) và tài sản ngoài BTC/ETH.

Trả về danh sách lỗi; rỗng nghĩa là qua được.
"""
import re

# Cụm từ mang tính lời khuyên mua bán hoặc dự báo hướng giá.
TU_CAM = [
    'nên mua', 'nên bán', 'mua vào', 'bán ra', 'gom hàng', 'chốt lời', 'cắt lỗ ngay', 'vào lệnh',
    'sắp tăng', 'sắp giảm', 'sẽ tăng', 'sẽ giảm', 'tạo đáy', 'đáy giá', 'đỉnh giá', 'mục tiêu giá',
    'kỳ vọng giá', 'target', 'breakout', 'to the moon', 'x10', 'x100', 'pump', 'dump', 'all in',
    'chắc chắn tăng', 'chắc chắn giảm', 'cơ hội mua', 'điểm mua', 'điểm bán', 'long ngay', 'short ngay',
    'chịu áp lực theo', 'có thể chịu áp lực', 'có thể tăng giá', 'có thể giảm giá', 'sẽ hồi phục',
    'nên vào', 'nên thoát', 'canh mua', 'canh bán',
]

# Viết tắt được phép xuất hiện (không phải tên tài sản khác).
CHO_PHEP = {
    'BTC', 'ETH', 'ETF', 'USD', 'VND', 'CPI', 'PPI', 'PCE', 'FOMC', 'FED', 'SEC', 'CFTC', 'BLS', 'BEA',
    'GDP', 'DXY', 'ATH', 'OTP', 'YOY', 'MOM', 'TVL', 'VN', 'GMT', 'UTC', 'ET', 'EU', 'MICA', 'ESMA',
    'MAS', 'NHNN', 'UBCK', 'BTC.D', 'T', 'ISM', 'JOLTS', 'NFP', 'ECB', 'BOJ', 'IMF', 'WSJ', 'FT',
    'CNBC', 'AI', 'TP', 'HCM', 'CEO', 'NĐ', 'CP', 'TT', 'QH', 'NQ', 'FBI', 'PMI', 'ADP', 'UK', 'BOE',
    'CME', 'UBCKNN', 'FINCEN', 'OFAC', 'USA', 'IRS', 'CLARITY', 'BCT', 'APEC', 'NYSE', 'PYMNTS',
    'P2P', 'VIX', 'WTI', 'OPEC', 'NATO', 'WTO', 'IPO', 'SPX', 'EIA', 'BIS', 'FATF', 'DRW', 'TEST', 'API',
    'AP', 'CNN', 'BBC', 'OCC', 'FCA', 'SFC', 'FSB', 'IMF', 'G7', 'G20', 'PBOC', 'BRICS', 'AML', 'KYC',
    'II', 'III', 'IV', 'MSCI', 'NDAA', 'WSJ', 'NYT', 'NYT', 'IRGC', 'CENTCOM', 'LHQ', 'EU', 'OI',
}

TEN_CAM = [
    'solana', 'xrp', 'ripple', 'dogecoin', 'doge', 'bnb', 'binance coin', 'tether', 'usdt', 'usdc',
    'cardano', 'tron', 'toncoin', 'avalanche', 'polkadot', 'chainlink', 'shiba', 'litecoin', 'pepe',
    'sui', 'aptos', 'arbitrum', 'optimism', 'polygon', 'hyperliquid',
]


def _chu_tron(t):
    return re.sub(r'<[^>]+>', '', t)


def kiem(chu, than=None):
    """chu: toàn bộ chữ (soát từ cấm, tên tài sản); than: phần nội dung không gồm nhãn (soát viết tắt)."""
    loi = []
    tron = _chu_tron(chu)
    than = _chu_tron(than if than is not None else chu)
    thap = tron.lower()
    for t in TU_CAM:
        if re.search(r'(?<![\wÀ-ỹ])' + re.escape(t) + r'(?![\wÀ-ỹ])', thap):
            loi.append(f'từ cấm: "{t}"')
    for t in TEN_CAM:
        if re.search(r'(?<![\w])' + re.escape(t) + r'(?![\w])', thap):
            loi.append(f'tên tài sản ngoài BTC/ETH: "{t}"')
    for m in re.findall(r'(?<![\w.$])([A-Z]{2,6})(?![\w])', than):
        if m not in CHO_PHEP:
            loi.append(f'viết tắt lạ, cần xem lại: "{m}"')
    return sorted(set(loi))


def gom_chu(d, bo_nhan=False):
    """Gom mọi đoạn chữ trong file nội dung để soát; bo_nhan=True bỏ các nhãn in hoa."""
    ra = []
    bo = {'url', 'nguon_url'} | ({'nh', 'nhan', 'bd', 'gia'} if bo_nhan else set())

    def di(x):
        if isinstance(x, str):
            ra.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in bo:
                    di(v)
        elif isinstance(x, list):
            for v in x:
                di(v)
    di(d)
    return '\n'.join(ra)
