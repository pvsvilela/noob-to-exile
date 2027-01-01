import { get, put } from '@vercel/blob';

const areas = new Set(['geral','inicio','campanha','atlas','builds','craft','personagem','ajuda']);
const categories = new Set(['melhoria','nova','correcao','outra']);
const maxBytes = 16384;
const noStorage = { erro: 'O recebimento de sugestões ainda não está disponível.' };

function validated(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body) || Object.keys(body).length !== 4) return;
  const { envio, categoria, area, mensagem } = body;
  if (typeof envio !== 'string' || !/^[a-f0-9]{32}$/.test(envio)) return;
  if (!categories.has(categoria) || !areas.has(area) || typeof mensagem !== 'string') return;
  const text = mensagem.trim();
  if (!text || text.length > 1600 || /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(text)) return;
  return { envio, categoria, area, mensagem: text };
}

// A caixa não tem endpoint de listagem. A leitura privada só confirma um reenvio.
async function store(record, storage) {
  const codigo = 'TE-' + record.envio.slice(0, 10).toUpperCase();
  const filename = `sugestoes/${codigo}-${record.envio.slice(10)}.json`;
  const row = { protocolo: codigo, data: new Date().toISOString(), ...record };
  try {
    await storage.put(filename, JSON.stringify(row, null, 2), {
      access: 'private', contentType: 'application/json', addRandomSuffix: false, allowOverwrite: false
    });
    return [201, { protocolo: codigo }];
  } catch (error) {
    // Se a resposta anterior se perdeu, não crie uma segunda mensagem.
    const file = await storage.get(filename, { access: 'private', useCache: false });
    if (!file?.stream) throw error;
    const saved = await new Response(file.stream).json();
    const same = Object.keys(record).every(k => saved[k] === record[k]);
    if (!same) return [409, { erro: 'Este envio já foi utilizado.' }];
    return [200, { protocolo: saved.protocolo }];
  }
}

// Limite local por instância. Regras adicionais podem ser aplicadas no Firewall da Vercel.
export function createHandler(storage, env) {
  let until = 0, count = 0;
  return async function handler(req, res) {
    const reply = (status, data) => {
      res.statusCode = status;
      res.setHeader('Content-Type', 'application/json; charset=utf-8');
      res.setHeader('Cache-Control', 'private, no-store');
      res.setHeader('X-Content-Type-Options', 'nosniff');
      res.end(req.method === 'HEAD' ? undefined : JSON.stringify(data));
    };
    const enabled = Boolean(env.BLOB_READ_WRITE_TOKEN || (env.BLOB_STORE_ID && env.VERCEL_OIDC_TOKEN));
    if (req.method === 'GET' || req.method === 'HEAD') {
      return reply(200, { formulario: enabled ? 'trilha-v1' : null });
    }
    if (req.method !== 'POST') {
      res.setHeader('Allow', 'GET, HEAD, POST');
      return reply(405, { erro: 'Método inválido.' });
    }
    if (!enabled) return reply(503, noStorage);
    const h = req.headers;
    const media = h['content-type']?.split(';')[0].trim().toLowerCase();
    if (media !== 'application/json' || h['sec-fetch-site'] === 'cross-site' ||
        (h.origin && URL.parse(h.origin)?.host !== h.host)) {
      return reply(403, { erro: 'Use o formulário do guia.' });
    }
    if (Number(h['content-length']) > maxBytes) return reply(413, { erro: 'Mensagem grande demais.' });
    let record;
    try {
      const body = req.body;
      const raw = typeof body === 'string' ? body : JSON.stringify(body);
      if (raw && Buffer.byteLength(raw) > maxBytes) return reply(413, { erro: 'Mensagem grande demais.' });
      record = validated(typeof body === 'string' ? JSON.parse(body) : body);
    } catch { /* JSON inválido */ }
    if (!record) return reply(400, { erro: 'Confira os campos da sugestão.' });
    const now = Date.now();
    if (now >= until) { until = now + 60000; count = 0; }
    if (count >= 60) {
      res.setHeader('Retry-After', String(Math.ceil((until - now) / 1000)));
      return reply(429, { erro: 'Aguarde um minuto e tente novamente.' });
    }
    count++;
    try {
      return reply(...await store(record, storage));
    } catch {
      return reply(503, { erro: 'Não foi possível confirmar o recebimento.' });
    }
  };
}

export default createHandler({ get, put }, process.env);
