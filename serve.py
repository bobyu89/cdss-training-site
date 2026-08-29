# 本機預覽用靜態伺服器。必須支援 HTTP Range（206），否則瀏覽器會判定影片
# 不可 seek（video.seekable 變成 [0,0]），滾動驅動就完全失效。
# 正式部署走 FastAPI StaticFiles / nginx，兩者原生支援 Range。
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import uvicorn

ROOT = Path(__file__).parent
app = FastAPI()
app.mount("/", StaticFiles(directory=str(ROOT), html=True), name="site")

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4179
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
