# Passagem de trabalho · site Duquesa

Documento para quem continua este projeto. Escrito ao fim da conversa na nuvem que criou o site, em 22/12/2026.

## 1. O que é

- **O que é:** página inicial de loja da **Duquesa Semi Joias** (Instagram `@duqsaa_`). É uma **proposta de site**, não a loja real.
- **Estilo pedido pelo cliente:** "clássico, chique, atemporal e de extremo bom gosto". Animações sim, mas sem nada cafona ou exagerado.
- **Escolha do cliente:** de três propostas (Marfim, Verde e Blush), ficou com a **Verde**.
  - Cores: verde da marca `#1C2F23`, verde médio `#3E6246`, dourado `#D8C08E` e texto claro `#EEF0EA`.
  - Fontes: Italiana nos títulos e Poppins no texto.
- **Abertura:** o cliente pediu uma introdução "icônica, inspirada na Apple, sofisticada", com o logo e a opção de pular no canto superior direito.
  - Ela foi feita com um vídeo do ícone em ouro 3D, o nome da marca entrando com um brilho e o botão "Pular introdução" com um anel de progresso.
- **Regras que valem até agora:**
  - O site diz que é uma proposta.
  - Produtos, nomes e preços são **ilustrativos** e marcados como tal.
  - **Não** há checkout, pagamento nem formulário que colete dados de verdade.
  - O site está com `noindex`.
  - As joias são renders 3D feitos para a proposta, não fotos reais.

## 2. Onde está

- **Repositório:** `aldonetorv-creator/duquesa` (público), branch `main`.
- **Site publicado:** Cloudflare **Worker** `duquesa`, no endereço https://duquesa.aldonetorv.workers.dev
- **Arquivos publicados:** tudo que vai ao ar está em `public/`. Não há etapa de build. O `wrangler.jsonc` aponta para `./public`.

## 3. Problema em aberto (prioridade)

**O Worker não atualiza com os envios ao GitHub.** Situação conferida em 22/12/2026:

- O site no ar é **exatamente o primeiro commit** (`ccc06b1`), anterior ao vídeo 3D. Por isso o cliente "vê o antigo".
- `/media/abertura.mp4` e `/media/abertura-2.mp4` respondem 404 no site publicado.
- O GitHub não mostra **nenhum** registro da Cloudflare em nenhum commit: nenhum check run, status ou deployment. Os únicos check suites são de outros apps (render, claude, expo).
- Conclusão: o Worker foi publicado uma vez e **não está ligado ao repositório para publicar a cada envio**.

**Como resolver** (no painel da Cloudflare, com o login do cliente):

1. Abra **Workers & Pages → `duquesa` → Settings → Build**.
2. Em Git repository, clique em **Connect** e escolha `aldonetorv-creator/duquesa`.
   - Se o GitHub pedir permissão para o app "Cloudflare Workers and Pages", libere o repositório `duquesa`.
   - Essa permissão fica em GitHub → Settings → Applications → Cloudflare Workers and Pages → Configure.
3. Configure assim:
   - Branch de produção: `main`
   - Build command: vazio
   - Deploy command: `npx wrangler deploy`
   - Root directory: `/`
4. O `name` no `wrangler.jsonc` é `duquesa`, igual ao nome do Worker. O Workers Builds exige que sejam iguais.
5. Publique o commit mais recente da `main`. Se não houver botão para isso, um novo `git push` dispara o build.

**Como conferir que deu certo:**

- O código da página publicada deve conter `abertura-2.mp4`.
- `https://duquesa.aldonetorv.workers.dev/media/abertura-2.mp4` deve responder 200, com 596.891 bytes.
- No GitHub, o commit deve ganhar um check da Cloudflare.

## 4. Estrutura do repositório

```
public/                 o que vai ao ar
  index.html            a página inteira: HTML, CSS e JS no mesmo arquivo (~88 KB)
  media/abertura-2.mp4  vídeo da abertura (960x960, 6 s, 30 fps, H.264, sem áudio)
  media/abertura-2.webp último quadro do vídeo, usado se o vídeo não tocar
  img/*.webp            renders das joias
  fonts/ + fonts.css    Italiana e Poppins 300/400/500 (woff2, locais)
  favicon.svg           ícone dourado sobre o verde
  _headers              noindex, nosniff e cache (fontes 1 ano; img e media 7 dias)
wrangler.jsonc          Worker "duquesa", assets em ./public
fontes/abertura/        como refazer o vídeo 3D (Blender)
fontes/testes/          testes com Playwright (desktop, celular e gravação da abertura)
```

**`public/index.html` é a fonte da verdade.** As edições devem ser feitas direto nele. O gerador original juntava as peças a partir do arquivo das três propostas. Esse arquivo ficou na nuvem e não está no repositório.

## 5. Como a abertura funciona (dentro de `index.html`)

