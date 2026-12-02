# 以真實瀏覽器驗證 landing page：桌機與手機解析度截圖 + 檢查 seekable 與零 console/pageerror
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / "shots"
OUT.mkdir(exist_ok=True)
URL = "http://127.0.0.1:4179/index.html"

# (檔名, 捲動比例 p) — p 是英雄段進度，其餘為絕對像素
HERO_POINTS = [
    ("h00", 0.00), ("h18", 0.18), ("h30", 0.30),
    ("h46", 0.46), ("h62", 0.62), ("h78", 0.78), ("h97", 0.97),
]


def wait_settled(pg, min_ms: int = 1600):
    """等待影片 seek 與畫面渲染收斂，避免截圖拍到未解碼影格。"""
    pg.wait_for_timeout(min_ms)
    pg.evaluate("""() => new Promise((resolve) => {
        const v = document.getElementById('hv');
        if (!v || !v.seeking) { resolve(); return; }
        const done = () => { clearTimeout(t); resolve(); };
        const t = setTimeout(done, 1500);
        v.addEventListener('seeked', done, { once: true });
    })""")


def run() -> int:
    errors: list[str] = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        try:
            # 1) 桌機 1440×900
            pg = b.new_page(viewport={"width": 1440, "height": 900})
            pg.on("console", lambda m: errors.append(f"desktop console {m.type}: {m.text}") if m.type == "error" else None)
            pg.on("pageerror", lambda e: errors.append(f"desktop pageerror: {e}"))
            pg.goto(URL, wait_until="load", timeout=60000)
            wait_settled(pg, 2500)

            state = pg.evaluate("""() => {
                const v = document.getElementById('hv');
                const t = document.getElementById('track');
                const seekEnd = v && v.seekable && v.seekable.length ? v.seekable.end(v.seekable.length - 1) : 0;
                return { duration: v.duration, seekEnd, span: t.offsetHeight - innerHeight, docH: document.body.scrollHeight };
            }""")
            print("desktop state:", json.dumps(state))
            if not state["seekEnd"] or state["seekEnd"] <= 0:
                errors.append("desktop video is not seekable (missing HTTP 206 Range?)")

            span = state["span"]
            for name, p in HERO_POINTS:
                pg.evaluate(f"scrollTo(0, {int(span * p)})")
                wait_settled(pg, 1600)
                pg.screenshot(path=str(OUT / f"{name}.png"))

            t_end = pg.evaluate("() => document.getElementById('hv').currentTime")
            if t_end <= 0.1:
                errors.append(f"desktop video currentTime did not advance (got {t_end})")

            for name, y in [
                ("s1-problem", span + 200), ("s2-modes", span + 1250),
                ("s3-trace", span + 2400), ("s4-term", span + 3100),
                ("s5-demo", span + 3900), ("s6-kpi", span + 4800),
                ("s7-theory", span + 5700), ("s8-footer", 99000),
            ]:
                pg.evaluate(f"scrollTo(0, {y})")
                pg.wait_for_timeout(800)
                pg.screenshot(path=str(OUT / f"{name}.png"))
            pg.close()

            # 2) 手機 390×844（含選單開關）
            mpg = b.new_page(viewport={"width": 390, "height": 844})
            mpg.on("console", lambda m: errors.append(f"mobile console {m.type}: {m.text}") if m.type == "error" else None)
            mpg.on("pageerror", lambda e: errors.append(f"mobile pageerror: {e}"))
            mpg.goto(URL, wait_until="load", timeout=60000)
            wait_settled(mpg, 2000)
            mpg.screenshot(path=str(OUT / "mobile-top.png"))
            mpg.click("#burger")
            mpg.wait_for_timeout(500)
            mpg.screenshot(path=str(OUT / "mobile-menu.png"))
            mpg.click("#menuClose")
            mpg.wait_for_timeout(400)
            mpg.close()
        finally:
            b.close()

    if errors:
        print("FAILED:", json.dumps(errors, ensure_ascii=False), file=sys.stderr)
        return 1
    print("done ->", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(run())
