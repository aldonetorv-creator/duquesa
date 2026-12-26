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

## 3. Publicação automática (resolvido em 22/12/2026)

- **O problema:** o Worker ficou preso no primeiro commit (`ccc06b1`), porque não estava ligado ao GitHub. O cliente via "o vídeo antigo".
- **A correção:** o repositório foi conectado em **Workers & Pages → `duquesa` → Settings → Build**:
  - branch de produção `main`
  - build command vazio
  - deploy command `npx wrangler deploy`
  - root directory `/`
- **Confirmação:** o commit `9f6e848` gerou o check **"Workers Builds: duquesa" com sucesso**, e o site passou a servir `abertura-2.mp4` (200).
- **Daqui em diante, cada `git push` na `main` publica sozinho.**
- **Como conferir uma publicação:**
  - o commit ganha o check "Workers Builds: duquesa" no GitHub;
  - o código da página publicada mostra a mudança.
- **Atenção:** o `name` no `wrangler.jsonc` (`duquesa`) precisa continuar igual ao nome do Worker.
- **Causa de fundo:** o app **Cloudflare Workers and Pages** no GitHub só tinha acesso ao repositório `controle-gastos`. O `duquesa` foi incluído em GitHub → Settings → Applications → Cloudflare Workers and Pages → Configure. Se a publicação parar de novo, confira isso primeiro.
- **Onde se trabalha agora:** localmente, em `C:\Duquesa`. A conta `ipsiquiatra-claude` é colaboradora do repositório e envia as alterações.

## 4. Estrutura do repositório

```
public/                 o que vai ao ar
  index.html            a página inteira: HTML, CSS e JS no mesmo arquivo (~88 KB)
  media/abertura-3.mp4  vídeo da abertura, logo Brilhante em ouro (1200x1200, 6 s, 60 fps, H.264, sem áudio)
  media/abertura-3.webp último quadro do vídeo, usado se o vídeo não tocar
  media/abertura-2.*    vídeo do ícone antigo (folha e estrelas), fora de uso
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
  - `.i-word` (o nome "DUQUESA" em SVG, com gradiente dourado e um brilho animado `#gsheen`);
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

- **`brilhante.py`** é o vídeo atual (logo Brilhante). `intro.py` é o do ícone antigo e serviu de base: mesmas luzes, mesmo ouro e mesmo fundo.
- **Ferramentas:** Blender 5 como módulo Python (`pip install bpy pillow`, Python 3.13), Cycles e ffmpeg.
- **Testar quadros** (posição de 0 a 1 no vídeo, tamanho em px). Saem em `saida/b_test_*.png`:

  ```bash
  python brilhante.py test 0.5,1.0 480
  ```

- **Renderizar tudo** (tamanho, fps, primeiro e último quadro):

  ```bash
  GPU=ONEAPI python brilhante.py anim 1200 60 1 360
  ```

  São 360 quadros, cerca de 40 min numa placa Intel Arc. Quadros já prontos são pulados, então dá para parar e continuar. Sem `GPU`, usa o processador, bem mais lento. `AMOSTRAS=24` serve para testes rápidos.
- **Montar o vídeo:**

  ```bash
  ./gerar-video.sh abertura-4 b_frames 60
  ```

  Ele grava `public/media/abertura-4.mp4` e `.webp`. Depois troque os nomes no `index.html`.
- **Cena:**
  - a pedra é desenhada no código, com a mesma geometria do SVG da logo;
  - ouro `#e9b968`, girando até ficar de frente;
  - as 8 facetas cheias giram e pousam uma a uma, com um lampejo leve;
  - luz suave em degradê por cima, contraluzes quentes e uma faixa de luz que atravessa o ouro;
  - fundo verde escuro com brilho radial;
  - a câmera se aproxima até a pedra ocupar cerca de 60% do quadro.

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

## 11. Questionário do Tiago (dono da Duquesa)

- **Página escondida:** `/questionario-tiago-4f7k/` (arquivos em `public/questionario-tiago-4f7k/`). Não há link para ela no site, e o site inteiro tem `noindex`. O endereço está neste repositório público, então "escondida" quer dizer só "fora dos links".
- **Respostas:** o formulário envia para `POST /api/questionario`. O Worker (`src/worker.js`) grava cada envio no KV **`duquesa-questionario`** (binding `RESPOSTAS`), com a chave `resposta:<data e hora>:<código>`. Vale o envio mais recente.
- **Ler as respostas:** painel da Cloudflare → Storage & databases → Workers KV → `duquesa-questionario`. Não há rota que devolva respostas pela internet, de propósito.
- **Rascunho:** fica no `localStorage` do aparelho de quem responde (`duquesa-questionario-v1`).
- **Testar localmente:** `npx wrangler dev` (o KV é simulado em `.wrangler/`); `npx wrangler kv key list --binding RESPOSTAS --local`.
- As perguntas são as mesmas do documento "Questionário para o site da Duquesa" (Claude Docs).
