# 🎸 BackingTracks Studio

Plataforma desktop + web local em Python para baixar faixas, separar instrumentos com Inteligência Artificial (**Demucs MDX**) e organizar ensaios com mixer multipista, gestão de repertórios e cifra sincronizada.

## ✨ Funcionalidades
- **Instalação Zero-Config (1 Clique):** Ao dar duplo clique em `abrir_app.bat`, a aplicação cria automaticamente o ambiente isolado (`.venv`), baixa todas as dependências (incluindo FFmpeg) e inicia o sistema.
- **Separação de Stems com IA:** Divide qualquer faixa em 4 canais independentes (**Bateria**, **Baixo**, **Guitarra/Base** e **Voz**) rodando 100% localmente, otimizado para máquinas com 8 GB de RAM.
- **Gestão de Repertórios & Setlists:** Organize uma biblioteca ampla de músicas em múltiplos repertórios personalizados (ex.: *Show Acústico*, *Rock Nacional*, *Ensaio*) por meio de um modal de seleção múltipla com busca instantânea, sem duplicar arquivos de áudio no disco.
- **Extração Automática de Cifras:** Busca e salva a cifra da música automaticamente junto aos stems.
- **Mixer Web Multipista (`FastAPI` + `HTML/JS`):**
  - Controle individual de volume, **Mute** e **Solo** por instrumento.
  - Transposição de acordes em tempo real (`+1` / `-1` semitom).
  - Auto-scroll com velocidade calibrável e salva individualmente por música (`config.json`).

## 🚀 Como usar (Windows)

1. Baixe o projeto clicando em **Code > Download ZIP** (ou clone o repositório) e extraia a pasta.
2. Dê duplo clique em **`abrir_app.bat`**.
3. Na primeira execução, o launcher configura tudo automaticamente e abre o **BackingTracks Studio** pronto para uso. *(Requisito único: Python 3.10+ instalado no Windows).*

## 🛠️ Stack
- **Python 3.12** (`Tkinter`, `FastAPI`, `Uvicorn`, `subprocess`)
- **IA / Áudio:** `Demucs`, `yt-dlp`, `FFmpeg`
- **Scraping:** `curl_cffi`, `BeautifulSoup4`
- **Frontend:** `HTML5`, `CSS3`, `JavaScript` (Vanilla)

---

> **Aviso Legal:** Este projeto é uma ferramenta open source desenvolvida exclusivamente para fins educacionais e de estudo musical individual. Nenhum arquivo de áudio ou material protegido por direitos autorais é distribuído neste repositório.
