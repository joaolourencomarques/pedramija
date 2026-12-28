#!/usr/bin/env python3
"""
Acrescenta fotografias a uma das galerias do site.

    python3 ferramentas/adicionar-fotos.py quinta ~/fotos/*.jpg
    python3 ferramentas/adicionar-fotos.py casa /caminho/foto.jpg --todas

Galerias: "quinta" (A Quinta / The Farm / La Ferme)
          "casa"   (A Casa / The House / La Propriété)

O script redimensiona a fotografia, cria a miniatura e insere-a nas três
páginas da galeria (português, inglês e francês). As selecções de fotografias
da página inicial e das páginas "Galeria"/"Photos" ficam como estão; para lhes
acrescentar a fotografia também, usar --todas.

Precisa da biblioteca Pillow:  pip install Pillow
"""
import argparse, os, re, shutil, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GALERIAS = {"quinta": "a-quinta", "a-quinta": "a-quinta",
            "casa": "a-casa_1", "a-casa": "a-casa_1", "a-casa_1": "a-casa_1"}
LADO_MAX = 1024          # lado maior da imagem grande
MINIATURA = (140, 105)   # tamanho das miniaturas, como no resto do site
QUALIDADE = 85

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Falta a biblioteca Pillow.  Instala com:  pip install Pillow")


def nome_limpo(caminho, usados):
    base = os.path.splitext(os.path.basename(caminho))[0]
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9_-]+", "-", base).strip("-").lower() or "foto"
    nome, n = base, 2
    while nome in usados:
        nome, n = f"{base}-{n}", n + 1
    usados.add(nome)
    return nome


def preparar(origem, galeria, nome):
    """Grava a imagem grande e a miniatura. Devolve (largura, altura) da grande."""
    pasta = os.path.join(RAIZ, "wp-content", "gallery", galeria)
    os.makedirs(os.path.join(pasta, "thumbs"), exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(origem))
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    grande = im.copy()
    grande.thumbnail((LADO_MAX, LADO_MAX), Image.LANCZOS)
    grande.save(os.path.join(pasta, nome + ".jpg"), "JPEG",
                quality=QUALIDADE, optimize=True)
    ImageOps.fit(im, MINIATURA, Image.LANCZOS, centering=(0.5, 0.5)).save(
        os.path.join(pasta, "thumbs", "thumbs_" + nome + ".jpg"), "JPEG",
        quality=QUALIDADE, optimize=True)
    return grande.size


def paginas_da_galeria(galeria, todas):
    """Páginas que mostram esta galeria. Por omissão, só as que a mostram inteira."""
    achadas = []
    for dp, _, fns in os.walk(RAIZ):
        for f in fns:
            if f != "index.html":
                continue
            p = os.path.join(dp, f)
            h = open(p, encoding="utf-8", errors="replace").read()
            n = len(re.findall(r'href="[^"]*/gallery/%s/[^"]*"[^>]*class="ngg-fancybox"'
                               % re.escape(galeria), h))
            if n:
                achadas.append((p, n))
    if not achadas:
        return []
    maximo = max(n for _, n in achadas)
    return [p for p, n in achadas if todas or n == maximo]


def inserir(pagina, galeria, nome):
    h = open(pagina, encoding="utf-8").read()
    if f'/gallery/{galeria}/{nome}.jpg' in h:
        return False
    itens = list(re.finditer(r'class="ngg-fancybox" rel="([a-f0-9]+)"', h))
    if not itens:
        return False
    rel = itens[-1].group(1)
    ids = [int(x) for x in re.findall(r'data-image-id="(\d+)"', h)] or [0]
    caixas = [int(x) for x in re.findall(r'id="ngg-image-(\d+)"', h)] or [-1]
    prof = os.path.relpath(pagina, RAIZ).count(os.sep)
    up = "../" * prof
    bloco = (
        '\t\t\t<div id="ngg-image-%d" class="ngg-gallery-thumbnail-box">\n'
        '\t\t\t\t        <div class="ngg-gallery-thumbnail">\n'
        '            <a href="%swp-content/gallery/%s/%s.jpg" title="" '
        'data-image-id="%d" data-title="%s" data-description="" '
        'class="ngg-fancybox" rel="%s">\n'
        '                <img title="%s" alt="%s" '
        'src="%swp-content/gallery/%s/thumbs/thumbs_%s.jpg" '
        'width="%d" height="%d" style="max-width:none;">\n'
        '            </a>\n        </div>\n\t\t\t\t\t\t\t</div> \n'
        % (max(caixas) + 1, up, galeria, nome, max(ids) + 1, nome, rel,
           nome, nome, up, galeria, nome, MINIATURA[0], MINIATURA[1]))
    # inserir a seguir ao último item: </a> </div> (thumbnail) </div> (caixa)
    fim = h.rfind('class="ngg-fancybox"')
    fim = h.find("</a>", fim)
    fim = h.find("</div>", fim) + len("</div>")
    fim = h.find("</div>", fim) + len("</div>")
    open(pagina, "w", encoding="utf-8").write(h[:fim] + "\n" + bloco + h[fim:])
    return True


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("galeria", help="quinta ou casa")
    ap.add_argument("fotos", nargs="+")
    ap.add_argument("--todas", action="store_true",
                    help="acrescentar também às selecções da página inicial e das "
                         "páginas Galeria/Photos")
    a = ap.parse_args()

    galeria = GALERIAS.get(a.galeria.lower())
    if not galeria:
        sys.exit("Galeria desconhecida. Usa 'quinta' ou 'casa'.")
    paginas = paginas_da_galeria(galeria, a.todas)
    if not paginas:
        sys.exit("Não encontrei páginas com essa galeria. Corre o script a partir da raiz do site.")

    pasta = os.path.join(RAIZ, "wp-content", "gallery", galeria)
    usados = {os.path.splitext(f)[0] for f in os.listdir(pasta)
              if f.lower().endswith(".jpg")} if os.path.isdir(pasta) else set()

    total = 0
    for origem in a.fotos:
        if not os.path.isfile(origem):
            print("  !! não encontrei", origem); continue
        nome = nome_limpo(origem, usados)
        try:
            w, h = preparar(origem, galeria, nome)
        except Exception as e:
            print("  !! %s: %s" % (os.path.basename(origem), e)); continue
        feitas = sum(inserir(p, galeria, nome) for p in paginas)
        print("  OK  %s  ->  %s.jpg  (%dx%d, em %d páginas)"
              % (os.path.basename(origem), nome, w, h, feitas))
        total += 1

    print("\n%d fotografia(s) acrescentada(s) à galeria '%s'." % (total, galeria))
    if total:
        print("Confere no navegador e depois:")
        print("  git add -A && git commit -m \"novas fotografias\" && git push")


if __name__ == "__main__":
    main()
