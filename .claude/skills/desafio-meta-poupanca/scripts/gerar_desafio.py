#!/usr/bin/env python3
"""Gera o desafio de poupança "quadradinhos numerados" para uma meta e um ano.

Cada quadradinho numerado vale o próprio número em reais (1 = R$ 1, 2 = R$ 2...).
A pessoa guarda o valor e risca o quadradinho, na ordem que quiser.
São usados os quadradinhos de 1 a N, com N o menor número cuja soma
1 + 2 + ... + N chega à meta. Com --exato, o último quadradinho é ajustado
para que a soma seja exatamente a meta.

Saídas (na pasta --saida):
  desafio_<meta>_<ano>.png   imagem para mandar no WhatsApp (1080 x 1350)
  desafio_<meta>_<ano>.pdf   folha A4 para imprimir e riscar
  desafio_<meta>_<ano>.html  controle interativo: clica no quadradinho e ele
                             soma o que já foi guardado (salvo no navegador)

Uso:
  python3 gerar_desafio.py --meta 10000 --ano 2027 --saida ./saida
"""

import argparse
import calendar
import datetime as dt
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
COLS = 10


# ---------------------------------------------------------------- cálculo
def montar_quadradinhos(meta, exato=False):
    n = math.ceil((math.sqrt(8 * meta + 1) - 1) / 2)
    valores = list(range(1, n + 1))
    if exato:
        soma_anteriores = (n - 1) * n // 2
        valores[-1] = meta - soma_anteriores
        # o último pode repetir um valor já existente; mantém o número dele
    return valores


def resumo(meta, ano, valores):
    total = sum(valores)
    dias = 366 if calendar.isleap(ano) else 365
    semanas = dias / 7
    return {
        "meta": meta,
        "ano": ano,
        "quadradinhos": len(valores),
        "total": total,
        "por_mes": total / 12,
        "por_semana": total / semanas,
        "por_dia": total / dias,
        "quadradinhos_por_semana": len(valores) / semanas,
    }


def brl(v, casas=0):
    s = f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def titulo_meta(meta):
    if meta % 1000 == 0:
        return f"META {meta // 1000} MIL"
    return f"META {brl(meta)}"


def fonte(tam, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, nome), tam)


# ---------------------------------------------------------------- PNG
def gerar_png(caminho, meta, ano, valores, info):
    W, H = 1080, 1350
    img = Image.new("RGB", (W, H), "#FAF7F2")
    d = ImageDraw.Draw(img)

    def centro(txt, y, f, cor="#1F1F1F"):
        w = d.textlength(txt, font=f)
        d.text(((W - w) / 2, y), txt, font=f, fill=cor)

    centro(titulo_meta(meta), 50, fonte(84, True))
    centro(f"PARA {ano}", 150, fonte(56, True), "#B4535A")

    linhas = math.ceil((len(valores) + 1) / COLS)  # +1 = célula da meta
    margem = 60
    topo = 240
    base = H - 150
    cw = (W - 2 * margem) / COLS
    ch = min(cw * 0.62, (base - topo) / linhas)
    f_num = fonte(int(ch * 0.48))

    for i, v in enumerate(valores):
        r, c = divmod(i, COLS)
        x0, y0 = margem + c * cw, topo + r * ch
        d.rectangle([x0, y0, x0 + cw, y0 + ch], outline="#8A8A8A", width=2, fill="white")
        t = str(v)
        tw = d.textlength(t, font=f_num)
        d.text((x0 + (cw - tw) / 2, y0 + ch * 0.22), t, font=f_num, fill="#222")

    # célula "META ALCANÇADA!" ocupando o resto da última linha
    i = len(valores)
    r, c = divmod(i, COLS)
    x0, y0 = margem + c * cw, topo + r * ch
    x1 = margem + COLS * cw
    d.rectangle([x0, y0, x1, y0 + ch], outline="#8A8A8A", width=2, fill="#F5C518")
    f_ok = fonte(int(ch * 0.45), True)
    t = "META ALCANÇADA!"
    while d.textlength(t, font=f_ok) > (x1 - x0) - 10 and f_ok.size > 10:
        f_ok = fonte(f_ok.size - 2, True)
    tw = d.textlength(t, font=f_ok)
    d.text((x0 + (x1 - x0 - tw) / 2, y0 + (ch - f_ok.size) / 2 - 2), t, font=f_ok, fill="#7A1F1F")

    y = topo + linhas * ch + 30
    centro(
        f"{info['quadradinhos']} quadradinhos · cada um vale o próprio número em reais",
        y, fonte(30), "#444",
    )
    centro(
        f"Total: {brl(info['total'])}  ·  ≈ {brl(info['por_mes'])}/mês  ·  ≈ {brl(info['por_semana'])}/semana",
        y + 45, fonte(30, True), "#1F1F1F",
    )
    img.save(caminho, optimize=True)


