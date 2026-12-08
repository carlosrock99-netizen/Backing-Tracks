# 🎸 BackingTracks Studio

Aplicação desktop + web local em Python para baixar faixas, separar instrumentos com Inteligência Artificial (**Demucs MDX**) e ensaiar com um mixer multipista e cifra sincronizada.

## ✨ Funcionalidades
- **Separação de Stems com IA:** Divide qualquer faixa em 4 canais independentes (**Bateria**, **Baixo**, **Guitarra/Base** e **Voz**) rodando 100% localmente, otimizado para máquinas com 8 GB de RAM.
- **Extração Automática de Cifras:** Busca e salva a cifra da música automaticamente junto aos stems.
- **Mixer Web Multipista (`FastAPI` + `HTML/JS`):**
  - Controle individual de volume, **Mute** e **Solo** por instrumento.
  - Transposição de acordes em tempo real (`+1` / `-1` semitom).
  - Auto-scroll com velocidade ajustável e persistência por música (`config.json`).
- **Interface Desktop (`Tkinter`):** Monitoramento de progresso em tempo real (`yt-dlp` e `Demucs`) e launcher silencioso com um clique (`abrir_app.bat`).

## 🚀 Como rodar localmente
```bash
git clone https://github.com/carlosrock99-netizen/backingtracks-studio.git
cd backingtracks-studio
pip install -r requirements.txt
python app_mixer.py
```

## 🛠️ Stack
- **Python 3.12** (`Tkinter`, `FastAPI`, `Uvicorn`, `subprocess`)
- **IA / Áudio:** `Demucs`, `yt-dlp`, `FFmpeg`
- **Scraping:** `curl_cffi`, `BeautifulSoup4`
- **Frontend:** `HTML5`, `CSS3`, `JavaScript` (Vanilla)

---

> **Aviso Legal:** Este projeto é uma ferramenta open source desenvolvida exclusivamente para fins educacionais e de estudo musical individual. Nenhum arquivo de áudio ou material protegido por direitos autorais é distribuído neste repositório.
> 
