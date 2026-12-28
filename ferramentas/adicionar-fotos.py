#!/usr/bin/env python3
"""
Acrescenta fotografias a uma das galerias do site.

    python3 ferramentas/adicionar-fotos.py quinta ~/fotos/*.jpg
    python3 ferramentas/adicionar-fotos.py casa /caminho/foto.jpg --todas
    python3 ferramentas/adicionar-fotos.py quinta --novas

Galerias: quinta, casa, piscina, natureza, actividades

O script redimensiona a fotografia, cria a miniatura e insere-a nas três
páginas da galeria (português, inglês e francês). As selecções de fotografias
da página inicial e das páginas "Galeria"/"Photos" ficam como estão; para lhes
acrescentar a fotografia também, usar --todas.

Com --novas, em vez de caminhos, trata das fotografias que já foram
carregadas para dentro da pasta da galeria (por exemplo pelo site do GitHub,
com "Add file > Upload files") e que ainda não aparecem em página nenhuma:
reduz cada uma, gera a miniatura e insere-a. Se o nome corresponder a uma das
fotografias marcadas como "não recuperada", ocupa esse lugar em vez de ir
para o fim.

Precisa da biblioteca Pillow:  pip install Pillow
Para fotografias HEIC do iPhone:  pip install pillow-heif
"""
import argparse, os, re, shutil, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GALERIAS = {"quinta": "a-quinta", "a-quinta": "a-quinta",
            "casa": "a-casa_1", "a-casa": "a-casa_1", "a-casa_1": "a-casa_1",
            "piscina": "a-piscina", "a-piscina": "a-piscina",
            "natureza": "a-natureza", "a-natureza": "a-natureza",
            "actividades": "atividades", "atividades": "atividades"}
LADO_MAX = 1024          # lado maior da imagem grande
MINIATURA = (180, 101)   # 16:9, como o resto do site
QUALIDADE = 85

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Falta a biblioteca Pillow.  Instala com:  pip install Pillow")

try:                                   # fotografias HEIC do iPhone
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXTENSOES = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff")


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


def referenciadas(galeria):
    """Nomes de ficheiro que alguma página já usa."""
    nomes = set()
    for dp, _, fns in os.walk(RAIZ):
        for f in fns:
            if f != "index.html":
                continue
            h = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
            nomes |= set(re.findall(r"/gallery/%s/([^/\"]+\.jpg)" % re.escape(galeria), h))
    return nomes


def por_tratar(galeria):
    """Imagens dentro da pasta da galeria que nenhuma página usa ainda."""
    pasta = os.path.join(RAIZ, "wp-content", "gallery", galeria)
    if not os.path.isdir(pasta):
        return []
    usadas = referenciadas(galeria)
    soltas = []
    for f in sorted(os.listdir(pasta)):
        if not os.path.isfile(os.path.join(pasta, f)):
            continue
        if f.lower().endswith(EXTENSOES) and f not in usadas:
            soltas.append(os.path.join(pasta, f))
    return soltas


def ocupar_lugar_vazio(galeria, nome):
    """Se houver um marcador 'não recuperada' com este nome, substitui-o."""
    alvo = re.compile(
        r'<a([^>]*?)data-title="%s"([^>]*?)class="ngg-fancybox"([^>]*?)>\s*'
        r'<span class="missing-photo">[^<]*</span>\s*</a>' % re.escape(nome), re.S)
    trocadas = 0
    for dp, _, fns in os.walk(RAIZ):
        for f in fns:
            if f != "index.html":
                continue
            p = os.path.join(dp, f)
            h = open(p, encoding="utf-8").read()
            if not alvo.search(h):
                continue
            up = "../" * os.path.relpath(p, RAIZ).count(os.sep)
            novo = alvo.sub(
                lambda m: ('<a%sdata-title="%s"%sclass="ngg-fancybox"%s '
                           'href="%swp-content/gallery/%s/%s.jpg">'
                           '<img title="%s" alt="%s" '
                           'src="%swp-content/gallery/%s/thumbs/thumbs_%s.jpg" '
                           'width="%d" height="%d" style="max-width:none;"></a>'
                           % (m.group(1), nome, m.group(2), m.group(3), up, galeria,
                              nome, nome, nome, up, galeria, nome,
                              MINIATURA[0], MINIATURA[1])), h)
            open(p, "w", encoding="utf-8").write(novo)
            trocadas += 1
    return trocadas


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("galeria", help="quinta ou casa")
    ap.add_argument("fotos", nargs="*",
                    help="caminhos das fotografias; omitir quando se usa --novas")
    ap.add_argument("--novas", action="store_true",
                    help="tratar das fotografias já carregadas para a pasta da galeria")
    ap.add_argument("--todas", action="store_true",
                    help="acrescentar também às selecções da página inicial e das "
                         "páginas Galeria/Photos")
    a = ap.parse_args()

    galeria = GALERIAS.get(a.galeria.lower())
    if not galeria:
        sys.exit("Galeria desconhecida. Usa: " + ", ".join(sorted(set(GALERIAS))))
    paginas = paginas_da_galeria(galeria, a.todas)
    if not paginas:
        sys.exit("Não encontrei páginas com essa galeria. Corre o script a partir da raiz do site.")

    pasta = os.path.join(RAIZ, "wp-content", "gallery", galeria)
    fontes = list(a.fotos)
    if a.novas:
        fontes += por_tratar(galeria)
    if not fontes:
        sys.exit("Nada a fazer: não indicaste fotografias"
                 + (" e não há nenhuma por tratar na pasta da galeria." if a.novas else "."))
    usados = {os.path.splitext(f)[0] for f in os.listdir(pasta)
              if f.lower().endswith(".jpg")} if os.path.isdir(pasta) else set()
    usados -= {os.path.splitext(os.path.basename(f))[0] for f in fontes}

    total = 0
    for origem in fontes:
        if not os.path.isfile(origem):
            print("  !! não encontrei", origem); continue
        nome = nome_limpo(origem, usados)
        try:
            w, h = preparar(origem, galeria, nome)
        except Exception as e:
            print("  !! %s: %s" % (os.path.basename(origem), e)); continue
        # se veio de dentro da pasta com outro nome ou outro formato, remover o original
        if os.path.dirname(os.path.abspath(origem)) == os.path.abspath(pasta) \
                and os.path.basename(origem) != nome + ".jpg":
            os.remove(origem)
        feitas = ocupar_lugar_vazio(galeria, nome)
        onde = "ocupou o lugar vazio em %d páginas" % feitas
        if not feitas:
            feitas = sum(inserir(p, galeria, nome) for p in paginas)
            onde = "em %d páginas" % feitas
        print("  OK  %s  ->  %s.jpg  (%dx%d, %s)"
              % (os.path.basename(origem), nome, w, h, onde))
        total += 1

    print("\n%d fotografia(s) acrescentada(s) à galeria '%s'." % (total, galeria))
    if total:
        print("Confere no navegador e depois:")
        print("  git add -A && git commit -m \"novas fotografias\" && git push")


if __name__ == "__main__":
    main()
