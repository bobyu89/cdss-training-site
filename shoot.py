# 以真實瀏覽器驗證 landing page：多個滾動位置截圖 + 抓取狀態
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "shots"
OUT.mkdir(exist_ok=True)
URL = "http://127.0.0.1:4179/index.html"

# (檔名, 捲動比例 p) — p 是英雄段進度，其餘為絕對像素
HERO_POINTS = [("h00", 0.00), ("h18", 0.18), ("h30", 0.30),
               ("h46", 0.46), ("h62", 0.62), ("h78", 0.78), ("h97", 0.97)]

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    logs = []
    pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
    pg.on("pageerror", lambda e: logs.append(f"pageerror: {e}"))
    pg.goto(URL, wait_until="load", timeout=60000)
    pg.wait_for_timeout(6000)   # 讓影格庫建立

    state = pg.evaluate("""() => {
        const v = document.getElementById('hv');
        const t = document.getElementById('track');
        return {duration: v.duration, 
                span: t.offsetHeight - innerHeight, docH: document.body.scrollHeight};
    }""")
    print("state:", json.dumps(state))

    span = state["span"]
    for name, p in HERO_POINTS:
        pg.evaluate(f"scrollTo(0, {int(span * p)})")
        pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"{name}.png"))

    # 英雄段之後的內容區
    for name, y in [("s1-problem", span + 200), ("s2-modes", span + 1250),
                    ("s3-trace", span + 2400), ("s4-term", span + 3100),
                    ("s5-demo", span + 3900), ("s6-kpi", span + 4800),
                    ("s7-theory", span + 5700), ("s8-footer", 99000)]:
        pg.evaluate(f"scrollTo(0, {y})")
        pg.wait_for_timeout(800)
        pg.screenshot(path=str(OUT / f"{name}.png"))

    print("errors:", [l for l in logs if "error" in l.lower()][:6])
    b.close()
print("done ->", OUT)
