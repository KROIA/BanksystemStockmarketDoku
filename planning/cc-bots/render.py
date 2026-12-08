# Draws the docs GIFs from the traces sim.py wrote: what trader.lua and grid.lua do, on a candlestick chart
# (user 2026-12-08: price movements in GIFs are always candlesticks, never a line).
# Usage: python render.py <out dir>   (after sim.py; writes trader-bot(-de).gif and grid-bot(-de).gif)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersampling
W, H = 800, 400
L, R, T, B = 56, 64, 54, 70  # plot margins
LO, HI = 70, 135           # price axis
BLUE, GREEN, RED, GRID, TXT = (37, 99, 235), (22, 163, 74), (220, 38, 38), (226, 232, 240), (30, 41, 59)
FONT = "C:/Windows/Fonts/segoeui.ttf"
FONTB = "C:/Windows/Fonts/segoeuib.ttf"

TEXT = {
    "en": {"trader": "Auto trader: buy below 90, hold, sell above 110",
           "grid": "Grid bot: buy orders every 5 below the price, sell one level higher",
           "buy_zone": "buy below 90", "sell_zone": "sell above 110",
           "holding": "Holding 1 diamond, waiting to sell", "waiting": "No diamonds, waiting to buy",
           "price": "Price", "open": "Open orders: {b} buy, {s} sell", "held": "Diamonds held: {n}",
           "profit": "Trades done: {n}", "legend_buy": "buy order", "legend_sell": "sell order"},
    "de": {"trader": "Auto-Trader: unter 90 kaufen, halten, über 110 verkaufen",
           "grid": "Grid-Bot: Kauforders alle 5 unter dem Preis, Verkauf eine Stufe höher",
           "buy_zone": "unter 90 kaufen", "sell_zone": "über 110 verkaufen",
           "holding": "Hält 1 Diamant, wartet auf Verkauf", "waiting": "Keine Diamanten, wartet auf Kauf",
           "price": "Preis", "open": "Offene Orders: {b} Kauf, {s} Verkauf", "held": "Diamanten im Bestand: {n}",
           "profit": "Ausgeführte Trades: {n}", "legend_buy": "Kauforder", "legend_sell": "Verkaufsorder"},
}

def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size * S)

def xy(t, p, tmax):
    x = L + (W - L - R) * t / tmax
    y = T + (H - T - B) * (HI - p) / (HI - LO)
    return x * S, y * S

def dashed(d, y, color, width=1):
    x = L * S
    while x < (W - R) * S:
        d.line([(x, y), (min(x + 8 * S, (W - R) * S), y)], fill=color, width=width * S)
        x += 14 * S

def axes(d, tx):
    for p in range(LO, HI + 1, 10):
        _, y = xy(0, p, 1)
        d.line([(L * S, y), ((W - R) * S, y)], fill=GRID, width=S)
        d.text(((L - 8) * S, y), str(p), font=font(12), fill=(100, 116, 139), anchor="rm")
    d.text(((L - 8) * S, (T - 16) * S), tx["price"], font=font(12), fill=(100, 116, 139), anchor="rm")

ORANGE = (234, 88, 12)
UP, DOWN = (22, 163, 74), (220, 38, 38)
C = 4  # price steps per candle

def marker(d, x, y, kind):
    # buys: blue triangle under the candle, sells: orange triangle above it
    r = 7 * S
    if kind == "buy":
        d.polygon([(x, y), (x - r, y + r * 1.7), (x + r, y + r * 1.7)], fill=BLUE, outline="white")
    else:
        d.polygon([(x, y), (x - r, y - r * 1.7), (x + r, y - r * 1.7)], fill=ORANGE, outline="white")

def candles(trace, k):
    out, prev = [], trace[0]["price"]
    for i in range(0, k + 1, C):
        ps = [s["price"] for s in trace[i:min(i + C, k + 1)]]
        o = prev
        out.append((o, max([o] + ps), min([o] + ps), ps[-1]))
        prev = ps[-1]
    return out

