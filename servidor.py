"""Servidor do Exilinho. Execute com Python 3.10 ou superior."""
import argparse
import json
import os
import re
import secrets
import sqlite3
import threading
from contextlib import closing
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parent
CATEGORIAS = {"melhoria": "Melhoria", "nova": "Nova seção", "correcao": "Correção", "outra": "Outra ideia"}
AREAS = {"geral": "Guia em geral", "inicio": "Início", "campanha": "Campanha", "atlas": "Atlas",
         "builds": "Builds", "craft": "Craft", "personagem": "Meu personagem", "ajuda": "Ajuda"}
API = "/api/sugestoes"


class Caixa:
    """Apenas o dono do computador lê a caixa. Nenhuma rota expõe os registros."""

    def __init__(self, pasta):
        self.pasta = pasta
        self.trava = threading.Lock()
        pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.banco = pasta / "sugestoes.sqlite3"
        self.pagina = pasta / "caixa.html"
        with closing(sqlite3.connect(self.banco)) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS sugestoes (
                envio TEXT PRIMARY KEY, recibo TEXT NOT NULL UNIQUE, data TEXT DEFAULT CURRENT_TIMESTAMP,
                categoria TEXT NOT NULL, area TEXT NOT NULL, mensagem TEXT NOT NULL)""")
            db.execute("CREATE INDEX IF NOT EXISTS por_data ON sugestoes(data)")
            self.exportar(db)

    def exportar(self, db):
        # Escreve uma cópia legível e privada. Só troca o arquivo ao concluir.
        temp = self.pagina.with_suffix(".tmp")
        total = db.execute("SELECT count(*) FROM sugestoes").fetchone()[0]
        # Reutiliza as fontes incorporadas, inclusive quando a caixa é aberta sem conexão.
        fontes = (SITE / "index.html").read_text(encoding="utf-8").partition('<style id="nxType">')[2].partition("</style>")[0]
        with temp.open("w", encoding="utf-8") as out:
            out.write("""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Caixa de sugestões · Exilinho</title>
<style>""")
            out.write(fontes)
            out.write("""
