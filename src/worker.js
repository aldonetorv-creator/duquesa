// Worker do site Duquesa.
// Quase tudo é arquivo estático de public/. Só /api/* passa por aqui (ver run_worker_first no wrangler.jsonc).
// POST /api/questionario guarda as respostas do questionário no KV RESPOSTAS. Não há rota que devolva respostas:
// elas são lidas no painel da Cloudflare (Storage & databases → Workers KV → duquesa-questionario).

const MAX = 200_000; // bytes por envio

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' },
  });

export default {
  async fetch(req, env) {
    const url = new URL(req.url);

    if (url.pathname === '/api/questionario') {
      if (req.method !== 'POST') return json({ ok: false, erro: 'Use POST.' }, 405);
      const body = await req.text();
      if (body.length > MAX) return json({ ok: false, erro: 'Envio grande demais.' }, 413);

      let data;
      try { data = JSON.parse(body); } catch { return json({ ok: false, erro: 'Formato inválido.' }, 400); }
      if (!data || typeof data !== 'object' || typeof data.respostas !== 'object') return json({ ok: false, erro: 'Formato inválido.' }, 400);
      if (data.site) return json({ ok: true }); // campo-armadilha para robôs: finge sucesso e não grava

      const recebido = new Date().toISOString();
      const key = `resposta:${recebido}:${crypto.randomUUID().slice(0, 8)}`;
      const registro = {
        recebido,
        nome: String(data.nome || '').slice(0, 200),
        respondidas: Number(data.respondidas) || 0,
        total: Number(data.total) || 0,
        respostas: data.respostas,
      };
      await env.RESPOSTAS.put(key, JSON.stringify(registro, null, 2), {
        metadata: { recebido, nome: registro.nome, respondidas: registro.respondidas },
      });
      return json({ ok: true, recebido });
    }

    if (url.pathname.startsWith('/api/')) return json({ ok: false, erro: 'Não encontrado.' }, 404);
    return env.ASSETS.fetch(req);
  },
};
