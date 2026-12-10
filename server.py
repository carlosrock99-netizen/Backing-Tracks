import os
import json
from fastapi import FastAPI, Body
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STEMS_DIR = os.path.join(BASE_DIR, "separated", "htdemucs")
REPERTORIOS_FILE = os.path.join(BASE_DIR, "repertorios.json")
os.makedirs(STEMS_DIR, exist_ok=True)

app.mount("/stems", StaticFiles(directory=STEMS_DIR), name="stems")


@app.get("/")
def index():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))


@app.get("/api/musicas")
def listar_musicas():
    if not os.path.exists(STEMS_DIR):
        return []
    pastas = [
        d for d in sorted(os.listdir(STEMS_DIR))
        if os.path.isdir(os.path.join(STEMS_DIR, d))
        and os.path.exists(os.path.join(STEMS_DIR, d, "drums.mp3"))
    ]
    return pastas


@app.get("/api/cifra/{musica}")
def obter_cifra(musica: str):
    caminho = os.path.join(STEMS_DIR, musica, "cifra.txt")
    if os.path.exists(caminho):
        with open(caminho, "r", encoding="utf-8") as f:
            return {"cifra": f.read()}
    return {"cifra": ""}


@app.post("/api/cifra/{musica}")
def salvar_cifra(musica: str, payload: dict = Body(...)):
    pasta = os.path.join(STEMS_DIR, musica)
    if not os.path.isdir(pasta):
        return JSONResponse(status_code=404, content={"erro": "Musica nao encontrada"})
    caminho = os.path.join(pasta, "cifra.txt")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(payload.get("cifra", ""))
    return {"ok": True}


@app.get("/api/config/{musica}")
def obter_config(musica: str):
    caminho = os.path.join(STEMS_DIR, musica, "config.json")
    if os.path.exists(caminho):
        with open(caminho, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"scrollSpeed": 28}


@app.post("/api/config/{musica}")
def salvar_config(musica: str, payload: dict = Body(...)):
    pasta = os.path.join(STEMS_DIR, musica)
    if not os.path.isdir(pasta):
        return JSONResponse(status_code=404, content={"erro": "Musica nao encontrada"})
    caminho = os.path.join(pasta, "config.json")
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    return {"ok": True}


@app.get("/api/repertorios")
def listar_repertorios():
    if os.path.exists(REPERTORIOS_FILE):
        with open(REPERTORIOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


@app.post("/api/repertorios")
def salvar_repertorios(payload: dict = Body(...)):
    with open(REPERTORIOS_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return {"ok": True}
