# GitApp — Tudo no Free.com

Site estático de comparativos: aplicativos gratuitos e open source do GitHub
lado a lado com o software pago que cada um substitui — com link para o app
original e para o código no GitHub.

- **Site:** https://gitapp.tudonofree.com
- **Hospedagem:** Cloudflare Pages (pasta `dist/`, sem build no servidor)
- **Conteúdo:** `content/posts.json` (13 comparativos publicados em 09/12/2026)

## Como o site é feito

- `content/posts.json` — todos os comparativos (título, resumo, preço do pago,
  links do GitHub/download, licença, recursos, como começar, avisos).
- `assets/style.css` — identidade visual (grafite + verde neon).
- `assets/logo.svg` — logomarca (G com circuitos).
- `build.py` — gerador: lê `content/posts.json` e gera o site em `dist/`.
- `dist/` — site pronto, versionado de propósito: o Cloudflare Pages serve
  essa pasta direto, sem comando de build.

## Como atualizar (modelo via GitHub)

1. Edite `content/posts.json` para adicionar ou corrigir um comparativo.
   Campos de cada post: `slug`, `title`, `short`, `category`, `date`,
   `summary`, `body`, `paid` (name, price, savings, url, features),
   `free` (name, github, download, license, features), `howto`,
   `warning`, `tags`, `stars`, `language`.
2. Rode `python3 build.py` para regenerar `dist/`.
3. Commit + push na branch `main` — o Cloudflare Pages publica
   automaticamente a cada push.

## Carrossel da home (Top 10)

- Por padrão mostra os 10 comparativos com mais estrelas no GitHub (campo `stars`).
- Para escolher manualmente, adicione em `content/posts.json` → `site.carrossel`
  uma lista de slugs na ordem desejada, ex.: `"carrossel": ["wsm", "rustdesk"]`.
- Cada slide é o destaque completo (título + pago × grátis) e desliza na horizontal a cada 7 s; setas ‹ › nas laterais avançam ou voltam. Pausa com o mouse em cima, no botão ❚❚ ou se o visitante
  preferir menos movimento. Clicar na imagem abre o comparativo.

## Regras do conteúdo

- Preços sempre verificados na página oficial do fornecedor; nunca inventar.
- Projeto sem licença declarada no GitHub diz "licença não declarada no
  GitHub" — nunca afirmar que é open source.
- Todo comparativo tem os 3 links: app pago, GitHub e download.
- Nunca publicar "mais lidos" sem dados reais de acesso — usar "Destaques".
