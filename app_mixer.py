import os
import re
import sys
import time
import shutil
import threading
import subprocess
import urllib.request
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

from buscar_cifras import extrair_cifra_cifraclub, limpar_consulta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAIS_DIR = os.path.join(BASE_DIR, "originais")
STEMS_DIR = os.path.join(BASE_DIR, "separated", "htdemucs")
TEMP_MDX_DIR = os.path.join(BASE_DIR, "separated", "mdx_extra")

os.makedirs(ORIGINAIS_DIR, exist_ok=True)
os.makedirs(STEMS_DIR, exist_ok=True)

try:
    import imageio_ffmpeg
    _ffmpeg_dir = os.path.dirname(imageio_ffmpeg.get_ffmpeg_exe())
    os.environ["PATH"] = _ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
except Exception:
    pass


def sanitizar_nome(nome: str) -> str:
    limpo = re.sub(r'[\\/*?:"<>|]', "", nome).strip()
    return re.sub(r"\s+", " ", limpo)


class BackingTracksApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("BackingTracks Studio")
        self.root.geometry("680x520")
        self.root.configure(bg="#12161f")
        self.root.resizable(False, False)

        self.server_proc = None
        self.processando = False

        self._montar_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.ao_fechar)

    def _montar_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TProgressbar", troughcolor="#1e2433", background="#00e599", thickness=14)

        frame = tk.Frame(self.root, bg="#12161f", padx=20, pady=16)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame, text="🎸 BackingTracks Studio",
            font=("Segoe UI", 16, "bold"), fg="#00e599", bg="#12161f"
        ).pack(anchor="w")

        tk.Label(
            frame, text="Cole o link do YouTube para baixar, separar instrumentos e extrair a cifra:",
            font=("Segoe UI", 10), fg="#9aa8c7", bg="#12161f"
        ).pack(anchor="w", pady=(2, 10))

        url_row = tk.Frame(frame, bg="#12161f")
        url_row.pack(fill="x", pady=(0, 8))

        self.entry_url = tk.Entry(
            url_row, font=("Segoe UI", 10), bg="#1c2230", fg="#ffffff",
            insertbackground="#ffffff", relief="flat", bd=6
        )
        self.entry_url.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.btn_buscar = tk.Button(
            url_row, text="Verificar Vídeo", font=("Segoe UI", 9, "bold"),
            bg="#263044", fg="#ffffff", activebackground="#33405c",
            relief="flat", padx=12, pady=6, cursor="hand2",
            command=self.verificar_video
        )
        self.btn_buscar.pack(side="right")

        tk.Label(
            frame, text="Nome no Setlist (dica: 'Nome da Música - Artista' facilita achar a cifra):",
            font=("Segoe UI", 9), fg="#9aa8c7", bg="#12161f"
        ).pack(anchor="w", pady=(4, 2))

        self.entry_nome = tk.Entry(
            frame, font=("Segoe UI", 10), bg="#1c2230", fg="#ffffff",
            insertbackground="#ffffff", relief="flat", bd=6
        )
        self.entry_nome.pack(fill="x", pady=(0, 12))

        btns_row = tk.Frame(frame, bg="#12161f")
        btns_row.pack(fill="x", pady=(0, 12))

        self.btn_confirmar = tk.Button(
            btns_row, text="Confirmar e Separar Instrumentos",
            font=("Segoe UI", 10, "bold"), bg="#00e599", fg="#000000",
            activebackground="#00c482", relief="flat", padx=14, pady=8,
            cursor="hand2", command=self.iniciar_processamento
        )
        self.btn_confirmar.pack(side="left")

        self.btn_mixer = tk.Button(
            btns_row, text="Abrir Mixer / Tocar Músicas",
            font=("Segoe UI", 10, "bold"), bg="#3b82f6", fg="#ffffff",
            activebackground="#2563eb", relief="flat", padx=14, pady=8,
            cursor="hand2", command=self.abrir_mixer
        )
        self.btn_mixer.pack(side="right")

        status_row = tk.Frame(frame, bg="#12161f")
        status_row.pack(fill="x", pady=(0, 4))

        self.lbl_status = tk.Label(
            status_row, text="Pronto.", font=("Segoe UI", 9, "bold"),
            fg="#ffbe3b", bg="#12161f"
        )
        self.lbl_status.pack(side="left")

        self.progress = ttk.Progressbar(frame, mode="indeterminate")
        self.progress.pack(fill="x", pady=(0, 10))

        self.txt_log = scrolledtext.ScrolledText(
            frame, height=13, font=("Consolas", 9),
            bg="#0c0f15", fg="#d1d8e0", relief="flat", bd=6
        )
        self.txt_log.pack(fill="both", expand=True)

    def log(self, msg: str):
        def _append():
            self.txt_log.insert(tk.END, msg + "\n")
            self.txt_log.see(tk.END)
        self.root.after(0, _append)

    def set_estado(self, texto: str):
        self.root.after(0, lambda: self.lbl_status.configure(text=texto))

    def verificar_video(self):
        url = self.entry_url.get().strip()
        if not url:
            messagebox.showwarning("Aviso", "Cole um link do YouTube primeiro.")
            return

        self.btn_buscar.configure(state="disabled")
        self.set_estado("Buscando informações do vídeo...")
        self.log(f"\n>>> Verificando link: {url}")

        def _worker():
            py_exe = sys.executable.replace("pythonw.exe", "python.exe")
            no_win = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            try:
                res = subprocess.run(
                    [py_exe, "-m", "yt_dlp", "--print", "%(title)s|%(duration_string)s", "--no-playlist", url],
                    capture_output=True, text=True, timeout=25, creationflags=no_win
                )
                if res.returncode == 0 and res.stdout.strip():
                    partes = res.stdout.strip().splitlines()[0].split("|")
                    titulo = sanitizar_nome(partes[0])
                    duracao = partes[1] if len(partes) > 1 else "?"
                    self.root.after(0, lambda: (
                        self.entry_nome.delete(0, tk.END),
                        self.entry_nome.insert(0, titulo)
                    ))
                    self.log(f"[OK] Vídeo encontrado: {titulo} ({duracao})")
                    self.set_estado("Vídeo pronto para confirmar.")
                else:
                    self.log("[ERRO] Não foi possível ler o vídeo.")
                    self.set_estado("Erro ao verificar link.")
            except Exception as e:
                self.log(f"[ERRO] {e}")
                self.set_estado("Erro ao verificar link.")
            finally:
                self.root.after(0, lambda: self.btn_buscar.configure(state="normal"))

        threading.Thread(target=_worker, daemon=True).start()

    def iniciar_processamento(self):
        if self.processando:
            return
        url = self.entry_url.get().strip()
        nome_final = sanitizar_nome(self.entry_nome.get())

        if not url or not nome_final:
            messagebox.showwarning("Aviso", "Preencha o link do YouTube e o nome da música.")
            return

        self.processando = True
        self.btn_buscar.configure(state="disabled")
        self.btn_confirmar.configure(state="disabled")
        self.progress.start(12)

        threading.Thread(target=self._worker_processar, args=(url, nome_final), daemon=True).start()

    def _executar_com_progresso(self, cmd, env, prefixo_status):
        no_win = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        proc = subprocess.Popen(
            cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=no_win
        )

        buffer = bytearray()
        ultimas_linhas = []

        while True:
            byte = proc.stdout.read(1)
            if not byte:
                break
            if byte in (b"\r", b"\n"):
                linha = buffer.decode("utf-8", errors="ignore").strip()
                buffer.clear()
                if not linha:
                    continue
                ultimas_linhas.append(linha)
                if len(ultimas_linhas) > 12:
                    ultimas_linhas.pop(0)

                m_pct = re.search(r"(\d{1,3}(?:\.\d+)?%)", linha)
                if m_pct:
                    self.set_estado(f"{prefixo_status} ({m_pct.group(1)})")
                elif "[download]" in linha or "Separating" in linha or "Selected model" in linha:
                    self.log(f"  {linha[:95]}")
            else:
                buffer.extend(byte)

        proc.wait()
        if proc.returncode != 0:
            raise subprocess.CalledProcessError(proc.returncode, cmd, stderr="\n".join(ultimas_linhas[-5:]))

    def _worker_processar(self, url: str, nome_final: str):
        mp3_path = os.path.join(ORIGINAIS_DIR, f"{nome_final}.mp3")
        destino_stems = os.path.join(STEMS_DIR, nome_final)
        origem_mdx = os.path.join(TEMP_MDX_DIR, nome_final)

        env = os.environ.copy()
        env["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
        env["PYTHONUNBUFFERED"] = "1"

        py_exe = sys.executable.replace("pythonw.exe", "python.exe")

        try:
            self.set_estado("1/3 Baixando áudio...")
            self.log(f"\n>>> Baixando: {nome_final}...")
            if os.path.exists(mp3_path):
                os.remove(mp3_path)

            self._executar_com_progresso([
                py_exe, "-m", "yt_dlp",
                "-x", "--audio-format", "mp3", "--audio-quality", "0",
                "--newline", "--no-playlist", "-o", mp3_path, url
            ], env, "1/3 Baixando áudio")

            self.log("[OK] Download concluído. Iniciando separação de faixas...")
            self.set_estado("2/3 Separando instrumentos (0%)...")
            self._executar_com_progresso([
                py_exe, "-m", "demucs",
                "-n", "mdx_extra", "--mp3",
                "--segment", "5", "-j", "1",
                "-o", os.path.join(BASE_DIR, "separated"),
                mp3_path
            ], env, "2/3 Separando instrumentos")

            if os.path.exists(origem_mdx):
                if os.path.exists(destino_stems):
                    shutil.rmtree(destino_stems)
                shutil.move(origem_mdx, destino_stems)

            self.set_estado("3/3 Buscando cifra...")
            self.log(">>> Buscando cifra automaticamente...")
            try:
                cifra_txt = extrair_cifra_cifraclub(limpar_consulta(nome_final))
                if cifra_txt and len(cifra_txt.strip()) > 30:
                    with open(os.path.join(destino_stems, "cifra.txt"), "w", encoding="utf-8") as f:
                        f.write(cifra_txt)
                    self.log("[OK] Cifra salva automaticamente!")
                else:
                    self.log("[AVISO] Cifra não encontrada (use o botão no Mixer para colar).")
            except Exception:
                self.log("[AVISO] Não foi possível buscar a cifra agora.")

            self.set_estado("Concluído!")
            self.log(f"[PRONTO] '{nome_final}' já está disponível no Mixer!")
            self.root.after(0, lambda: messagebox.showinfo(
                "Música Pronta!",
                f"'{nome_final}' foi adicionada ao seu setlist.\n\nClique em 'Abrir Mixer / Tocar Músicas' (ou dê F5) para tocar."
            ))

        except subprocess.CalledProcessError as e:
            self.set_estado("Erro no processamento")
            detalhe = (e.stderr or "").strip()
            self.log(f"[ERRO] Falha:\n{detalhe}")
            self.root.after(0, lambda: messagebox.showerror("Erro", f"Falha ao processar:\n{detalhe[:300]}"))
        finally:
            self.processando = False
            self.root.after(0, lambda: (
                self.progress.stop(),
                self.btn_buscar.configure(state="normal"),
                self.btn_confirmar.configure(state="normal")
            ))

    def abrir_mixer(self):
        if self.server_proc is None or self.server_proc.poll() is not None:
            self.log(">>> Iniciando servidor local do Mixer na porta 8085...")
            py_exe = sys.executable.replace("pythonw.exe", "python.exe")
            self.server_proc = subprocess.Popen(
                [py_exe, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port", "8085"],
                cwd=BASE_DIR,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            )

        def _aguardar_e_abrir():
            for _ in range(30):
                if self.server_proc.poll() is not None:
                    err = self.server_proc.stderr.read() if self.server_proc.stderr else ""
                    self.log(f"[ERRO SERVIDOR] {err.strip()}")
                    self.root.after(0, lambda: messagebox.showerror("Erro no Mixer", f"O servidor fechou sozinho:\n{err.strip()[:300]}"))
                    return
                try:
                    urllib.request.urlopen("http://127.0.0.1:8085", timeout=0.5)
                    self.root.after(0, lambda: webbrowser.open("http://127.0.0.1:8085"))
                    return
                except Exception:
                    time.sleep(0.3)
            self.log("[AVISO] Tempo esgotado aguardando porta 8085.")

        threading.Thread(target=_aguardar_e_abrir, daemon=True).start()

    def ao_fechar(self):
        if self.server_proc and self.server_proc.poll() is None:
            self.server_proc.terminate()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = BackingTracksApp(root)
    root.mainloop()
