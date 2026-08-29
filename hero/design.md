---
colors:
  background: "#FDFBF9"        # Parchment 50 — 羊皮紙底（頁面基底）
  surface: "#F4F3F1"           # Parchment 100 — 區塊分隔面
  card: "#FFFFFF"              # 卡片浮起層
  ink: "#4A4441"               # Dark Coffee — 主要文字／標題
  ink-secondary: "#6B5F5B"     # 次要文字
  ink-muted: "#8A827E"         # 輔助文字／註解
  accent: "#A1887F"            # Milk Tea 奶茶棕 — 強調／發光術語／CTA
  accent-deep: "#6F5A52"       # 深奶茶 — hover／重音
  accent-soft: "#EDE5E0"       # 極淡奶茶 — 高亮底
  line: "#D7CCC8"              # Parchment 200 — 細線／輪廓（用 40% 透明度）
  tertiary: "#B0BEC5"          # 藍灰 — 成功／通過狀態（如測試綠勾、驗證通過）
  danger: "#9F403D"            # 柔和玫瑰 — 危急／錯誤（拒答、遺漏警示）
typography:
  display: "Manrope, 'Noto Sans TC', sans-serif"     # 大字海報／章節標
  body: "Inter, 'Noto Sans TC', sans-serif"          # 正文／字幕／UI 標籤
  mono: "'JetBrains Mono', 'Noto Sans TC', monospace" # 終端／資料紀錄
  weight-display: 700
  weight-body: 400
  weight-emph: 600
rounded: "14px"                # 系統 UI 同款圓角，柔不甜
spacing: "spacious"            # 無印式大留白
motion: "calm"                 # 沉穩：入場短促克制、無彈跳、無粒子
---

# The Mindful Clinician — 影片主題

## Overview

繼承 cdss-training 前端設計系統「The Mindful Clinician」：以奶茶色調取代醫療軟體
慣用的科技藍，羊皮紙底、深咖啡墨字、大量留白。目標是 Nature 影片摘要的氣質 ——
冷靜、克制、證據先行。影片與真實系統錄屏同一色彩世界，銜接無縫。

## Colors

- 層次靠背景色差，不靠邊框（「無邊框」原則）：#FDFBF9 底 → #F4F3F1 面 →
  #FFFFFF 卡 → #EDE5E0 高亮。確需線條時用 #D7CCC8 at 40%。
- accent #A1887F 只給一件事：當下要觀眾看的那個詞／那個元素。
- 狀態色極少量使用：#B0BEC5（通過／成功）、#9F403D（拒答／警示），不喧賓。

## Typography

- 標題 Manrope（700），中文回退 Noto Sans TC；正文與字幕 Inter（400／600 強調）。
- 字幕：整句置底，深咖啡墨字、白/羊皮紙 90% 底條；術語關鍵詞以 accent 色 + 微光暈。
- 資料紀錄／終端畫面用 mono。

## Elevation

卡片用極淡陰影（大模糊低不透明度）製造「浮起」，不用描邊。錄屏畫面裝進圓角 14px
的卡片容器，外緣留羊皮紙底 margin，像標本置於襯紙上。

## Components

- 大字海報：Manrope 700，深咖啡墨字置中，accent 短底線做視覺錨。
- 術語註解小字：畫面角落 ink-muted 小字，一行白話，跟術語發光同步出現。
- 資料卡：白卡 + mono 數字 + ink-muted 標籤。
- 流程圖節點：白卡節點、accent 高亮當前站、線用 #D7CCC8。

## Do's and Don'ts

- Do：留白、靜止收尾、hard cut 與 crossfade、數字用真實實測值。
- Don't：行銷誇飾詞、卡通插圖與 emoji、粒子特效、彈跳緩動、科技藍、
  BGM 蓋過旁白、任何無資訊載荷的空鏡。
