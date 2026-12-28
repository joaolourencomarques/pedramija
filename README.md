# Quinta da Pedra Mija — site recuperado

Versão estática do antigo `pedramija.com`, reconstruída a partir de capturas do
Internet Archive (sobretudo de maio de 2019). Não precisa de WordPress, PHP nem
base de dados: são ficheiros HTML, CSS, JavaScript e imagens.

**30 páginas** em português, inglês e francês, mais a página de erro.

## Ver no computador

Abrir `index.html` no navegador, ou servir a pasta:

```sh
python3 -m http.server 8000
```

e abrir <http://localhost:8000>.

## Publicar no GitHub Pages

1. Criar um repositório novo (por exemplo `pedramija`).
2. Carregar **todo o conteúdo desta pasta** para a raiz do repositório,
   incluindo o ficheiro oculto `.nojekyll` — sem ele o GitHub ignora pastas
   começadas por `_` e pode partir recursos.
3. No repositório: **Settings › Pages**, em *Source* escolher **Deploy from a
   branch**, ramo `main`, pasta `/ (root)`, e **Save**.
4. Ao fim de um ou dois minutos o site fica em
   `https://UTILIZADOR.github.io/pedramija/`.
5. Fixar o endereço nas etiquetas de partilha e gerar o `sitemap.xml`:

   ```sh
   python3 ferramentas/definir-dominio.py https://UTILIZADOR.github.io/pedramija
   ```

   Com domínio próprio, usar o domínio em vez do endereço do GitHub, e
   acrescentar um ficheiro `CNAME` na raiz com o domínio lá dentro.

O site usa apenas caminhos relativos, por isso funciona tanto num endereço de
raiz como numa subpasta `/pedramija/`.

### Nota sobre as condições do GitHub Pages

As condições do GitHub Pages excluem alojar gratuitamente sites «primariamente
dirigidos a facilitar transacções comerciais». Este site é informativo e não
tem motor de reservas nem pagamentos, pelo que à partida não cai nessa
exclusão — mas, tratando-se de um alojamento turístico, a interpretação é da
GitHub. Alternativas sem essa restrição: Cloudflare Pages, Netlify.

## Acrescentar fotografias à galeria

```sh
python3 ferramentas/adicionar-fotos.py quinta ~/fotos/*.jpg
python3 ferramentas/adicionar-fotos.py casa ~/fotos/quarto.jpg
```

O script trata de tudo: redimensiona a fotografia (lado maior 1024 px), cria a
miniatura de 140×105, e insere-a nas três páginas da galeria — portuguesa,
inglesa e francesa. Os nomes dos ficheiros são limpos de acentos e espaços, e
nunca sobrepõem fotografias já existentes.

As selecções mais pequenas da página inicial e das páginas *Galeria* / *Photos*
ficam como estão. Para acrescentar a fotografia também a essas, usar `--todas`.

### Carregar as fotografias pelo site do GitHub

Quem preferir não usar a linha de comandos pode carregá-las pelo navegador:
abrir no repositório a pasta `wp-content/gallery/a-quinta/` (ou `a-casa_1/`),
carregar em **Add file › Upload files**, arrastar as fotografias e confirmar
com *Commit changes*. Nesta via o GitHub aceita ficheiros até 25 MB cada.

As fotografias ficam guardadas mas ainda invisíveis — nenhuma página as
referencia. Para as ligar ao site, basta depois correr uma vez:

```sh
git pull
python3 ferramentas/adicionar-fotos.py quinta --novas
git add -A && git commit -m "novas fotografias" && git push
```

O `--novas` encontra tudo o que esteja na pasta da galeria sem estar em uso,
reduz, gera as miniaturas, limpa os nomes (acentos, espaços, parênteses),
converte PNG ou HEIC para JPEG e insere as fotografias nas três línguas.
Se o nome do ficheiro corresponder a uma das fotografias marcadas como
*Fotografia não recuperada* — `1.jpg` ou `4.jpg` — ocupa esse lugar em vez de
ir para o fim da galeria.

Depois de conferir no navegador:

```sh
git add -A && git commit -m "novas fotografias" && git push
```

Precisa do Pillow (`pip install Pillow`). As fotografias ficam em
`wp-content/gallery/a-quinta/` ou `wp-content/gallery/a-casa_1/`, com as
miniaturas na subpasta `thumbs/`.

## Fotografias em falta

Duas fotografias da galeria «A Quinta» aparecem como *Fotografia não
recuperada*, e a segunda página dessa galeria (cerca de 20 imagens) não foi
reconstruída. Para tentar recuperá-las do Internet Archive:

```sh
python3 ferramentas/recuperar-fotos.py            # só descarrega
python3 ferramentas/recuperar-fotos.py --aplicar  # descarrega e insere nas páginas
```

Se tiver os originais, é preferível substituí-los directamente em
`wp-content/gallery/a-quinta/` (imagem grande) e em
`wp-content/gallery/a-quinta/thumbs/` (miniatura, prefixo `thumbs_`).

## A rever antes de divulgar

- **Preços**: a tabela é a de 2016 captada em 2019. Está assinalada como
  histórica em todas as línguas, mas não corresponde aos preços actuais.
- **Contactos**: telefone, email e moradas vêm do site antigo — confirmar.
- **Ligações externas** (termas, golfe, quintas da região): algumas podem já
  não existir.
- **Francês, página «Activités»**: não foi encontrada no arquivo; o texto é uma
  tradução do português, assinalada como tal no topo da página. Rever.
- **Páginas «Como chegar»** em português e francês: não foram encontradas;
  remetem para a versão inglesa, que tem os itinerários.
- O antigo formulário de reservas do WordPress foi substituído por contacto
  por email. Não há calendário de disponibilidade.

## Estrutura

```
index.html            reencaminha para pt/inicio/
404.html              página de erro, trilingue
pt/ en/ fr/           as páginas, uma pasta por página
wp-content/           imagens, tema Twenty Twelve e CSS das galerias
static/               tipo de letra Open Sans, favicons e a camada de
                      compatibilidade (menu, galeria, ecrãs pequenos)
ferramentas/          os dois scripts acima
.nojekyll             desliga o Jekyll no GitHub Pages
```

A fonte Open Sans está alojada no próprio site (`static/fonts/`), por isso as
páginas não dependem do Google Fonts nem enviam dados dos visitantes para
servidores da Google.

O tema Twenty Twelve é da equipa do WordPress, sob GPL v2 ou posterior; o aviso
de licença foi mantido nos ficheiros.
