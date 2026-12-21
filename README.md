# Duquesa Semi Joias · proposta de site

Página inicial de loja na proposta **Verde**: verde da marca, dourado e tipografia Italiana, com uma abertura em vídeo do logo em ouro 3D (com botão "Pular introdução" no canto superior direito).

É um site estático, sem etapa de build. Tudo que é publicado está em `public/`.

```
public/
  index.html      página (HTML, CSS e JS no mesmo arquivo)
  media/          vídeo da abertura (abertura-2.mp4) e o quadro final (abertura-2.webp); ao trocar o vídeo, use um nome novo, porque o celular guarda a mídia por 7 dias
  img/            fotos das joias (WebP)
  fonts/          Italiana e Poppins (woff2) + fonts.css
  favicon.svg
  _headers        cache e noindex
```

## Publicar no Cloudflare Pages

1. No painel do Cloudflare: **Workers & Pages → Create → Pages → Connect to Git**.
2. Escolha o repositório `duquesa`.
3. Framework preset: **None**. Build command: deixe em branco. Build output directory: **`public`**.
4. **Save and Deploy**. Cada `git push` na branch `main` publica de novo.

Se preferir publicar como Worker, o `wrangler.jsonc` já aponta para `public/` (`npx wrangler deploy`).

## Observações

- As joias são renders 3D feitos para a proposta; troque pelas fotos reais em `public/img/` mantendo os mesmos nomes.
- Produtos, nomes e preços são ilustrativos.
- O site pede aos buscadores para não indexar (`noindex`), por ser uma proposta.
- Quem prefere menos movimento no sistema vê o site direto, sem a abertura.