*{box-sizing:border-box}body{margin:0 auto;padding:36px 20px;max-width:850px;color:#f6efdf;background:#0e1619;font:16px/1.55 "Exo 2",system-ui}
h1{font:600 38px "Texturina",Georgia;margin:8px 0 20px}small{color:#efc684;font-weight:bold;letter-spacing:.08em}
article{background:#17272b;border:1px solid #394d50;padding:22px;border-radius:4px;margin-top:18px}
p{white-space:pre-wrap;overflow-wrap:anywhere;margin:13px 0 0}span{font-size:13px;color:#b1c4c4;display:block}
b{color:#97ddd0}input{width:100%;border:1px solid #536669;background:#142226;color:#fff;font:inherit;padding:10px;border-radius:5px;margin:16px 0}
</style><small>Exilinho · USO PRIVADO</small><h1>Sugestões da comunidade</h1>
<span>As mais recentes aparecem primeiro. Reabra este arquivo para ver novos envios.</span>
<input type="search" aria-label="Buscar sugestões" placeholder="Buscar por assunto, área, texto ou protocolo">
<strong id="total">""")
            out.write(f"{total} sugestões</strong>")
            if not total:
                out.write("<article>Sua caixa está vazia. Os envios recebidos pelo servidor vão aparecer aqui.</article>")
            for ref, data, cat, area, msg in db.execute(
                "SELECT recibo,strftime('%d/%m/%Y às %H:%M',data),categoria,area,mensagem FROM sugestoes ORDER BY rowid DESC"
            ):
                out.write(f"<article><b>{CATEGORIAS[cat]} · {AREAS[area]}</b><span>{data} UTC · {escape(ref)}</span>"
                          f"<p>{escape(msg)}</p></article>")
            out.write("""<script>
const entries=document.querySelectorAll('article:has(b)');
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
function exibir(texto){
 let n=0;
 for(const item of entries){
  item.hidden=!norm(item.textContent).includes(norm(texto.trim()));
  if(!item.hidden)n++;
 }
 document.getElementById('total').textContent=n+(n===1?' sugestão':' sugestões');
}
document.querySelector('input').addEventListener('input',e=>exibir(e.target.value));
exibir('');
</script></html>""")
        temp.replace(self.pagina)

    def gravar(self, envio, cat, area, mensagem):
        with self.trava, closing(sqlite3.connect(self.banco)) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")
                registro = db.execute(
                    "SELECT recibo,categoria,area,mensagem FROM sugestoes WHERE envio=?", (envio,)
                ).fetchone()
                if registro:
                    if registro[1:] != (cat, area, mensagem):
                        return 409, {"erro": "Este envio já foi usado. Revise sua mensagem."}
                    ref = registro[0]
                else:
                    # Limite do projeto, sem guardar identificadores dos visitantes.
                    recentes = db.execute(
                        "SELECT count(*) FROM sugestoes WHERE data > datetime('now','-60 seconds')"
                    ).fetchone()[0]
                    if recentes >= 60:
                        return 429, {"erro": "Aguarde um minuto para enviar uma sugestão."}
                    ref = "TE-" + secrets.token_hex(5).upper()
                    db.execute(
                        "INSERT INTO sugestoes(envio,recibo,categoria,area,mensagem) VALUES(?,?,?,?,?)",
                        (envio, ref, cat, area, mensagem)
                    )
            self.exportar(db)
            return (200 if registro else 201), {"protocolo": ref}


class Guia(BaseHTTPRequestHandler):
    server_version = "Exilinho/1.0"

    def setup(self):
        super().setup()
        self.connection.settimeout(12)

    def log_message(self, fmt, *args):
        # Não gravar IP, parâmetros ou conteúdo das mensagens em logs.
        pass

    def responder(self, status, body):
        if isinstance(body, bytes):
            tipo = "text/html"
        else:
            tipo = "application/json"
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/index.html"):
            self.responder(200, (SITE / "index.html").read_bytes())
        elif path == API:
            self.responder(200, {"formulario": "trilha-v1"})
        else:
            self.responder(404, {"erro": "Página não encontrada."})

    do_HEAD = do_GET

    def do_POST(self):
        if urlsplit(self.path).path != API:
            return self.responder(404, {"erro": "Página não encontrada."})
        if self.headers.get_content_type() != "application/json" or self.headers.get("Sec-Fetch-Site") == "cross-site":
            return self.responder(403, {"erro": "Envie pelo formulário do guia."})
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 16384:
                return self.responder(413, {"erro": "Confira o tamanho da mensagem."})
            obj = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            if not isinstance(obj, dict) or set(obj) != {"envio","categoria","area","mensagem"}:
                raise ValueError
            if any(not isinstance(x, str) for x in obj.values()):
                raise ValueError
            msg = obj["mensagem"].strip()
            if not re.fullmatch("[a-f0-9]{32}", obj["envio"]) or obj["categoria"] not in CATEGORIAS or obj["area"] not in AREAS:
                raise ValueError
            if not 1 <= len(msg) <= 1600 or re.search(r"[\x00-\x08\x0b-\x1f\x7f]", msg):
                raise ValueError
            msg.encode("utf-8")
        except (ValueError, RecursionError, TimeoutError):
            return self.responder(400, {"erro": "Confira a categoria, a área e o texto da sugestão."})
        try:
            self.responder(*self.server.caixa.gravar(obj["envio"], obj["categoria"], obj["area"], msg))
        except (ConnectionError, TimeoutError):
            return
        except (OSError, sqlite3.Error):
            self.responder(503, {"erro": "Não foi possível confirmar o recebimento. Tente novamente."})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int, default=3000)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--caixa", type=Path, default=SITE.parent / "caixa-trilha")
    args = parser.parse_args()
    os.umask(0o077)
    with ThreadingHTTPServer((args.host, args.porta), Guia) as servidor:
        servidor.caixa = Caixa(args.caixa.resolve())
        print(f"Exilinho em {args.host}:{args.porta}. Caixa privada em {servidor.caixa.pagina}", flush=True)
        servidor.serve_forever()


if __name__ == "__main__":
    main()
