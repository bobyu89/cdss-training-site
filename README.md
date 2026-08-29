# cdss-training Landing Page

滾動驅動影片的單頁形象站。設計語言沿用系統前端的「The Mindful Clinician」奶茶色系。

## 檔案

```
index.html        整站（HTML + CSS + JS 內嵌，無建置步驟）
serve.py          本機預覽伺服器（FastAPI StaticFiles，支援 Range）
assets/hero.mp4   英雄影片・12s・1600×900・全關鍵影格・3.6 MB
assets/demo.mp4   系統實錄・2:58・22 MB
hero/             英雄影片的 HyperFrames 原始碼（要改動畫就改這裡再重渲）
shoot.py          Playwright 驗收腳本（多解析度截圖）
```

## 本機預覽

```bash
python serve.py 4179     # → http://127.0.0.1:4179
```

## ⚠ 部署必要條件：伺服器必須支援 HTTP Range

滾動驅動靠 `video.currentTime` 逐格 seek。**伺服器若不回應 `206 Partial Content`，
瀏覽器會把影片標記為不可 seek（`video.seekable` 變成 `[0,0]`），整個效果直接失效、
畫面停在第一格。**

- ✅ FastAPI `StaticFiles`、nginx、Apache、Cloudflare Pages、GitHub Pages、Zeabur — 原生支援
- ❌ Python `http.server`、部分極簡靜態伺服器 — 不支援，開發時會踩到
- ❌ 用 `file://` 直接開檔 — 同樣不行

驗證方式：

```bash
curl -s -D - -o /dev/null -r 100-200 http://<host>/assets/hero.mp4 | head -1
# 必須看到 206 Partial Content
```

## 掛進 cdss-training 後端

`src/api/main.py` 已用 `StaticFiles` 出靜態檔，把本目錄複製到 repo 的 `static/landing/`
即可由後端直接服務（Range 由 StaticFiles 處理）：

```python
app.mount("/landing", StaticFiles(directory="static/landing", html=True), name="landing")
```

## 技術選擇說明

參考範例用 WebCodecs + mp4box 預解碼成 WebP 影格庫。本站**刻意不採用**：

- 該做法是為了「長片、高位元率空拍素材」而生 —— 逐格 `currentTime` seek 在那種素材上會卡
- 本站英雄影片只有 12 秒、3.6 MB，且以 `-g 1`（每格都是關鍵影格）編碼，
  seek 成本近乎零，原生做法就已經順
- 省下的代價：不必先下載整支 mp4 成 ArrayBuffer、不必解碼 360 格再編成 WebP
  （中階手機要十幾二十秒，弱裝置可能永遠跑不完）、不依賴 CDN 上的 mp4box ESM

保留的部分是**LERP 平滑**（`LERP_TAU = 8`）—— 少了它，滾動事件的離散性會讓畫面一格一格跳。

## 重新產生英雄影片

```bash
cd hero
npx hyperframes check          # 版面與對比驗證
npx hyperframes render         # → hero/renders/*.mp4
# 再轉成全關鍵影格：
ffmpeg -i hero/renders/<新檔>.mp4 -vf scale=1600:900 -c:v libx264 -g 1 \
       -crf 27 -pix_fmt yuv420p -preset slow -movflags +faststart -an assets/hero.mp4
```

`-g 1` 是關鍵，不能省。

## 驗收

```bash
python shoot.py    # 桌機 1440×900 + 手機 390×844 截圖到 shots/
```

注意：腳本裡每次滾動後的等待時間若太短（< ~1.5s），大跨距 seek 可能還沒解完，
截圖會拍到未解碼的綠屏 —— 那是測試假象，不是頁面問題（真實滾動是連續小增量）。