# ---------------------------------------------------------------- PDF
def gerar_pdf(caminho, meta, ano, valores, info):
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas

    pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))

    W, H = A4
    c = canvas.Canvas(caminho, pagesize=A4)
    c.setTitle(f"{titulo_meta(meta).title()} para {ano}")

    c.setFont("DVB", 30)
    c.drawCentredString(W / 2, H - 60, titulo_meta(meta))
    c.setFillColor(HexColor("#B4535A"))
    c.setFont("DVB", 20)
    c.drawCentredString(W / 2, H - 88, f"PARA {ano}")
    c.setFillColor(HexColor("#333333"))
    c.setFont("DV", 10)
    c.drawCentredString(
        W / 2, H - 108,
        "Guarde o valor do quadradinho e risque. Vale qualquer ordem. "
        "Nome: ______________________",
    )

    linhas = math.ceil((len(valores) + 1) / COLS)
    margem = 40
    topo = H - 130
    cw = (W - 2 * margem) / COLS
    ch = min(cw * 0.75, (topo - 120) / linhas)

    c.setStrokeColor(HexColor("#8A8A8A"))
    c.setLineWidth(0.8)
    for i, v in enumerate(valores):
        r, col = divmod(i, COLS)
        x, y = margem + col * cw, topo - (r + 1) * ch
        c.setFillColor(white)
        c.rect(x, y, cw, ch, stroke=1, fill=1)
        c.setFillColor(HexColor("#222222"))
        c.setFont("DV", ch * 0.42)
        c.drawCentredString(x + cw / 2, y + ch * 0.32, str(v))

    i = len(valores)
    r, col = divmod(i, COLS)
    x, y = margem + col * cw, topo - (r + 1) * ch
    largura = margem + COLS * cw - x
    c.setFillColor(HexColor("#F5C518"))
    c.rect(x, y, largura, ch, stroke=1, fill=1)
    c.setFillColor(HexColor("#7A1F1F"))
    tam = ch * 0.4
    while pdfmetrics.stringWidth("META ALCANÇADA!", "DVB", tam) > largura - 6 and tam > 5:
        tam -= 0.5
    c.setFont("DVB", tam)
    c.drawCentredString(x + largura / 2, y + ch * 0.32, "META ALCANÇADA!")

    y = topo - linhas * ch - 30
    c.setFillColor(HexColor("#1F1F1F"))
    c.setFont("DVB", 11)
    c.drawCentredString(
        W / 2, y,
        f"{info['quadradinhos']} quadradinhos = {brl(info['total'])}  ·  "
        f"≈ {brl(info['por_mes'])}/mês  ·  ≈ {brl(info['por_semana'])}/semana",
    )
    c.setFont("DV", 9)
    c.setFillColor(HexColor("#555555"))
    qs = f"{info['quadradinhos_por_semana']:.1f}".replace(".", ",")
    c.drawCentredString(W / 2, y - 16, f"Ritmo: cerca de {qs} quadradinhos por semana.")
    c.drawCentredString(
        W / 2, y - 30,
        "Dica: no mês com folga, risque os números grandes; no mês apertado, os pequenos.",
    )
    c.showPage()
    c.save()


