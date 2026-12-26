#!/usr/bin/env python3
"""
Recupera do Internet Archive as fotografias da galeria que não vieram no arquivo.

Correr a partir da raiz do site:

    python3 ferramentas/recuperar-fotos.py            # descarrega o que existir
    python3 ferramentas/recuperar-fotos.py --aplicar  # e substitui os marcadores
                                                      # "Fotografia não recuperada"

Precisa de ligação à Internet. Não altera nada se não encontrar as imagens.
"""
import argparse, os, re, sys, time, urllib.request, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEM = "http://pedramija.com/wp-content/gallery/a-quinta/"
DESTINO = os.path.join(RAIZ, "wp-content", "gallery", "a-quinta")

# Visíveis nas galerias actuais, marcadas como "Fotografia não recuperada":
EM_FALTA_VISIVEIS = ["1.jpg", "4.jpg"]
# Segunda página da galeria, que não chegou a ser reconstruída:
EM_FALTA_PAGINA2 = ([f"{n}.jpg" for n in range(15, 32)] +
                    ["DSC_1055.jpg", "DSC_1788.jpg", "20180818_211733.jpg"])

CARIMBOS = ["2019", "2018", "2017", "2016", "2015"]
UA = {"User-Agent": "Mozilla/5.0 (recuperacao-pedramija)"}


def tentar(url, destino):
    """Descarrega url para destino. Devolve True se gravou um ficheiro novo."""
    if os.path.exists(destino) and os.path.getsize(destino) > 0:
        return False
    for carimbo in CARIMBOS:
        wb = f"https://web.archive.org/web/{carimbo}id_/{url}"
        try:
            req = urllib.request.Request(wb, headers=UA)
            with urllib.request.urlopen(req, timeout=45) as r:
                dados = r.read()
            if len(dados) < 1024 or not dados[:3] in (b"\xff\xd8\xff", b"\x89PN"):
                continue
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            with open(destino, "wb") as f:
                f.write(dados)
            return True
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
            pass
        time.sleep(1)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aplicar", action="store_true",
                    help="substitui os marcadores pelas fotografias descarregadas")
    ap.add_argument("--so-visiveis", action="store_true",
                    help="tenta apenas as duas fotografias em falta nas galerias actuais")
    args = ap.parse_args()

    lista = EM_FALTA_VISIVEIS if args.so_visiveis else EM_FALTA_VISIVEIS + EM_FALTA_PAGINA2
    obtidas = []
    for nome in lista:
        grande = tentar(ORIGEM + nome, os.path.join(DESTINO, nome))
        mini = tentar(ORIGEM + "thumbs/thumbs_" + nome,
                      os.path.join(DESTINO, "thumbs", "thumbs_" + nome))
        estado = "OK" if (grande or mini) else "--"
        if grande or mini:
            obtidas.append(nome)
        print(f"  {estado}  {nome}{'  (só miniatura)' if mini and not grande else ''}")

    print(f"\nRecuperadas {len(obtidas)} de {len(lista)} fotografias.")

    if args.aplicar and obtidas:
        n = aplicar(obtidas)
        print(f"Marcadores substituídos: {n}")
    elif args.aplicar:
        print("Nada a aplicar.")


def aplicar(obtidas):
    """Troca <span class="missing-photo"> pela fotografia, quando esta já existe."""
    alvo = re.compile(
        r'<a([^>]*?)data-title="([^"]*)"([^>]*?)class="ngg-fancybox"([^>]*?)>\s*'
        r'<span class="missing-photo">[^<]*</span>\s*</a>', re.S)
    total = 0
    for dp, _, fns in os.walk(RAIZ):
        for f in fns:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            h = open(p, encoding="utf-8").read()
            prof = os.path.relpath(p, RAIZ).count(os.sep)
            up = "../" * prof

            def troca(m):
                nonlocal total
                nome = m.group(2) + ".jpg"
                if nome not in obtidas:
                    return m.group(0)
                grande = os.path.join(DESTINO, nome)
                mini = os.path.join(DESTINO, "thumbs", "thumbs_" + nome)
                if not os.path.exists(mini):
                    return m.group(0)
                total += 1
                href = (f' href="{up}wp-content/gallery/a-quinta/{nome}"'
                        if os.path.exists(grande) else "")
                return (f'<a{m.group(1)}data-title="{m.group(2)}"{m.group(3)}'
                        f'class="ngg-fancybox"{m.group(4)}{href}>'
                        f'<img title="{m.group(2)}" alt="{m.group(2)}" '
                        f'src="{up}wp-content/gallery/a-quinta/thumbs/thumbs_{nome}" '
                        f'width="140" height="105" style="max-width:none;"></a>')

            novo = alvo.sub(troca, h)
            if novo != h:
                open(p, "w", encoding="utf-8").write(novo)
    return total


if __name__ == "__main__":
    sys.exit(main())
