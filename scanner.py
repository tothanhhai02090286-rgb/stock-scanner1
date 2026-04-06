import yfinance as yf
import pandas as pd
import requests
import datetime
import pytz
import time
import logging
import os
from datetime import timedelta

# =========================
# ⚙️ CONFIG
# =========================
SERVER = "https://discord.com/api/webhooks/1490251047174930603/D8YLvB-EuKi2Uu4LrX5JPY1iVxqA-W_5o3XboicyAFOwpr2jCq3bSPXz6iBgSx_4rqqL"

# DANH SÁCH MÃ HOSE MỞ RỘNG (đã thêm nhiều mã)
TICKERS = [
    # === NGÂN HÀNG ===
    'ACB', 'BID', 'CTG', 'MBB', 'TCB', 'VPB', 'VCB', 'STB', 'EIB', 'LPB',
    'SHB', 'OCB', 'HDB', 'MSB', 'NAB', 'VIB', 'BVB', 'PGB', 'ABB', 'KLB',

    # === THÉP ===
    'HPG', 'HSG', 'NKG', 'TLH', 'POM', 'VIS', 'DAH', 'SMC', 'TVN', 'VGS',

    # === BẤT ĐỘNG SẢN ===
    'DIG', 'DXG', 'PDR', 'NVL', 'VRE', 'NLG', 'KBC', 'SIP', 'VHM', 'VIC',
    'KDH', 'HDG', 'CEO', 'LDG', 'ITC', 'QCG', 'HQC', 'SJS', 'TCH', 'NBB',
    'BCM', 'IDC', 'SZC', 'TIP', 'D2D', 'NTC', 'SZL', 'GVR', 'PHR', 'TDC',

    # === CHỨNG KHOÁN ===
    'SSI', 'VND', 'HCM', 'SHS', 'CTS', 'VCI', 'BVS', 'ORS', 'APG', 'TVB',
    'BSI', 'FTS', 'MBS', 'PSI', 'VDS', 'WSS', 'EVS', 'TVI', 'BMS', 'VFS',

    # === BÁN LẺ & TIÊU DÙNG ===
    'MWG', 'FPT', 'PET', 'PNJ', 'FRT', 'VNM', 'SAB', 'MSN', 'DGW', 'AST',
    'VHC', 'ANV', 'MPC', 'IDI', 'ACL', 'CMX', 'HVG', 'ABT', 'BFC', 'FMC',

    # === DẦU KHÍ & NĂNG LƯỢNG ===
    'GAS', 'PLX', 'BSR', 'PVC', 'PVS', 'PVD', 'PVB', 'PXS', 'PSH', 'OIL',
    'NT2', 'POW', 'QTP', 'BTP', 'HND', 'VSH', 'CHP', 'DRL', 'SJD', 'TMP',

    # === XÂY DỰNG & VẬT LIỆU ===
    'CTD', 'CII', 'VCG', 'HHV', 'LCG', 'L18', 'TCO', 'VNE', 'VMC', 'HUT',
    'HT1', 'BCC', 'VLB', 'ACC', 'BDT', 'BMC', 'BGM', 'BIC', 'BHS', 'BFC',

    # === CÔNG NGHỆ & VIỄN THÔNG ===
    'CMG', 'EIB', 'SGT', 'VGI', 'FOX', 'CTR', 'SAM', 'SRF', 'VTL', 'VTA',

    # === DƯỢC PHẨM & Y TẾ ===
    'DHG', 'IMP', 'TRA', 'DBD', 'DCL', 'DP3', 'DVN', 'VDP', 'OPC', 'AMV',

    # === THỦY SẢN ===
    'VHC', 'ANV', 'MPC', 'IDI', 'ACL', 'CMX', 'HVG', 'ABT', 'BFC', 'FMC',

    # === NHỰA & BAO BÌ ===
    'DPM', 'DGC', 'AAA', 'BMP', 'NTP', 'RDP', 'DPR', 'HDP', 'LIX', 'TPP',

    # === CAO SU & NHỰA ===
    'CSV', 'DRC', 'SRC', 'TRC', 'PHR', 'GVR', 'RDP', 'HDP', 'CTR', 'DRI',

    # === VẬN TẢI & LOGISTICS ===
    'GMD', 'HAH', 'VSC', 'PVT', 'TCL', 'VOS', 'VTO', 'SGP', 'STG', 'NCT',
    'DDV', 'DPP', 'HCT', 'HPT', 'LGL', 'MDG', 'NDN', 'NHA', 'PIC', 'PJT',

    # === HÀNG KHÔNG ===
    'VJC', 'ACV', 'HVN', 'VNA', 'BAV', 'SGN', 'AST', 'AXR', 'CSV', 'DAE',

    # === ĐIỆN TỬ ===
    'REE', 'CTI', 'DHA', 'DQC', 'HAP', 'HAR', 'HHS', 'HPD', 'HVA', 'KMR',

    # === KHÁC ===
    'BVH', 'PVI', 'PTI', 'MIG', 'BIC', 'BMI', 'MBB', 'PAN', 'VNR', 'VTO'
]

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scanner.log"),
        logging.StreamHandler()
    ]
)