# ---------------------------------------------------------------- HTML
HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<style>
  :root { --bg:#FAF7F2; --fg:#1F1F1F; --muted:#666; --line:#cfc9c0; --done:#2E7D5B;
          --accent:#B4535A; --gold:#F5C518; --card:#fff; }
  @media (prefers-color-scheme: dark) {
    :root { --bg:#17181a; --fg:#ececec; --muted:#a3a3a3; --line:#3a3a3a; --done:#3FA97A;
            --accent:#E08A90; --card:#222326; }
  }
  * { box-sizing: border-box; }
  body { margin:0; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
         background:var(--bg); color:var(--fg); }
  main { max-width: 720px; margin: 0 auto; padding: 20px 14px 40px; }
  h1 { margin: 0; font-size: 2rem; text-align:center; letter-spacing:.02em; }
  h2 { margin: 2px 0 16px; text-align:center; color:var(--accent); font-size:1.3rem; }
  .stats { display:grid; grid-template-columns: repeat(2, 1fr); gap:10px; margin-bottom:12px; }
  .stat { background:var(--card); border:1px solid var(--line); border-radius:10px; padding:10px 12px; }
  .stat b { display:block; font-size:1.3rem; font-variant-numeric: tabular-nums; }
  .stat span { color:var(--muted); font-size:.85rem; }
  .bar { height:14px; background:var(--line); border-radius:7px; overflow:hidden; margin:6px 0 4px; }
  .bar > div { height:100%; background:var(--done); width:0; transition: width .3s; }
  .ritmo { font-size:.9rem; color:var(--muted); margin-bottom:14px; min-height:1.2em; }
  .grid { display:grid; grid-template-columns: repeat(10, 1fr); gap:3px; }
  .cell { aspect-ratio: 1.5; border:1px solid var(--line); background:var(--card); color:var(--fg);
          border-radius:4px; font: inherit; font-size: clamp(.7rem, 2.6vw, 1rem);
          font-variant-numeric: tabular-nums; cursor:pointer; padding:0; }
  .cell.on { background:var(--done); color:#fff; border-color:var(--done); text-decoration: line-through; }
  .cell.sorteado { outline:3px solid var(--gold); outline-offset:-3px; }
  .fim { grid-column: span var(--span); background:var(--gold); color:#7A1F1F; font-weight:700;
         display:flex; align-items:center; justify-content:center; border-radius:4px;
         font-size: clamp(.6rem, 2.4vw, .95rem); text-align:center; }
  .acoes { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0; }
  button.acao { font:inherit; padding:8px 12px; border-radius:8px; border:1px solid var(--line);
                background:var(--card); color:var(--fg); cursor:pointer; }
  button.acao.primaria { background:var(--accent); color:#fff; border-color:var(--accent); }
  #sorteio { font-weight:600; }
  footer { color:var(--muted); font-size:.85rem; margin-top:18px; line-height:1.45; }
</style>
</head>
<body>
<main>
  <h1>__TITULO_META__</h1>
  <h2>PARA __ANO__</h2>

  <div class="stats">
    <div class="stat"><b id="guardado">R$ 0</b><span>já guardado</span></div>
    <div class="stat"><b id="falta">—</b><span>falta</span></div>
    <div class="stat"><b id="marcados">0</b><span>quadradinhos riscados</span></div>
    <div class="stat"><b id="pct">0%</b><span>da meta</span></div>
  </div>
  <div class="bar"><div id="barra"></div></div>
  <div class="ritmo" id="ritmo"></div>

  <div class="acoes">
    <button class="acao primaria" id="btnSortear">🎲 Sortear um quadradinho</button>
    <button class="acao" id="btnZerar">Recomeçar</button>
  </div>
  <div id="sorteio" aria-live="polite"></div>

  <div class="grid" id="grid"></div>

  <footer>
    Toque no quadradinho depois de guardar o valor dele; toque de novo para desmarcar.
    Fica salvo neste aparelho e neste navegador (não sincroniza entre celulares).
    __N__ quadradinhos somam __TOTAL__ — em média __MES__ por mês ou __SEMANA__ por semana.
  </footer>
</main>
<script>
const VALORES = __VALORES__;
const META = __META__, ANO = __ANO__, TOTAL = VALORES.reduce((a,b)=>a+b,0);
const CHAVE = "desafio-poupanca-" + META + "-" + ANO;
const brl = v => v.toLocaleString("pt-BR", {style:"currency", currency:"BRL", maximumFractionDigits:0});
let marcados = new Set(JSON.parse(localStorage.getItem(CHAVE) || "[]"));

const grid = document.getElementById("grid");
VALORES.forEach((v, i) => {
  const b = document.createElement("button");
  b.className = "cell"; b.textContent = v; b.dataset.i = i;
  b.setAttribute("aria-label", "Quadradinho " + v + " reais");
  b.onclick = () => { marcados.has(i) ? marcados.delete(i) : marcados.add(i); salvar(); };
  grid.appendChild(b);
});
const resto = 10 - (VALORES.length % 10);
const fim = document.createElement("div");
fim.className = "fim"; fim.style.setProperty("--span", resto); fim.textContent = "META ALCANÇADA!";
grid.appendChild(fim);

function salvar() { localStorage.setItem(CHAVE, JSON.stringify([...marcados])); render(); }

function render() {
  let guardado = 0;
  document.querySelectorAll(".cell").forEach(b => {
    const on = marcados.has(+b.dataset.i);
    b.classList.toggle("on", on);
    b.setAttribute("aria-pressed", on);
    if (on) guardado += VALORES[+b.dataset.i];
  });
  const pct = Math.min(100, guardado / TOTAL * 100);
  document.getElementById("guardado").textContent = brl(guardado);
  document.getElementById("falta").textContent = guardado >= TOTAL ? "🎉 nada!" : brl(TOTAL - guardado);
  document.getElementById("marcados").textContent = marcados.size + " de " + VALORES.length;
  document.getElementById("pct").textContent = pct.toFixed(1).replace(".", ",") + "%";
  document.getElementById("barra").style.width = pct + "%";

  const hoje = new Date(), ini = new Date(ANO, 0, 1), fimAno = new Date(ANO + 1, 0, 1);
  const r = document.getElementById("ritmo");
  if (hoje < ini) {
    const dias = Math.ceil((ini - hoje) / 864e5);
    r.textContent = "O desafio começa em 1º/01/" + ANO + " (faltam " + dias + " dias). Dá pra começar antes, se quiser!";
  } else if (hoje >= fimAno) {
    r.textContent = guardado >= TOTAL ? "Meta de " + ANO + " cumprida! 🎉" : "O ano acabou — faltaram " + brl(TOTAL - guardado) + ".";
  } else {
    const esperado = TOTAL * (hoje - ini) / (fimAno - ini);
    const dif = guardado - esperado;
    r.textContent = "Para estar no ritmo hoje: " + brl(esperado) + ". " +
      (dif >= 0 ? "Você está " + brl(dif) + " à frente do ritmo 💪" : "Faltam " + brl(-dif) + " pra alcançar o ritmo.");
  }
}

document.getElementById("btnSortear").onclick = () => {
  document.querySelectorAll(".sorteado").forEach(e => e.classList.remove("sorteado"));
  const livres = VALORES.map((_, i) => i).filter(i => !marcados.has(i));
  const s = document.getElementById("sorteio");
  if (!livres.length) { s.textContent = "Todos riscados! 🎉"; return; }
  const i = livres[Math.floor(Math.random() * livres.length)];
  const el = grid.querySelector('[data-i="' + i + '"]');
  el.classList.add("sorteado"); el.scrollIntoView({block:"center", behavior:"smooth"});
  s.textContent = "Sorteado: " + brl(VALORES[i]) + " — guarde e toque no quadradinho.";
};
document.getElementById("btnZerar").onclick = () => {
  if (confirm("Desmarcar todos os quadradinhos?")) { marcados.clear(); salvar(); }
};
render();
</script>
</body>
</html>
"""


def gerar_html(caminho, meta, ano, valores, info):
    t = titulo_meta(meta)
    html = (
        HTML.replace("__TITULO__", f"{t.title()} para {ano}")
        .replace("__TITULO_META__", t)
        .replace("__ANO__", str(ano))
        .replace("__VALORES__", json.dumps(valores))
        .replace("__META__", str(meta))
        .replace("__N__", str(info["quadradinhos"]))
        .replace("__TOTAL__", brl(info["total"]))
        .replace("__MES__", brl(info["por_mes"]))
        .replace("__SEMANA__", brl(info["por_semana"]))
    )
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--meta", type=int, default=10000, help="meta em reais (padrão 10000)")
    p.add_argument("--ano", type=int, default=2027, help="ano do desafio (padrão 2027)")
    p.add_argument("--exato", action="store_true",
                   help="ajusta o último quadradinho para fechar exatamente na meta")
    p.add_argument("--saida", default=".", help="pasta de saída")
    a = p.parse_args()

    if a.meta < 10:
        p.error("meta muito pequena")
    os.makedirs(a.saida, exist_ok=True)
    valores = montar_quadradinhos(a.meta, a.exato)
    info = resumo(a.meta, a.ano, valores)
    base = os.path.join(a.saida, f"desafio_{a.meta}_{a.ano}")

    gerar_png(base + ".png", a.meta, a.ano, valores, info)
    gerar_pdf(base + ".pdf", a.meta, a.ano, valores, info)
    gerar_html(base + ".html", a.meta, a.ano, valores, info)

    print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in info.items()},
                     ensure_ascii=False, indent=2))
    for ext in ("png", "pdf", "html"):
        print(f"{base}.{ext}")


if __name__ == "__main__":
    main()