def frame(data, k, bot, tx):
    trace = data["trace"]
    n = len(trace)
    ncand = (n + C - 1) // C
    now = trace[k]
    im = Image.new("RGB", (W * S, H * S), "white")
    d = ImageDraw.Draw(im)
    d.text((L * S, 16 * S), tx[bot], font=font(17, True), fill=TXT)
    axes(d, tx)
    if bot == "trader":
        lines = [(90, BLUE, tx["buy_zone"]), (110, ORANGE, tx["sell_zone"])]
    else:
        lines = [(lvl, BLUE if side == "buy" else ORANGE, f"{tx['legend_' + side]} {lvl}") for side, lvl in now["orders"]]
    for level, color, label in lines:
        _, y = xy(0, level, 1)
        dashed(d, y, color, 2)
    cs = candles(trace, k)
    slot = (W - L - R) * S / ncand
    cx = lambda c: L * S + slot * (c + 0.5)
    for c, (o, h, lo, cl) in enumerate(cs):
        color = UP if cl >= o else DOWN
        x = cx(c)
        _, yh = xy(0, h, 1); _, yl = xy(0, lo, 1); _, yo = xy(0, o, 1); _, yc = xy(0, cl, 1)
        d.line([(x, yh), (x, yl)], fill=color, width=S)
        top, bot_ = min(yo, yc), max(yo, yc)
        d.rectangle([x - slot * 0.35, top, x + slot * 0.35, max(bot_, top + S)], fill=color)
    _, y = xy(0, now["price"], 1)
    d.text((cx(len(cs) - 1) + slot * 0.6, y), f"{now['price']:.1f}", font=font(12, True), fill=TXT, anchor="lm")
    done = [e for e in data["events"] if e["t"] <= now["t"]]
    step = data["step"]
    for e in done:
        i = min(n - 1, max(0, round(e["t"] / step) - 1))
        o, h, lo, cl = cs[i // C]
        _, yy = xy(0, lo if e["kind"] == "buy" else h, 1)
        marker(d, cx(i // C), yy + (3 * S if e["kind"] == "buy" else -3 * S), e["kind"])
    for level, color, label in lines:  # labels last, on white, so candles don't cover them
        _, y = xy(0, level, 1)
        box = d.textbbox(((L + 4) * S, y - 3 * S), label, font=font(11, True), anchor="lb")
        d.rectangle([box[0] - 2 * S, box[1] - S, box[2] + 2 * S, box[3] + S], fill="white")
        d.text(((L + 4) * S, y - 3 * S), label, font=font(11, True), fill=color, anchor="lb")
    # status line under the chart
    if bot == "trader":
        status, color = (tx["holding"], BLUE) if now["items"] else (tx["waiting"], (100, 116, 139))
    else:
        b = sum(1 for o in now["orders"] if o[0] == "buy")
        status = tx["open"].format(b=b, s=len(now["orders"]) - b) + "    " + tx["held"].format(n=now["items"])
        color = TXT
    status += "    " + tx["profit"].format(n=len(done))
    d.text((L * S, (H - 30) * S), status, font=font(14, True), fill=color, anchor="lm")
    return im.resize((W, H), Image.LANCZOS)

def gif(data, bot, lang, out):
    tx = TEXT[lang]
    n = len(data["trace"])
    ks = list(range(0, n, 2)) + [n - 1]
    frames = [frame(data, k, bot, tx).quantize(colors=64, method=Image.Quantize.MEDIANCUT) for k in ks]
    durations = [70] * (len(frames) - 1) + [3000]
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
    print(out, len(frames), "frames", os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    out = sys.argv[1]
    for bot in ("trader", "grid"):
        data = json.load(open(f"{bot}.json"))
        for lang in ("en", "de"):
            gif(data, bot, lang, os.path.join(out, f"{bot}-bot{'' if lang == 'en' else '-de'}.gif"))
