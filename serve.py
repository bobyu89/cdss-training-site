# 本機預覽用靜態伺服器。必須支援 HTTP Range（206），否則瀏覽器會判定影片
# 不可 seek（video.seekable 變成 [0,0]），滾動驅動就完全失效。
# 僅開放白名單靜態檔（index.html、site.js、assets/*），不暴露 .git/ 與專案原始碼。
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

app = FastAPI()


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.get("/")
@app.get("/index.html")
async def serve_index():
    return FileResponse(ROOT / "index.html", media_type="text/html; charset=utf-8")


@app.get("/site.js")
async def serve_script():
    js = ROOT / "site.js"
    if not js.is_file():
        raise HTTPException(404)
    return FileResponse(js, media_type="application/javascript; charset=utf-8")


app.mount("/assets", StaticFiles(directory=str(ASSETS)), name="assets")

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4179
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
