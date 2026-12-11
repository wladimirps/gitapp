#!/usr/bin/env python3
"""GitApp — gerador do site estático.
Uso: python3 build.py
Lê content/posts.json e gera dist/ (site pronto para o Cloudflare Pages).
Para publicar um comparativo novo: adicione o post em content/posts.json,
rode python3 build.py e suba o resultado para o GitHub (push na main).
"""
import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content", "posts.json")
DIST = os.path.join(ROOT, "dist")
DOMAIN = "https://gitapp.tudonofree.com"

NAV = [
    ("Início", "/", "home"),
    ("Programas", "/programas/", "grid"),
    ("Comparativos", "/comparativos/", "scale"),
    ("Alternativas Grátis", "/alternativas/", "gift"),
    ("Tutoriais", "/tutoriais/", "play"),
    ("Windows", "/windows/", "windows"),
    ("Dicas", "/dicas/", "bulb"),
]

ICONS = {
    "home": '<path d="M4 11l8-7 8 7v9h-5v-6h-6v6H4z"/>',
    "scale": '<path d="M12 3v18M6 7l6-2 6 2M6 7l-2.5 5.5a3 3 0 0 0 5 0L6 7zm12 0l-2.5 5.5a3 3 0 0 0 5 0L18 7z"/>',
    "grid": '<rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/>',
    "gift": '<path d="M12 8v13M4 12h16v8H4zM12 8s-4.5.3-4.5-2.3C7.5 3.5 12 4 12 8zm0 0s4.5.3 4.5-2.3C16.5 3.5 12 4 12 8z"/>',
    "play": '<path d="M8 5l11 7-11 7z"/>',
    "monitor": '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M9 20h6M12 16v4"/>',
    "windows": '<path d="M3 5.5L11 4v7H3zM12.5 3.8L21 2.5v8.5h-8.5zM3 12.5h8V20L3 18.6zM12.5 12.5H21V22l-8.5-1.4z"/>',
    "bulb": '<path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.4 1.1 2.2h5c0-.8.4-1.6 1.1-2.2A6 6 0 0 0 12 3zM9.5 19h5M10.5 21.5h3"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/>',
    "bolt": '<path d="M13 2L4 14h6l-1 8 9-12h-6l1-8z"/>',
    "download": '<path d="M12 3v12M6 11l6 6 6-6M4 21h16"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5zm0 16a2 2 0 0 1 2-2h13"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
    "fire": '<path d="M12 3s5 4.5 5 9a5 5 0 0 1-10 0c0-2 1-3.5 1-3.5S9 10 10 10c0-3 2-7 2-7z"/>',
    "check": '<path d="M4 12.5l5 5L20 6.5"/>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            + ICONS[name] + '</svg>')


def esc(s):
    return html.escape(str(s), quote=True)


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def data_br(iso):
    y, m, d = iso.split("-")
    return f"{d} de {MESES[int(m) - 1]}. de {y}"


SHARE_ICONS = {
    "fb": '<path d="M15 21v-7h2.5l.5-3.5H15V8.2c0-1 .4-1.7 1.8-1.7h1.8V3.4C18 3.3 17 3.2 15.9 3.2c-2.5 0-4.2 1.5-4.2 4.3v2.9H9v3.5h2.7V21H15z"/>',
    "x": '<path d="M4 4l7.2 9.3L4.6 20h2.6l5.2-6.7L16.8 20H20l-7.5-9.7L18.9 4h-2.6l-4.7 6L8 4H4z"/>',
    "tg": '<path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/>',
    "wa": '<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.7-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3 2.5 5.5 5.5 5.5l1.5-1.5-2-1-1 .5c-.8-.5-1.5-1.2-2-2l.5-1-1-2L9 8.5z"/>',
}


def share_icon(name):
    return ('<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            + SHARE_ICONS[name] + '</svg>')


def share_row(p):
    from urllib.parse import quote
    url = DOMAIN + f'/comparativo/{p["slug"]}/'
    text = p["title"]
    links = [
        ("Facebook", "https://www.facebook.com/sharer/sharer.php?u=" + quote(url, safe=""), "fb"),
        ("X", "https://twitter.com/intent/tweet?url=" + quote(url, safe="") + "&text=" + quote(text, safe=""), "x"),
        ("Telegram", "https://t.me/share/url?url=" + quote(url, safe="") + "&text=" + quote(text, safe=""), "tg"),
        ("WhatsApp", "https://api.whatsapp.com/send?text=" + quote(text + " " + url, safe=""), "wa"),
    ]
    items = "".join(
        f'<a href="{u}" target="_blank" rel="noopener" aria-label="Compartilhar no {n}">{share_icon(ic)}</a>'
        for n, u, ic in links
    )
    return f'<div class="share"><span>Compartilhe nas redes</span><div class="share-icons">{items}</div></div>'


def ensure_generic_images(posts):
    """Gera capas SVG quando não houver captura oficial disponível.

    As capas deixam explícito qual lado é gratuito e qual é pago; assim todo
    comparativo continua visualmente completo sem reutilizar logos ou imagens
    de terceiros fora de contexto.
    """
    for p in posts:
        free = p["free"]
        # Para o lote editorial, priorize a prévia pública do repositório
        # (baixada de forma local para não depender de hotlink). Só use a
        # capa gerada quando o projeto não tiver uma imagem disponível.
        source_preview = f'assets/img/{p["slug"]}-free.png'
        if not free.get("image") and os.path.exists(os.path.join(ROOT, source_preview)):
            free["image"] = source_preview
        if not free.get("image"):
            rel = f'assets/img/{p["slug"]}-free.svg'
            svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" role="img" aria-label="{esc(free["name"])}">
<defs><radialGradient id="g" cx="75%" cy="20%" r="80%"><stop offset="0" stop-color="#B6FF00" stop-opacity=".30"/><stop offset="1" stop-color="#B6FF00" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="675" fill="#111315"/><rect width="1200" height="675" fill="url(#g)"/>
<g stroke="#B6FF00" stroke-width="3" fill="none" opacity=".55"><path d="M0 520h260l60-60h220"/><path d="M0 590h180l50 50h300"/><path d="M1200 140h-240l-60 60h-180"/></g>
<g fill="#B6FF00" opacity=".8"><circle cx="540" cy="460" r="9"/><circle cx="530" cy="640" r="9"/><circle cx="720" cy="200" r="9"/></g>
<text x="600" y="360" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="210" font-weight="900" fill="#B6FF00">{esc(free["short"])}</text>
<text x="600" y="450" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="52" font-weight="800" fill="#F2F4F2">{esc(free["name"])}</text>
<text x="600" y="505" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="28" font-weight="700" letter-spacing="6" fill="#737B80">OPEN SOURCE</text>
</svg>
"""
            with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as fh:
                fh.write(svg)
            free["image"] = rel

        paid = p["paid"]
        if not paid.get("image"):
            rel = f'assets/img/{p["slug"]}-paid.svg'
            color = paid.get("color", "#3B82F6")
            svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" role="img" aria-label="{esc(paid["name"])}">
<defs><radialGradient id="g" cx="75%" cy="20%" r="80%"><stop offset="0" stop-color="{esc(color)}" stop-opacity=".42"/><stop offset="1" stop-color="{esc(color)}" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="675" fill="#111315"/><rect width="1200" height="675" fill="url(#g)"/>
<g stroke="{esc(color)}" stroke-width="3" fill="none" opacity=".62"><path d="M0 520h260l60-60h220"/><path d="M0 590h180l50 50h300"/><path d="M1200 140h-240l-60 60h-180"/></g>
<text x="600" y="360" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="210" font-weight="900" fill="{esc(color)}">{esc(paid["short"])}</text>
<text x="600" y="450" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="52" font-weight="800" fill="#F2F4F2">{esc(paid["name"])}</text>
<text x="600" y="505" text-anchor="middle" font-family="Montserrat,Arial,sans-serif" font-size="28" font-weight="700" letter-spacing="6" fill="#9BA4A9">VERSÃO PAGA</text>
</svg>
"""
            with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as fh:
                fh.write(svg)
            paid["image"] = rel


def side_img(s):
    """Imagem real do app (pago ou open source) para o banner/painel; vazio se não houver."""
    img = s.get("image")
    if not img:
        return ""
    fit = s.get("image_fit", "cover")
    pos = s.get("image_pos", "center")
    return (f'<img class="side-img fit-{fit}" style="object-position:{esc(pos)}" '
            f'src="/{esc(img)}" alt="{esc(s["name"])}" loading="lazy" decoding="async">')


def banner_html(p):
    paid, free = p["paid"], p["free"]
    return f"""
<a class="banner" href="/comparativo/{p["slug"]}/" aria-label="{esc(p["short"])}">
  <span class="banner-side banner-paid{" has-img" if paid.get("image") else ""}" style="background:{esc(paid["color"])}">
    {side_img(paid)}<span class="banner-mono">{esc(paid["short"])}</span>
    <span class="banner-name">{esc(paid["name"])}</span>
    <span class="banner-badge badge-paid">Pago</span>
  </span>
  <span class="banner-vs">VS</span>
  <span class="banner-side banner-free{" has-img" if free.get("image") else ""}">
    {side_img(free)}<span class="banner-mono">{esc(free["short"])}</span>
    <span class="banner-name">{esc(free["name"])}</span>
    <span class="banner-badge badge-free">Grátis · Open Source</span>
  </span>
</a>"""


def load_posts():
    with open(CONTENT, encoding="utf-8") as f:
        data = json.load(f)
    posts = data["posts"]
    posts.sort(key=lambda p: (p["date"], p["slug"]), reverse=True)
    return data["site"], posts


def categories(posts):
    out = {}
    for p in posts:
        out.setdefault(p["category_slug"], {"name": p["category"], "slug": p["category_slug"], "n": 0})
        out[p["category_slug"]]["n"] += 1
    return sorted(out.values(), key=lambda c: c["name"])


def nav_html(active):
    items = []
    for label, href, ic in NAV:
        cls = ' class="active"' if href == active else ""
        items.append(f'<a href="{href}"{cls}>{icon(ic)}{esc(label)}</a>')
    items.append(f'<a class="nav-search" href="/#pesquisa" aria-label="Pesquisar">{icon("search")}</a>')
    return '<nav class="mainnav">' + "".join(items) + '</nav>'


def header(active):
    return (
        '<header class="wrap"><div class="topbar">'
        '<a class="brand" href="/" style="text-decoration:none">'
        '<img src="/assets/logo.svg" alt="GitApp" width="58" height="58">'
        '<span><span class="brand-name">Git<b>App</b></span>'
        '<span class="brand-sub" style="display:block">Tudo no Free.com</span></span></a>'
        '<p class="tagline">Comparativos, alternativas gratuitas<br>e testes de aplicativos</p>'
        '<button class="theme-toggle" id="theme-toggle" type="button" aria-label="Alternar entre tema escuro e claro" title="Alternar tema">'
        '<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>'
        '<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
        '</button>'
        '</div>' + nav_html(active) + '</header>'
    )


def footer():
    links = "".join(f'<a href="{href}">{esc(label)}</a>' for label, href, _ in NAV)
    return (
        '<footer><div class="wrap"><div class="f-grid">'
        '<div><div class="brand-name" style="font-size:28px">Git<b>App</b></div>'
        '<div style="margin-top:4px">Tudo no Free.com — comparativos, alternativas gratuitas e testes de aplicativos.</div></div>'
        f'<nav>{links}</nav></div>'
        '<p class="fine">Preços verificados em dezembro de 2026 nas páginas oficiais dos fornecedores — confirme o valor atual no site do fornecedor antes de assinar. '
        'Licenças dos projetos gratuitos conforme declarado em cada repositório no GitHub. '
        'GitApp é um projeto do Tudo no Free (tudonofree.com).</p>'
        '</div></footer>'
    )


def sidebar(posts, picks):
    cats = "".join(
        f'<li><a href="/categoria/{c["slug"]}/">{esc(c["name"])}<span class="count">{c["n"]}</span></a></li>'
        for c in categories(posts)
    )
    pick_html = "".join(
        f'<div class="pick"><div class="thumb">{esc(p["free"]["name"][:1])}</div>'
        f'<div><a href="/comparativo/{p["slug"]}/">{esc(p["short"])}</a>'
        f'<div class="why">{esc(p["pick_why"])}</div></div></div>'
        for p in picks
    )
    return (
        '<aside>'
        '<div class="sidebar-box" id="pesquisa"><h3><span class="dot">⌕</span> Pesquisar no site</h3>'
        '<div class="search-row"><input id="busca-site" type="search" placeholder="Digite o nome do programa..." aria-label="Pesquisar no site">'
        '<button type="button" onclick="document.getElementById(\'busca-site\').focus()" aria-label="Buscar">⌕</button></div></div>'
        '<div class="sidebar-box"><h3><span class="dot">▤</span> Categorias</h3>'
        f'<ul class="cat-list">{cats}</ul></div>'
        '<div class="sidebar-box"><h3><span class="dot">🔥</span> Destaques</h3>'
        f'{pick_html}</div>'
        '</aside>'
    )


def features_strip():
    feats = [
        ("bolt", "Comparativos Reais", "Veja lado a lado os principais recursos, vantagens e limitações."),
        ("download", "Alternativas Gratuitas", "Descubra opções open source e versões gratuitas de qualidade."),
        ("book", "Tutoriais Práticos", "Guias passo a passo para instalar, configurar e usar."),
        ("shield", "Conteúdo Seguro", "Testes, análises e links confiáveis para download."),
    ]
    items = "".join(
        f'<div class="feature"><div class="ic">{icon(ic)}</div><h3>{t}</h3><p>{d}</p></div>'
        for ic, t, d in feats
    )
    return f'<section class="features">{items}</section>'


def trending(posts):
    slugs = ["wsm", "tailremote", "autoclip", "mrnote", "keystone", "zapflow-os"]
    by_slug = {p["slug"]: p for p in posts}
    chips = "".join(
        f'<a class="chip" href="/comparativo/{s}/">{esc(by_slug[s]["short"])}</a>'
        for s in slugs if s in by_slug
    )
    return (f'<div class="trending"><span class="label">🔥 Em Alta:</span>{chips}</div>')


def vs_card(p, big=False, link=None):
    paid, free = p["paid"], p["free"]

    def shot(cls, img):
        # No carrossel a imagem é clicável e leva à postagem; na página do post continua só imagem.
        if link and img:
            return f'<a class="{cls} shot-link" href="{link}" aria-label="Abrir o comparativo {esc(p["short"])}">{img}</a>'
        return f'<div class="{cls}">{img}</div>'
    price_text = paid["price"].lower()
    pre = "" if price_text.startswith(("a partir de", "consulte", "verifique")) else "A partir de"
    paid_lis = "".join(f"<li>{esc(x)}</li>" for x in paid["features"])
    free_lis = "".join(f"<li>{esc(x)}</li>" for x in free["features"])
    title = p["title"]
    if big:
        head = (f'<span class="pill pill-green">⚖ Comparativo</span> '
                f'<span class="cat-badge">{esc(p["category"])}</span>'
                f'<h1>{esc(title)}</h1><p class="lede">{esc(p["summary"])}</p>')
    else:
        head = ""
    return f"""
{head}
<div class="vs-grid">
  <div class="vs-panel vs-panel-paid">
    {shot("vs-shot vs-shot-paid", side_img(paid))}
    <span class="pill pill-blue">Versão paga</span>
    <h2>{esc(paid["name"])}</h2>
    <div class="role">Aplicativo original — versão paga</div>
    <ul>{paid_lis}</ul>
    <div class="price-line"><span class="from">{pre}</span><span class="price">{esc(paid["price"])}</span></div>
    <div class="vs-actions"><a class="btn btn-paid" href="{esc(paid["url"])}" target="_blank" rel="noopener">Conhecer Plano ↗</a></div>
  </div>
  <div class="vs-badge">VS</div>
  <div class="vs-panel vs-panel-free">
    {shot("vs-shot vs-shot-free", side_img(free))}
    <span class="pill pill-green">Uso grátis</span>
    <h2>{esc(free["name"])}</h2>
    <div class="role">Licença: {esc(free["license"])}</div>
    <ul>{free_lis}</ul>
    <div class="vs-actions">
      <a class="btn btn-free" href="{esc(free["download"])}" target="_blank" rel="noopener">⬇ Acessar agora (Grátis) ↗</a>
      <a class="btn btn-ghost btn-sm" href="{esc(free["github"])}" target="_blank" rel="noopener">Ver no GitHub ↗</a>
    </div>
  </div>
</div>"""


def post_card(p):
    search = " ".join([p["title"], p["short"], p["free"]["name"], p["paid"]["name"], p["category"]])
    url = f'/comparativo/{p["slug"]}/'
    return f"""
<article class="card" data-search="{esc(search)}">
  {banner_html(p)}
  <div class="card-body">
  <h3><a href="{url}">{esc(p["title"])}</a></h3>
  <div class="byline">👤 GitApp &nbsp; 📅 {esc(data_br(p["date"]))}</div>
  <p>{esc(p["summary"])}</p>
  <a class="btn btn-leia" href="{url}"><img src="/assets/logo.svg" alt="" width="20" height="20"> Leia mais</a>
  {share_row(p)}
  </div>
</article>"""


SEARCH_JS = """
<script>
document.addEventListener('DOMContentLoaded', function () {
  var btn = document.getElementById('theme-toggle');
  if (btn) {
    btn.addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('gitapp-theme', next); } catch (e) {}
    });
  }
  var box = document.getElementById('busca-site');
  if (!box) return;
  box.addEventListener('input', function () {
    var q = box.value.trim().toLowerCase();
    var cards = document.querySelectorAll('[data-search]');
    var shown = 0;
    cards.forEach(function (c) {
      var hit = !q || c.getAttribute('data-search').toLowerCase().indexOf(q) !== -1;
      c.style.display = hit ? '' : 'none';
      if (hit) shown++;
    });
    var empty = document.getElementById('busca-vazia');
    if (empty) empty.style.display = (shown === 0 && q) ? '' : 'none';
  });
});
</script>
"""


def _css_ver():
    """Versão do CSS = hash do conteúdo: o navegador baixa de novo só quando o arquivo muda."""
    import hashlib
    with open(os.path.join(ROOT, "assets", "style.css"), "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()[:10]


CSS_VER = _css_ver()


def page(title, desc, active, body, extra_head="", og_image=None):
    og = ""
    if og_image:
        og = (f'<meta property="og:image" content="{esc(og_image)}">\n'
              f'<meta name="twitter:card" content="summary_large_image">\n'
              f'<meta name="twitter:image" content="{esc(og_image)}">\n')
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{og}<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_VER}">
<script>try{{var t=localStorage.getItem('gitapp-theme');if(!t){{t=window.matchMedia&&window.matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';}}document.documentElement.setAttribute('data-theme',t);}}catch(e){{document.documentElement.setAttribute('data-theme','dark');}}</script>
{extra_head}
</head>
<body>
{header(active)}
<main class="wrap">{body}</main>
{footer()}
{SEARCH_JS}
</body>
</html>
"""


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        # Os trechos HTML são montados com strings multilinha indentadas.
        # Normalizar as linhas evita espaços residuais nos arquivos publicados.
        f.write("\n".join(line.rstrip() for line in content.splitlines()) + "\n")


def estrelas_num(p):
    """Converte '~137.175' (texto do post) em número para ordenar; 0 se não houver."""
    return int(re.sub(r"[^0-9]", "", str(p.get("stars") or "")) or 0)


def estrelas_txt(p):
    """137175 -> '137 mil'; abaixo de mil mostra o número inteiro."""
    n = estrelas_num(p)
    return f"{n // 1000} mil" if n >= 1000 else str(n)


def top_carrossel(posts, site, limite=10):
    """Lista do carrossel da home.

    Se content/posts.json tiver site.carrossel (lista de slugs), usa essa ordem
    (curadoria manual). Senão, pega os 10 projetos com mais estrelas no GitHub.
    """
    by_slug = {p["slug"]: p for p in posts}
    manual = [by_slug[x] for x in site.get("carrossel", []) if x in by_slug]
    if manual:
        return manual[:limite]
    return sorted(posts, key=estrelas_num, reverse=True)[:limite]


def carrossel_html(itens):
    slides, dots = [], []
    for i, p in enumerate(itens):
        url = f'/comparativo/{p["slug"]}/'
        slides.append(f"""
    <div class="car-slide" role="group" aria-roledescription="slide" aria-label="{i + 1} de {len(itens)}: {esc(p["free"]["name"])}">
      <span class="pill pill-green">🔥 Top {i + 1} do GitHub</span>
      <span class="pill pill-ghost">★ {esc(estrelas_txt(p))} estrelas</span>
      <span class="cat-badge">{esc(p["category"])}</span>
      <h2 class="car-title"><a href="{url}">{esc(p["title"])}</a></h2>
      <p class="lede">{esc(p["summary"])}</p>
      {vs_card(p, link=url)}
    </div>""")
        dots.append(f'<button class="car-dot" type="button" aria-label="Ir para o destaque {i + 1}: {esc(p["free"]["name"])}"></button>')
    return f"""
<section class="hero carrossel" aria-roledescription="carrossel" aria-label="Top 10 apps open source do GitHub">
  <div class="car-viewport">
    <div class="car-track">{"".join(slides)}
    </div>
  </div>
  <button class="car-nav car-prev" type="button" aria-label="Destaque anterior">‹</button>
  <button class="car-nav car-next" type="button" aria-label="Próximo destaque">›</button>
  <div class="car-foot">
    <div class="car-dots">{"".join(dots)}</div>
    <button class="car-pause" type="button" aria-label="Pausar rotação automática">❚❚</button>
  </div>
  <div class="car-bar"><span></span></div>
</section>
{CARROSSEL_JS}"""


# Rotação automática a cada 6 s; pausa com o mouse em cima, com foco no teclado,
# com a aba escondida ou se o usuário preferir menos movimento. Arrastar no celular troca o slide.
CARROSSEL_JS = """<script>
(function(){
  var c=document.querySelector('.carrossel'); if(!c) return;
  var track=c.querySelector('.car-track');
  var slides=[].slice.call(c.querySelectorAll('.car-slide')), dots=[].slice.call(c.querySelectorAll('.car-dot'));
  var bar=c.querySelector('.car-bar span'), btnPausa=c.querySelector('.car-pause');
  var atual=0, TEMPO=7000, timer=null, parado=false, pausadoPeloUsuario=false;
  var reduzir=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduzir) track.style.transition='none';
  function mostrar(i){
    atual=(i+slides.length)%slides.length;                 /* do último volta ao primeiro e vice-versa */
    track.style.transform='translateX('+(-100*atual)+'%)';   /* desliza o trilho na horizontal */
    slides.forEach(function(s,k){
      var on=k===atual;
      if(on) s.removeAttribute('aria-hidden'); else s.setAttribute('aria-hidden','true');
      s.querySelectorAll('a,button').forEach(function(a){a.tabIndex=on?0:-1;});
    });
    dots.forEach(function(d,k){d.classList.toggle('is-active',k===atual); if(k===atual) d.setAttribute('aria-current','true'); else d.removeAttribute('aria-current');});
    reiniciar();
  }
  function reiniciar(){
    clearTimeout(timer);
    if(bar){bar.style.transition='none'; bar.style.width='0';}
    if(parado||pausadoPeloUsuario||reduzir) return;
    if(bar){void bar.offsetWidth; bar.style.transition='width '+TEMPO+'ms linear'; bar.style.width='100%';}
    timer=setTimeout(function(){mostrar(atual+1);},TEMPO);
  }
  function parar(v){parado=v; reiniciar();}
  c.querySelector('.car-prev').addEventListener('click',function(){mostrar(atual-1);});
  c.querySelector('.car-next').addEventListener('click',function(){mostrar(atual+1);});
  dots.forEach(function(d,k){d.addEventListener('click',function(){mostrar(k);});});
  btnPausa.addEventListener('click',function(){
    pausadoPeloUsuario=!pausadoPeloUsuario;
    btnPausa.textContent=pausadoPeloUsuario?'▶':'❚❚';
    btnPausa.setAttribute('aria-label',pausadoPeloUsuario?'Retomar rotação automática':'Pausar rotação automática');
    reiniciar();
  });
  c.addEventListener('mouseenter',function(){parar(true);}); c.addEventListener('mouseleave',function(){parar(false);});
  c.addEventListener('focusin',function(){parar(true);}); c.addEventListener('focusout',function(){parar(false);});
  document.addEventListener('visibilitychange',function(){parar(document.hidden);});
  c.addEventListener('keydown',function(e){if(e.key==='ArrowLeft')mostrar(atual-1); if(e.key==='ArrowRight')mostrar(atual+1);});
  /* arrastar no celular: para a esquerda avança, para a direita volta */
  var x0=null,y0=null;
  c.addEventListener('touchstart',function(e){x0=e.touches[0].clientX; y0=e.touches[0].clientY;},{passive:true});
  c.addEventListener('touchend',function(e){if(x0===null)return; var dx=e.changedTouches[0].clientX-x0, dy=e.changedTouches[0].clientY-y0;
    if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)) mostrar(atual+(dx<0?1:-1)); x0=null;});
  if(reduzir){btnPausa.style.display='none';}
  mostrar(0);
})();
</script>"""


def build():
    site, posts = load_posts()
    ensure_generic_images(posts)
    by_slug = {p["slug"]: p for p in posts}
    for p in posts:
        p["pick_why"] = {
            "tailremote": "Host de 0,4 MB e vídeo de até 120 fps no navegador.",
            "vphone-windows": "Um iPhone inteiro numa janela do Windows.",
            "autoclip": "Clips virais sem assinatura nem limite de créditos.",
        }.get(p["slug"], f'{p["free"]["name"]} no lugar de {p["paid"]["name"]}.')
    featured = next(p for p in posts if p.get("featured"))
    picks = [by_slug[s] for s in ["tailremote", "vphone-windows", "autoclip"]]

    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(DIST, "assets"))

    # ---- home ----
    cards = "".join(post_card(p) for p in posts)
    home_body = f"""
<div class="layout light"><div>
{carrossel_html(top_carrossel(posts, site))}
<div class="section-head"><h2>Últimos <span class="hl">comparativos</span></h2><a href="/comparativos/">Ver todos →</a></div>
<div class="grid">{cards}</div>
<div class="empty" id="busca-vazia" style="display:none">Nenhum comparativo encontrado para essa busca.</div>
</div>
{sidebar(posts, picks)}
</div>
{features_strip()}
{trending(posts)}
"""
    write(os.path.join(DIST, "index.html"),
          page("GitApp — Tudo no Free.com | Comparativos, alternativas gratuitas e testes de aplicativos",
               site["description"], "/", home_body))

    # ---- comparativos (todos) ----
    comp_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">⚖ Comparativos</span>
<h1>Todos os <span class="hl">comparativos</span></h1>
<p>Software pago lado a lado com a alternativa gratuita e open source — com preço verificado, economia em 1 ano e link para o app original e para o GitHub.</p></div>
<div class="grid">{cards}</div>
<div class="empty" id="busca-vazia" style="display:none">Nenhum comparativo encontrado para essa busca.</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "comparativos", "index.html"),
          page("Comparativos — GitApp | Tudo no Free.com", site["description"], "/comparativos/", comp_body))

    # ---- programas (diretório) ----
    def mini(lado, cls, rotulo):
        """Miniatura de um lado do comparativo (imagem pequena + selo Pago/Grátis)."""
        img = lado.get("image")
        foto = (f'<img src="/{esc(img)}" alt="{esc(lado["name"])}" loading="lazy" decoding="async" '
                f'style="object-position:{esc(lado.get("image_pos", "center"))}" class="fit-{esc(lado.get("image_fit", "cover"))}">') if img else ""
        return f'<span class="dir-mini {cls}">{foto}<span class="dir-tag">{rotulo}</span></span>'

    rows = ""
    for p in sorted(posts, key=lambda x: x["free"]["name"].lower()):
        url = f'/comparativo/{p["slug"]}/'
        rows += f"""
<div class="dir-row">
  <a class="dir-thumbs" href="{url}" aria-label="Ver comparativo {esc(p["short"])}">
    {mini(p["paid"], "mini-paid", "Pago")}<span class="dir-vs">VS</span>{mini(p["free"], "mini-free", "Grátis")}
  </a>
  <div class="dir-info">
    <a class="nm" href="{url}">{esc(p["free"]["name"])}</a>
    <div class="ds">{esc(p["category"])} · Licença: {esc(p["free"]["license"])} · ★ {esc(p["stars"])} no GitHub</div>
    <div class="dir-sub">no lugar de <b>{esc(p["paid"]["name"])}</b> <span>— {esc(p["paid"]["price"])}</span></div>
  </div>
  <div class="links">
    <a class="btn btn-free btn-sm" href="{url}">Ver comparativo →</a>
    <a class="btn btn-ghost btn-sm" href="{esc(p["free"]["github"])}" target="_blank" rel="noopener">GitHub ↗</a>
  </div>
</div>"""
    prog_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">▦ Programas</span>
<h1>Diretório de <span class="hl">programas</span></h1>
<p>Todos os aplicativos gratuitos do GitApp, com o software pago que cada um substitui e o preço dele.</p></div>
<div class="dir-list">{rows}</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "programas", "index.html"),
          page("Programas — GitApp | Tudo no Free.com", site["description"], "/programas/", prog_body))

    # ---- alternativas grátis ----
    alt_cards = ""
    for p in posts:
        alt_cards += f"""
<article class="card" data-search="{esc(p["free"]["name"])} {esc(p["category"])}">
  {banner_html(p)}
  <div class="card-body">
  <div class="meta"><span class="cat-badge">{esc(p["category"])}</span><span class="pill pill-green">Grátis</span></div>
  <h3><a href="/comparativo/{p["slug"]}/">{esc(p["free"]["name"])}</a></h3>
  <p>{esc(p["summary"])}</p>
  <div class="vs-line">Licença: <span class="free">{esc(p["free"]["license"])}</span><span class="save">no lugar de {esc(p["paid"]["name"])} — {esc(p["paid"]["price"])}</span></div>
  <div class="links"><a class="btn btn-free btn-sm" href="{esc(p["free"]["download"])}" target="_blank" rel="noopener">⬇ Baixar grátis ↗</a>
  <a class="btn btn-ghost btn-sm" href="/comparativo/{p["slug"]}/">Ver comparativo →</a></div>
  {share_row(p)}
  </div>
</article>"""
    alt_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">🎁 Alternativas Grátis</span>
<h1>Alternativas <span class="hl">gratuitas</span></h1>
<p>Só os aplicativos gratuitos e open source — cada um com download direto e o comparativo completo com o pago.</p></div>
<div class="grid">{alt_cards}</div>
<div class="empty" id="busca-vazia" style="display:none">Nenhuma alternativa encontrada para essa busca.</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "alternativas", "index.html"),
          page("Alternativas Grátis — GitApp | Tudo no Free.com", site["description"], "/alternativas/", alt_body))

    # ---- tutoriais ----
    tut = ""
    for p in posts:
        steps = "".join(f"<li>{esc(s)}</li>" for s in p["howto"])
        tut += (f'<h2><a href="/comparativo/{p["slug"]}/" style="color:#fff">{esc(p["free"]["name"])}</a> '
                f'<span style="color:var(--muted);font-size:15px">— no lugar de {esc(p["paid"]["name"])}</span></h2>'
                f'<ol class="howto">{steps}</ol>')
    tut_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">▶ Tutoriais</span>
<h1>Tutoriais <span class="hl">práticos</span></h1>
<p>Como começar com cada alternativa gratuita: baixar, instalar e usar — passo a passo.</p></div>
<div class="tips">{tut}</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "tutoriais", "index.html"),
          page("Tutoriais — GitApp | Tudo no Free.com", site["description"], "/tutoriais/", tut_body))

    # ---- windows ----
    so_posts = [p for p in posts if "sistemas-operacionais" in p["tags"]]
    so_cards = "".join(post_card(p) for p in so_posts)
    so_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">▦ Windows</span>
<h1>Comparativos para <span class="hl">Windows</span></h1>
<p>Apps de Mac e iPhone rodando no PC com Windows, Android no navegador e acesso remoto a desktops — tudo grátis, no lugar do software pago.</p></div>
<div class="grid">{so_cards}</div>
<div class="empty" id="busca-vazia" style="display:none">Nenhum comparativo encontrado para essa busca.</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "windows", "index.html"),
          page("Windows — GitApp | Tudo no Free.com", site["description"], "/windows/", so_body))
    # endereço antigo redireciona para /windows/
    write(os.path.join(DIST, "sistemas-operacionais", "index.html"),
          '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
          '<meta http-equiv="refresh" content="0; url=/windows/">'
          '<link rel="canonical" href="https://gitapp.tudonofree.com/windows/">'
          '<title>Windows — GitApp</title></head><body>'
          '<p>Esta página mudou para <a href="/windows/">Windows — GitApp</a>.</p></body></html>')

    # ---- dicas ----
    tips = [
        ("Baixe sempre do GitHub oficial", "Use a página de releases do repositório oficial, com o link que publicamos em cada comparativo. Desconfie de botões de download em sites de terceiros — o instalador pode não ser o original."),
        ("Confira a licença antes de usar comercialmente", "MIT, Apache 2.0, GPL-3.0 e AGPL-3.0 permitem usos diferentes. E quando o projeto não declara licença no GitHub, o código não é legalmente livre para uso e redistribuição — vale falar com o autor antes."),
        ("Compare o custo em 1 ano, não só o mensal", "O preço mensal esconde o custo real: um plano de US$ 29/mês sai US$ 348 em um ano, e o plano anual costuma ser mais barato que o mensal. É essa conta que mostramos em cada comparativo."),
        ("Teste a versão gratuita do pago antes de trocar", "Muitos softwares pagos têm plano gratuito limitado (TeamViewer pessoal, Appetize, Genymotion Desktop). Para um uso pontual, ele pode bastar — a alternativa open source vale para uso contínuo."),
        ("Verifique os requisitos antes de instalar", "Alguns projetos pedem um PC potente ou uma montagem manual: o WSM pede virtualização habilitada e 6 GB de RAM, e o vphone-windows exige criar a imagem do telefone no WSL2. Leia os requisitos no comparativo."),
        ("Acompanhe o repositório do projeto", "Projetos novos mudam rápido. Antes de instalar, veja a data do último commit, as issues abertas e quantas pessoas usam — é o melhor termômetro da saúde do projeto."),
    ]
    tips_html = "".join(f"<h2>{esc(t)}</h2><p>{esc(d)}</p>" for t, d in tips)
    dicas_body = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">💡 Dicas</span>
<h1>Dicas para escolher <span class="hl">bem</span></h1>
<p>Como aproveitar as alternativas gratuitas sem dor de cabeça.</p></div>
<div class="tips">{tips_html}</div>
</div>
{sidebar(posts, picks)}
</div>
"""
    write(os.path.join(DIST, "dicas", "index.html"),
          page("Dicas — GitApp | Tudo no Free.com", site["description"], "/dicas/", dicas_body))

    # ---- categorias ----
    for c in categories(posts):
        cposts = [p for p in posts if p["category_slug"] == c["slug"]]
        ccards = "".join(post_card(p) for p in cposts)
        cbody = f"""
<div class="layout light"><div>
<div class="page-head"><span class="pill pill-green">{esc(c["name"])}</span>
<h1>Comparativos de <span class="hl">{esc(c["name"])}</span></h1>
<p>{len(cposts)} comparativo(s) publicado(s) nesta categoria.</p></div>
<div class="grid">{ccards}</div>
</div>
{sidebar(posts, picks)}
</div>
"""
        write(os.path.join(DIST, "categoria", c["slug"], "index.html"),
              page(f'{c["name"]} — GitApp | Tudo no Free.com', site["description"], "/comparativos/", cbody))

    # ---- páginas dos posts ----
    for p in posts:
        paid, free = p["paid"], p["free"]
        facts = f"""
<div class="facts">
  <div class="fact"><div class="k">Preço do pago</div><div class="v">{esc(paid["price"])}</div></div>
  <div class="fact"><div class="k">Economia em 1 ano</div><div class="v">{esc(paid["savings"])}</div></div>
  <div class="fact"><div class="k">Licença</div><div class="v">{esc(free["license"])}</div></div>
  <div class="fact"><div class="k">Estrelas no GitHub</div><div class="v">★ {esc(p["stars"])}</div></div>
</div>"""
        paras = "".join(f"<p>{esc(x)}</p>" for x in p["body"])
        license_declared = not free["license"].lower().startswith("licença não declarada")
        open_code = f'Sim ({esc(free["license"])})' if license_declared else 'Não confirmado no GitHub'
        table = f"""
<table class="compare-table">
<tr><th></th><th>{esc(free["name"])} <span class="free-col">(grátis)</span></th><th>{esc(paid["name"])} (pago)</th></tr>
<tr><td>Preço</td><td class="free-col">US$ 0</td><td>{esc(paid["price"])}</td></tr>
<tr><td>Custo em 1 ano</td><td class="free-col">US$ 0</td><td>{esc(paid["price"])}</td></tr>
<tr><td>Economia em 1 ano</td><td class="free-col">{esc(paid["savings"])}</td><td>—</td></tr>
<tr><td>Código aberto</td><td class="free-col">{open_code}</td><td>Não</td></tr>
</table>"""
        warn = f'<div class="warning"><b>Atenção:</b> {esc(p["warning"])}</div>' if p.get("warning") else ""
        steps = "".join(f"<li>{esc(s)}</li>" for s in p["howto"])
        related = [x for x in posts if x["slug"] != p["slug"] and x["category_slug"] == p["category_slug"]][:3]
        if len(related) < 3:
            related += [x for x in posts if x["slug"] != p["slug"] and x not in related][:3 - len(related)]
        rel_cards = "".join(post_card(x) for x in related)
        img = p.get("image")
        hero_img = (f'<img class="post-hero-img" src="/{esc(img)}" alt="{esc(p["short"])} — comparativo">'
                    if img else "")
        img = img or free.get("image")
        og_image = (DOMAIN + "/" + img) if img else None
        body = f"""
<div class="post-head">
<span class="pill pill-green">⚖ Comparativo</span> <span class="cat-badge">{esc(p["category"])}</span>
<h1>{esc(p["title"])}</h1>
<p class="lede">{esc(p["summary"])}</p>
<p style="color:var(--muted-2);font-size:13.5px">Publicado em {esc(p["date"])} · Linguagem: {esc(p["language"])} · <a href="{esc(free["github"])}" target="_blank" rel="noopener">Repositório no GitHub ↗</a></p>
</div>
{hero_img}
<section class="hero" style="margin-bottom:0">{vs_card(p)}</section>
{facts}
<div class="prose">
{paras}
<h2>Comparativo lado a lado</h2>
{table}
{warn}
<h2>Como começar</h2>
<ol class="howto">{steps}</ol>
<h2>Links</h2>
<p><a class="btn btn-free btn-sm" href="{esc(free["download"])}" target="_blank" rel="noopener">⬇ Baixar {esc(free["name"])} grátis ↗</a>
<a class="btn btn-ghost btn-sm" href="{esc(free["github"])}" target="_blank" rel="noopener">Ver no GitHub ↗</a>
<a class="btn btn-paid btn-sm" href="{esc(paid["url"])}" target="_blank" rel="noopener">Ver {esc(paid["name"])} ↗</a></p>
{share_row(p)}
</div>
<div class="related"><div class="section-head"><h2>Veja <span class="hl">também</span></h2></div>
<div class="grid">{rel_cards}</div></div>
"""
        write(os.path.join(DIST, "comparativo", p["slug"], "index.html"),
              page(f'{p["title"]} — GitApp', p["summary"], "/comparativos/", body,
                   og_image=og_image))

    # ---- posts.json (índice de busca) ----
    index = [{"slug": p["slug"], "title": p["title"], "short": p["short"],
              "category": p["category"], "free": p["free"]["name"],
              "paid": p["paid"]["name"], "url": f'/comparativo/{p["slug"]}/'}
             for p in posts]
    write(os.path.join(DIST, "posts.json"), json.dumps(index, ensure_ascii=False, indent=2))

    # ---- sitemap + robots ----
    urls = ["", "comparativos/", "programas/", "alternativas/", "tutoriais/",
            "windows/", "dicas/"]
    urls += [f'categoria/{c["slug"]}/' for c in categories(posts)]
    urls += [f'comparativo/{p["slug"]}/' for p in posts]
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{DOMAIN}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write(os.path.join(DIST, "sitemap.xml"), sm)
    write(os.path.join(DIST, "robots.txt"),
          "User-agent: *\nAllow: /\nSitemap: https://gitapp.tudonofree.com/sitemap.xml\n")

    total = sum(len(files) for _, _, files in os.walk(DIST))
    print(f"OK: {len(posts)} posts, {total} arquivos em dist/")


if __name__ == "__main__":
    build()