- **Antes de pintar a tela:** um script no `<head>` põe `intro-show` e `intro-lock` no `<html>`. Quem tem "reduzir movimento" ligado no sistema vê o site direto, sem abertura.
- **Bloco central:** `.intro` → `.i-stage` (coluna centralizada com flexbox) → três partes:
  - `.i-media` (vídeo e imagem final, com máscara circular);
  - `.i-word` (o nome "DUQUESA SEMI JOIAS" em SVG, com gradiente dourado e um brilho animado `#gsheen`);
  - `.i-tag` ("Joias para todos os momentos.").
- **Tamanho:** tudo depende da variável `--st`.
  - Desktop: `min(56vh, 40vw, 520px)`
  - Retrato: `min(92vw, 54vh, 560px)`
  - Tela baixa (até 500 px de altura): a frase some.
- **Fundo:** `--ib` é `#020c05`, a mesma cor da borda do vídeo. Assim a máscara circular não deixa um anel visível. Se o vídeo mudar, essa cor precisa ser conferida de novo.
- **Tempos** (no JS, procure `/* ---------- abertura ---------- */`):
  - o nome entra aos 3,7 s;
  - a abertura termina aos 6,9 s;
  - limite máximo de 14 s.
- **Se o vídeo não tocar** (erro ou 3,2 s sem começar), entra a imagem final.
- **Controles:**
  - Esc e o botão "Pular introdução" encerram a abertura.
  - "Rever a abertura", no rodapé, toca de novo.
  - Durante a abertura o site fica `inert`.
- **Centralização:** **não** volte a usar `position:absolute` + `translate(-50%,-50%)` dentro de um pai `display:grid`. No Safari do iPhone isso deslocava a abertura. Hoje a centralização é feita com flexbox.

## 6. Atenção ao cache

`_headers` manda o navegador guardar `/media/*` e `/img/*` por **7 dias**.

- **Ao trocar um vídeo ou imagem, use um nome novo** (`abertura-3.mp4`, …) e atualize as referências em `index.html`.
- Com o mesmo nome, o celular continua mostrando a versão antiga. Isso já aconteceu uma vez.

## 7. Ajustes de celular já feitos

- Topo (hero) com véu mais escuro e sombra no texto, para ler por cima das correntes.
- A dica "Passe o cursor…" fica escondida até 860 px.
- Lista "As linhas" compacta: miniatura de 76 px, sem a seta.
- Botão "+" redondo nos cards de produto até 700 px.
- Rodapé em coluna; aviso "foi para a sacola" respeita a área segura do iPhone.
- Testado no Chromium em iPhone 15 Pro (393 px) e Android (360 px), sem rolagem lateral nem erros. **Não foi testado no Safari de verdade.**

## 8. Refazer o vídeo da abertura (`fontes/abertura/`)

- **Ferramentas:** Blender 5 como módulo Python (`pip install bpy`, Python 3.13), Cycles na CPU e ffmpeg.
- **Peças:** `pecas/*.svg` são a folha e as 4 estrelas do ícone, extraídas do SVG da marca.
  - O arquivo da marca desenha **cada forma duas vezes**, uma sobre a outra. O script descarta a cópia, senão as estrelas saem pretas.
- **Testar um quadro:**

  ```bash
  python intro.py test 180 480
  ```

  O resultado sai em `saida/test_0180.png`.
- **Renderizar tudo:**

  ```bash
  python intro.py anim 1 960
  ```

  São 180 quadros, cerca de 27 min em 4 núcleos.
- **Montar o vídeo:**

  ```bash
  ./gerar-video.sh abertura-3
  ```

  Ele grava `public/media/abertura-3.mp4` e `.webp`. Depois troque os nomes no `index.html`.
- **Cena:**
  - ícone dourado `#e9b968` (metal com rugosidade 0,26), girando de -42° até 0;
  - luz suave em degradê por cima, contraluzes quentes e uma faixa de luz que atravessa o ouro;
  - estrelas surgindo com um leve brilho;
  - fundo verde escuro com brilho radial;
  - a câmera se aproxima até o ícone ocupar cerca de 60% do quadro.

## 9. Testes (`fontes/testes/`)

Sirva `public/` na raiz do repositório:

```bash
python3 -m http.server 8080 -d public
```

Depois rode um destes:

- Abertura no desktop, linha do tempo e botões:

  ```bash
  node fontes/testes/abertura-desktop.js
  ```

- Abertura e página no iPhone e no Android:

  ```bash
  node fontes/testes/celular.js
  ```

- Gravação da abertura num celular (gera `saida/abertura-celular.mp4`):

  ```bash
  node fontes/testes/gravar-celular.js
  ```

Para testar o site publicado, ponha o endereço antes do comando:

```bash
BASE=https://duquesa.aldonetorv.workers.dev/ node fontes/testes/celular.js
```

Os testes precisam de `playwright` com Chromium. A gravação usa `--force-device-scale-factor=2` para sair em 2x.

## 10. Preferências do cliente

- Fala português do Brasil. Prefere respostas diretas e curtas.
- Gosta de **ver capturas antes** de algo ser publicado.
- Quer elegância e sofisticação, com animações sutis.
- Já criou o repositório. Não quer que se criem repositórios ou ambientes novos sem necessidade.
