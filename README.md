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
fontes/abertura/  roteiro do Blender que gera o vídeo da abertura
fontes/testes/    testes com Playwright (desktop, celular e gravação)
```

## Publicação (Cloudflare Worker)

O site está no ar como Worker **duquesa**: https://duquesa.aldonetorv.workers.dev

No painel: **Workers & Pages → duquesa → Settings → Build**. Ligue o repositório `duquesa` com:
- branch de produção `main`
- build command vazio
- deploy command `npx wrangler deploy`
- root directory `/`

Com isso, cada `git push` na `main` publica de novo.

Situação atual, histórico e como continuar: veja **[PASSAGEM.md](PASSAGEM.md)**.

## Observações

- As joias são renders 3D feitos para a proposta; troque pelas fotos reais em `public/img/` mantendo os mesmos nomes.
- Produtos, nomes e preços são ilustrativos.
- O site pede aos buscadores para não indexar (`noindex`), por ser uma proposta.
- Quem prefere menos movimento no sistema vê o site direto, sem a abertura.
