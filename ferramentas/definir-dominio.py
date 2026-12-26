#!/usr/bin/env python3
"""
Fixa o endereço público do site: preenche as etiquetas Open Graph com URLs
absolutos e gera sitemap.xml e robots.txt.

    python3 ferramentas/definir-dominio.py https://www.pedramija.pt
    python3 ferramentas/definir-dominio.py https://utilizador.github.io/pedramija

Pode correr-se outra vez sempre que o endereço mudar.
"""
import os, re, sys
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http"):
        print(__doc__); return 1
    base = sys.argv[1].rstrip("/")
    paginas = sorted(
        os.path.relpath(os.path.join(dp, f), RAIZ).replace(os.sep, "/")
        for dp, _, fns in os.walk(RAIZ) for f in fns if f.endswith(".html"))
    paginas = [p for p in paginas if p != "404.html"]

    for rel in paginas:
        p = os.path.join(RAIZ, rel)
        h = open(p, encoding="utf-8").read(); antes = h
        url = base + "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        h = re.sub(r'\s*<meta property="og:url"[^>]*>', "", h)
        h = h.replace('<meta property="og:title"',
                      f'<meta property="og:url" content="{url}">\n\t<meta property="og:title"', 1)
        h = re.sub(r'(<meta property="og:image" content=")((?:\.\./)*)([^"]+)(")',
                   lambda m: m.group(1) + base + "/" + m.group(3) + m.group(4), h)
        if h != antes:
            open(p, "w", encoding="utf-8").write(h)

    hoje = date.today().isoformat()
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for rel in paginas:
        url = base + "/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        linhas += ["  <url>", f"    <loc>{url}</loc>", f"    <lastmod>{hoje}</lastmod>", "  </url>"]
    linhas.append("</urlset>")
    open(os.path.join(RAIZ, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    open(os.path.join(RAIZ, "robots.txt"), "w", encoding="utf-8").write(
        f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")

    print(f"Endereço fixado em {base}")
    print(f"  {len(paginas)} páginas actualizadas, sitemap.xml e robots.txt gerados")
    return 0

if __name__ == "__main__":
    sys.exit(main())
