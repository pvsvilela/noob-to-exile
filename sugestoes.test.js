import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createHandler } from '../api/sugestoes.js';

// Simulação local. Não lê credenciais nem envia mensagens à Vercel.
const sample = { envio: 'ab'.repeat(16), categoria: 'nova', area: 'ajuda', mensagem: '  Exemplo de teste  ' };
function fixture(enabled = true) {
  const files = new Map();
  const api = createHandler({
    async put(name, data, options) {
      assert.equal(options.access, 'private');
      assert.equal(options.allowOverwrite, false);
      if (files.has(name)) throw new Error('Já existe');
      files.set(name, data);
    },
    async get(name, options) {
      assert.equal(options.access, 'private');
      return files.has(name) ? {stream: new Response(files.get(name)).body} : null;
    }
  }, enabled ? { BLOB_READ_WRITE_TOKEN: 'local' } : {});
  async function send(method, body, headers = {}) {
    const req = { method, headers: { 'content-type': 'application/json', host: 'guia.local', ...headers }, body };
    const res = { headers: {}, setHeader(k,v) { this.headers[k]=v; }, end(text) { this.body=text && JSON.parse(text); } };
    await api(req, res);
    assert.match(res.headers['Cache-Control'], /no-store/);
    return res;
  }
  return { files, send };
}

test('sem armazenamento o formulário não confirma entregas', async () => {
  const { send } = fixture(false);
  assert.deepEqual((await send('GET')).body, { formulario: null });
  assert.equal((await send('POST', sample)).statusCode, 503);
});

test('gravação privada e repetição da mesma solicitação', async () => {
  const { send, files } = fixture();
  const first = await send('POST', JSON.stringify(sample), {origin:'https://guia.local'});
  assert.equal(first.statusCode, 201);
  assert.match(first.body.protocolo, /^TE-[A-F0-9]{10}$/);
  const retry = await send('POST', sample);
  assert.equal(retry.statusCode, 200);
  assert.deepEqual(retry.body, first.body);
  assert.equal((await send('POST', {...sample, mensagem:'outra mensagem'})).statusCode, 409);
  assert.equal(files.size, 1);
  assert.equal(JSON.parse([...files.values()][0]).mensagem, sample.mensagem.trim());
  assert.deepEqual((await send('GET')).body, { formulario: 'trilha-v1' });
  assert.equal((await send('HEAD')).body, undefined);
});

test('rejeita campos inválidos, dados extras e origem externa', async () => {
  const { send, files } = fixture();
  for (const bad of [{ area:'?' }, { categoria:'arrumar' }, { apelido:'teste' }, { envio:'' }, { mensagem:' ' }, { mensagem:'a'.repeat(1601) }]) {
    assert.equal((await send('POST', { ...sample, ...bad })).statusCode, 400);
  }
  assert.equal((await send('DELETE')).statusCode, 405);
  assert.equal((await send('POST', sample, {origin:'https://exemplo.invalid'})).statusCode, 403);
  assert.equal((await send('POST', sample, {'content-length':'32768'})).statusCode, 413);
  assert.equal(files.size, 0);
});

test('limita o volume de envios nesta instância', async () => {
  const { send } = fixture();
  for (let i=0; i<60; i++) await send('POST', { ...sample, envio:i.toString(16).padStart(32,'0') });
  assert.equal((await send('POST', sample)).statusCode, 429);
});