def now():
    return datetime.datetime.now(pytz.timezone('Asia/Ho_Chi_Minh')).strftime('%H:%M %d/%m')

# =========================
# 📥 DOWNLOAD DATA
# =========================
def safe_download(ticker):
    """Tải dữ liệu an toàn"""
    try:
        df = yf.download(ticker, period="180d", progress=False)
        if df is None or df.empty or len(df) < 50:
            return None
        return df
    except Exception as e:
        logging.error(f"{ticker}: Lỗi tải - {e}")
        return None

# =========================
# 📈 CHỈ BÁO KỸ THUẬT
# =========================
def calc_rsi(df, n=14):
    """Tính RSI"""
    delta = df['Close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=n, min_periods=n).mean()
    avg_loss = loss.rolling(window=n, min_periods=n).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.fillna(50)

def calc_ma(df, period=20):
    """Tính đường MA"""
    return df['Close'].rolling(window=period).mean()

def calc_volume_ratio(df):
    """Tính tỷ lệ volume hiện tại so với trung bình 20 phiên"""
    vol_now = float(df['Volume'].iloc[-1])
    vol_avg = float(df['Volume'].iloc[-20:].mean())
    if vol_avg == 0:
        return 1
    return vol_now / vol_avg

def calc_atr(df, n=14):
    """Tính ATR"""
    high = df['High']
    low = df['Low']
    close = df['Close']

    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    atr = tr.rolling(window=n).mean()
    return float(atr.iloc[-1]) if len(atr) > 0 else 0

# =========================
# 🎯 BREAKOUT DETECTION
# =========================
def breakout_soft(df):
    """
    Điều kiện breakout GIẢM:
    - Giá > 97% đỉnh 20 ngày
    - Volume > 1.2x trung bình
    """
    if len(df) < 30:
        return False

    last = float(df['Close'].iloc[-1])
    prev_high = float(df['Close'].iloc[-20:-1].max())
    vol_ratio = calc_volume_ratio(df)

    gia_gan_dinh = last > prev_high * 0.97
    volume_tot = vol_ratio > 1.2

    return gia_gan_dinh and volume_tot

def breakout_medium(df):
    """
    Điều kiện breakout TRUNG BÌNH:
    - Giá vượt đỉnh 20 ngày
    - Volume > 1.3x trung bình
    """
    if len(df) < 30:
        return False

    last = float(df['Close'].iloc[-1])
    prev_high = float(df['Close'].iloc[-20:-1].max())
    vol_ratio = calc_volume_ratio(df)

    return last > prev_high and vol_ratio > 1.3

def breakout_strong(df):
    """
    Điều kiện breakout MẠNH:
    - Giá vượt đỉnh 20 ngày
    - Volume > 1.5x trung bình
    - Spread < 5%
    """
    if len(df) < 30:
        return False

    last = float(df['Close'].iloc[-1])
    prev_high = float(df['Close'].iloc[-20:-1].max())
    vol_ratio = calc_volume_ratio(df)
    high = float(df['High'].iloc[-1])
    low = float(df['Low'].iloc[-1])

    spread = (high - low) / last * 100 if last != 0 else 100

    return last > prev_high and vol_ratio > 1.5 and spread < 5

# =========================
# 📊 BACKTEST
# =========================
def quick_backtest(df):
    """Backtest nhanh để tính xác suất thắng"""
    wins, total = 0, 0

    if len(df) < 50:
        return None

    for i in range(30, len(df) - 5):
        sub = df.iloc[:i]
        if len(sub) < 30:
            continue

        last = float(sub['Close'].iloc[-1])
        prev_high = float(sub['Close'].iloc[-20:-1].max())
        vol_now = float(sub['Volume'].iloc[-1])
        vol_avg = float(sub['Volume'].iloc[-20:].mean())

        if last > prev_high * 0.97 and vol_now > vol_avg * 1.2:
            total += 1
            future = float(df['Close'].iloc[i+1:i+6].max())
            if future > last * 1.03:
                wins += 1

    if total == 0:
        return None
    return round((wins / total) * 100, 1)

# =========================
# 🎨 UI & DISCORD
# =========================
def build_bar(prob):
    """Tạo thanh tiến trình"""
    if prob is None:
        return "⬜" * 10
    bars = int(prob / 10)
    return "🟩" * bars + "⬜" * (10 - bars)

def get_strength_icon(strength):
    """Lấy icon cho độ mạnh tín hiệu"""
    if strength == "MẠNH":
        return "⚡⚡⚡"
    elif strength == "TRUNG BÌNH":
        return "⚡⚡"
    else:
        return "⚡"

def send_discord_report(results):
    """Gửi báo cáo đầy đủ qua Discord"""
    trade_list = results['trade']
    watch_list = results['watch']
    all_signals = results['all_signals']

    # Chọn màu sắc
    if trade_list:
        best_prob = max([x['prob'] for x in trade_list if x['prob']], default=0)
        if best_prob >= 70:
            color = 3066993  # Xanh lá
        elif best_prob >= 50:
            color = 16776960  # Vàng
        else:
            color = 16753920  # Cam
    else:
        color = 8421504  # Xám

    embed = {
        "title": "🚀 SMART MONEY SCANNER v55.0 - HOSE",
        "color": color,
        "fields": [],
        "footer": {"text": f"⏰ {now()} | {len(TICKERS)} mã HOSE đã scan"}
    }

    # 🏆 TOP 1 TRADE
    if trade_list:
        valid_trades = [t for t in trade_list if t['prob']]
        if valid_trades:
            best = sorted(valid_trades, key=lambda x: x['prob'], reverse=True)[0]
            prob_display = best['prob'] if best['prob'] else 0
            strength_icon = get_strength_icon(best['strength'])

            # Cảnh báo nếu xác suất thấp
            warning = "⚠️ XÁC SUẤT THẤP - CẨN TRỌNG!\n" if prob_display < 40 else ""

            embed["fields"].append({
                "name": f"🏆 TOP 1 - KÈO ĐẸP NHẤT {strength_icon}",
                "value": (
                    f"**{best['ticker']}**\n"
                    f"💰 Giá: {best['price']:,.0f}\n"
                    f"📊 Xác suất: {prob_display}%\n"
                    f"{build_bar(prob_display)}\n"
                    f"{warning}"
                    f"📈 Volume gấp: {best['vol_ratio']:.1f}x\n"
                    f"🎯 RSI: {best['rsi']:.0f}\n"
                    f"💪 Độ mạnh: {best['strength']}"
                ),
                "inline": False
            })

    # 💎 DANH SÁCH TRADE
    if trade_list:
        text = ""
        for x in trade_list[:5]:
            prob_display = x['prob'] if x['prob'] else 0
            if prob_display >= 70:
                icon = "🔥🔥🔥"
            elif prob_display >= 50:
                icon = "🔥🔥"
            elif prob_display >= 30:
                icon = "🔥"
            else:
                icon = "⚠️"
            text += f"{icon} **{x['ticker']}** | {x['price']:,.0f} | XS: {prob_display}% | Vol: {x['vol_ratio']:.1f}x\n"
        embed["fields"].append({"name": f"💎 TÍN HIỆU ({len(trade_list)})", "value": text, "inline": False})

    # ⚡ WATCHLIST
    if watch_list:
        text = ""
        for w in watch_list[:5]:
            text += f"• **{w['ticker']}** | {w['price']:,.0f} | Cách đỉnh: {w['pct_to_high']:.1f}% | RSI: {w['rsi']:.0f}\n"
        embed["fields"].append({"name": f"⚡ WATCHLIST ({len(watch_list)})", "value": text, "inline": False})

    # 📊 TỔNG QUAN
    total_signals = len(trade_list) + len(watch_list)
    hit_rate = round(len(trade_list) / len(TICKERS) * 100, 1) if TICKERS else 0

    summary = f"✅ Đã scan {len(TICKERS)} mã HOSE\n"
    summary += f"🔍 Tín hiệu mua: {len(trade_list)}\n"
    summary += f"👀 Theo dõi: {len(watch_list)}\n"
    summary += f"📈 Tỷ lệ tín hiệu: {hit_rate}%\n"

    if not trade_list and not watch_list:
        summary += "\n⚠️ **Không có tín hiệu nào phù hợp**\n"
        summary += "💡 Thị trường đang đi ngang hoặc giảm"
    elif len(trade_list) > 10:
        summary += "\n🔥 **THỊ TRƯỜNG SỐNG ĐỘNG!** Nhiều tín hiệu breakout"

    embed["fields"].append({"name": "📊 TỔNG QUAN", "value": summary, "inline": False})

    # 📋 DANH SÁCH TOP 10 MÃ GẦN BREAKOUT NHẤT
    if all_signals:
        # Lọc các mã gần đỉnh nhất (cách đỉnh < 5%)
        near_signals = [s for s in all_signals if s['pct_to_high'] > -5 and s['price'] > 0]
        near_signals.sort(key=lambda x: x['pct_to_high'], reverse=True)

        if near_signals:
            text = ""
            for s in near_signals[:10]:
                if s['is_trade']:
                    icon = "🟢"
                elif s['is_watch']:
                    icon = "🟡"
                else:
                    icon = "⚪"
                text += f"{icon} {s['ticker']} | {s['price']:,.0f} | Cách đỉnh: {s['pct_to_high']:.1f}%\n"
            embed["fields"].append({"name": "📋 TOP 10 GẦN BREAKOUT", "value": text, "inline": False})

    # Gửi webhook
    try:
        response = requests.post(SERVER, json={"embeds": [embed]})
        logging.info(f"Đã gửi Discord: {response.status_code}")
        return response.status_code == 204
    except Exception as e:
        logging.error(f"Lỗi gửi Discord: {e}")
        return False

# =========================
# 🚀 MAIN SCANNER
# =========================
def run():
    logging.info(f"🚀 BẮT ĐẦU SCAN {len(TICKERS)} MÃ HOSE...")
    print(f"\n{'='*60}")
    print(f"🚀 SMART MONEY SCANNER v55.0 - HOSE")
    print(f"📊 Đang scan {len(TICKERS)} mã cổ phiếu...")
    print(f"{'='*60}\n")

    trade_list = []
    watch_list = []
    all_signals = []

    start_time = time.time()

    for i, s in enumerate(TICKERS, 1):
        print(f"[{i}/{len(TICKERS)}] Đang scan: {s}...", end=" ")

        df = safe_download(f"{s}.VN")

        if df is None:
            print("❌ Không có dữ liệu")
            all_signals.append({
                'ticker': s,
                'price': 0,
                'pct_to_high': 0,
                'is_trade': False,
                'is_watch': False
            })
            continue

        # Tính toán chỉ báo
        rsi_series = calc_rsi(df)
        current_price = float(df['Close'].iloc[-1])
        prev_high = float(df['Close'].iloc[-20:-1].max())
        pct_to_high = (current_price / prev_high - 1) * 100 if prev_high != 0 else 0
        vol_ratio = calc_volume_ratio(df)
        current_rsi = float(rsi_series.iloc[-1])

        # Kiểm tra các mức breakout
        is_soft = breakout_soft(df)
        is_medium = breakout_medium(df)
        is_strong = breakout_strong(df)

        # Xác định độ mạnh
        if is_strong:
            strength = "MẠNH"
        elif is_medium:
            strength = "TRUNG BÌNH"
        elif is_soft:
            strength = "NHẸ"
        else:
            strength = None

        # Phân loại
        signal_info = {
            'ticker': s,
            'price': current_price,
            'pct_to_high': pct_to_high,
            'vol_ratio': vol_ratio,
            'rsi': current_rsi,
            'is_trade': False,
            'is_watch': False
        }

        # Nếu có tín hiệu
        if strength:
            prob = quick_backtest(df)

            trade_data = {
                "ticker": s,
                "price": current_price,
                "prob": prob,
                "vol_ratio": vol_ratio,
                "rsi": current_rsi,
                "strength": strength
            }
            trade_list.append(trade_data)
            signal_info['is_trade'] = True

            # In ra với màu sắc (dùng emoji thay vì màu)
            strength_emoji = "⚡⚡⚡" if strength == "MẠNH" else ("⚡⚡" if strength == "TRUNG BÌNH" else "⚡")
            prob_display = prob if prob else 0
            print(f"✅ TÍN HIỆU! {strength_emoji} Giá: {current_price:,.0f} | XS: {prob_display}% | Vol: {vol_ratio:.1f}x | RSI: {current_rsi:.0f}")

        # Gần breakout (cách đỉnh < 5%)
        elif pct_to_high > -5 and vol_ratio > 1.0:
            watch_list.append({
                'ticker': s,
                'price': current_price,
                'pct_to_high': pct_to_high,
                'rsi': current_rsi
            })
            signal_info['is_watch'] = True
            print(f"👀 Theo dõi - cách đỉnh {pct_to_high:.1f}% | RSI: {current_rsi:.0f}")

        else:
            print(f"⚪ Không có tín hiệu | Cách đỉnh: {pct_to_high:.1f}%")

        all_signals.append(signal_info)
        time.sleep(0.3)  # Delay tránh rate limit

    # Sắp xếp kết quả
    trade_list.sort(key=lambda x: x['prob'] if x['prob'] else 0, reverse=True)
    watch_list.sort(key=lambda x: x['pct_to_high'], reverse=True)

    # Thời gian chạy
    elapsed_time = time.time() - start_time
    logging.info(f"Thời gian scan: {elapsed_time:.1f} giây")

    # Gửi báo cáo
    result = {
        'trade': trade_list,
        'watch': watch_list,
        'all_signals': all_signals
    }

    print(f"\n{'='*60}")
    print(f"📊 KẾT QUẢ SCAN:")
    print(f"  💎 Trade: {len(trade_list)}")
    print(f"  👀 Watchlist: {len(watch_list)}")
    print(f"  ⏱️ Thời gian: {elapsed_time:.1f} giây")
    print(f"{'='*60}\n")

    print("📤 Đang gửi báo cáo qua Discord...")
    success = send_discord_report(result)

    if success:
        logging.info(f"✅ HOÀN THÀNH! Tìm thấy {len(trade_list)} tín hiệu, {len(watch_list)} mã theo dõi")
        print("✅ Đã gửi báo cáo thành công!")
    else:
        logging.error("❌ Gửi Discord thất bại!")
        print("❌ Gửi Discord thất bại! Kiểm tra lại webhook URL.")

    return trade_list, watch_list

# =========================
# 🏁 CHẠY
# =========================
if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════╗
    ║   🚀 SMART MONEY SCANNER v55.0        ║
    ║   📊 HOSE STOCK BREAKOUT SCANNER      ║
    ║   ⏰ Chạy lúc: {}       ║
    ╚═══════════════════════════════════════╝
    """.format(now()))

    trade, watch = run()
