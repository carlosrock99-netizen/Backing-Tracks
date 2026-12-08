import os
import re
import time
import unicodedata
from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STEMS_DIR = os.path.join(BASE_DIR, "separated", "htdemucs")


def limpar_consulta(nome_pasta: str) -> str:
    sem_num = re.sub(r"^\d+\s*-\s*", "", nome_pasta).strip()
    sem_lixo = re.sub(r"\(.*?\)|\[.*?\]", "", sem_num)
    return re.sub(r"\s+", " ", sem_lixo).strip()


def slugify(texto: str) -> str:
    norm = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    norm = re.sub(r"[^a-zA-Z0-9\s-]", "", norm).lower().strip()
    return re.sub(r"[\s-]+", "-", norm)


def extrair_html(url: str) -> str:
    for perfil in ["chrome124", "safari17_0", "edge101"]:
        try:
            resp = cffi_requests.get(
                url,
                impersonate=perfil,
                timeout=12,
                headers={
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "pt-BR,pt;q=0.9",
                    "Referer": "https://www.google.com.br/"
                }
            )
            if resp.status_code == 200 and len(resp.text) > 1500:
                if "Just a moment..." not in resp.text and "cf-browser-verification" not in resp.text:
                    return resp.text
        except Exception:
            continue
    return ""


def parsear_cifra_de_html(html: str) -> str:
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    for seletor in [".cifra_cnt pre", "pre#cifra_cnt", ".cifra pre", "pre"]:
        pre = soup.select_one(seletor)
        if pre:
            texto = pre.get_text()
            if len(texto.strip()) > 60 and texto.count("\n") >= 5:
                return texto.strip()
    return ""


def testar_fontes_por_slug(artista: str, musica: str) -> str:
    urls = [
        f"https://www.cifraclub.com.br/{artista}/{musica}/imprimir.html",
        f"https://www.cifraclub.com.br/{artista}/{musica}/",
        f"https://www.cifras.com.br/cifra/{artista}/{musica}",
    ]
    for url in urls:
        html = extrair_html(url)
        cifra = parsear_cifra_de_html(html)
        if cifra:
            return cifra
    return ""


def extrair_cifra_cifraclub(termo_busca: str) -> str:
    if " - " in termo_busca:
        p1, p2 = [slugify(x) for x in termo_busca.split(" - ", 1)]
        for a, m in [(p2, p1), (p1, p2)]:
            cifra = testar_fontes_por_slug(a, m)
            if cifra:
                return cifra

    palavras = termo_busca.split()
    if len(palavras) >= 2:
        for tam_artista in [2, 3, 1, 4]:
            if tam_artista >= len(palavras):
                continue
            musica = slugify(" ".join(palavras[:-tam_artista]))
            artista = slugify(" ".join(palavras[-tam_artista:]))
            if musica and artista:
                cifra = testar_fontes_por_slug(artista, musica)
                if cifra:
                    return cifra
                cifra_inv = testar_fontes_por_slug(musica, artista)
                if cifra_inv:
                    return cifra_inv
    return ""


def main():
    if not os.path.exists(STEMS_DIR):
        print("Pasta separated\\htdemucs nao encontrada.")
        return

    pastas = sorted([
        d for d in os.listdir(STEMS_DIR)
        if os.path.isdir(os.path.join(STEMS_DIR, d))
    ])

    sucessos = 0
    for pasta in pastas:
        cifra_path = os.path.join(STEMS_DIR, pasta, "cifra.txt")
        if os.path.exists(cifra_path) and os.path.getsize(cifra_path) > 60:
            print(f"[OK] Ja possui cifra: {pasta}")
            sucessos += 1
            continue

        termo = limpar_consulta(pasta)
        print(f">>> Baixando cifra: {termo} ...")
        texto = extrair_cifra_cifraclub(termo)
        if texto:
            with open(cifra_path, "w", encoding="utf-8") as f:
                f.write(texto)
            print("    [SALVA] Cifra baixada com sucesso!")
            sucessos += 1
        else:
            print(f"    [AVISO] Nao encontrada para '{termo}'.")
        time.sleep(0.5)

    print(f"\nResumo: {sucessos}/{len(pastas)} musicas com cifra salva.")


if __name__ == "__main__":
    main()
          
