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
  desafio_<meta>_<ano>.html  página para o celular: riscar quadradinhos, ver o
                             que entrou e quanto falta, criar outras metas,
                             zerar, apagar e fazer backup (salvo no navegador)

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
# A página fica em app.html, ao lado deste script. Ela já vem com a meta pedida
# e permite criar outras metas, trocar, zerar, apagar, fazer backup e
# compartilhar ou salvar em PDF e Excel (exportar.js entra dentro da página).
def gerar_html(caminho, meta, ano, valores, info, exato=False):
    modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.html")
    with open(modelo, encoding="utf-8") as f:
        html = f.read()
    inicial = {"nome": "", "valor": meta, "ano": ano, "exato": exato}  # nome vazio: a página monta "Meta 10 mil para 2027"
    dados = json.dumps(inicial, ensure_ascii=False).replace("<", "\\u003c")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "exportar.js"), encoding="utf-8") as f:
        html = html.replace("/*__EXPORTAR__*/", f.read())
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(html.replace("__META_INICIAL__", dados))


# ---------------------------------------------------------------- site
def gerar_icone(caminho):
    """Ícone da tela de início: grade de quadradinhos, alguns riscados."""
    T = 180
    img = Image.new("RGB", (T, T), "#B4535A")
    d = ImageDraw.Draw(img)
    m, g, n = 30, 8, 3
    lado = (T - 2 * m - (n - 1) * g) / n
    riscados = {0, 2, 4, 5}
    for i in range(n * n):
        r, c = divmod(i, n)
        x0, y0 = m + c * (lado + g), m + r * (lado + g)
        cor = "#2E7D5B" if i in riscados else "#FAF7F2"
        d.rounded_rectangle([x0, y0, x0 + lado, y0 + lado], radius=8, fill=cor)
    img.save(caminho, optimize=True)


def gerar_site(pasta, meta, ano, valores, info, exato=False):
    os.makedirs(pasta, exist_ok=True)
    gerar_html(os.path.join(pasta, "index.html"), meta, ano, valores, info, exato)
    gerar_icone(os.path.join(pasta, "icon.png"))
    open(os.path.join(pasta, ".nojekyll"), "w").close()
    print(os.path.join(pasta, "index.html"))


# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--meta", type=int, default=10000, help="meta em reais (padrão 10000)")
    p.add_argument("--ano", type=int, default=2027, help="ano do desafio (padrão 2027)")
    p.add_argument("--exato", action="store_true",
                   help="ajusta o último quadradinho para fechar exatamente na meta")
    p.add_argument("--saida", default=".", help="pasta de saída")
    p.add_argument("--site", metavar="PASTA",
                   help="também monta o site para link (GitHub Pages): index.html, icon.png e .nojekyll nesta pasta")
    a = p.parse_args()

    if a.meta < 10:
        p.error("meta muito pequena")
    os.makedirs(a.saida, exist_ok=True)
    valores = montar_quadradinhos(a.meta, a.exato)
    info = resumo(a.meta, a.ano, valores)
    base = os.path.join(a.saida, f"desafio_{a.meta}_{a.ano}")

    gerar_png(base + ".png", a.meta, a.ano, valores, info)
    gerar_pdf(base + ".pdf", a.meta, a.ano, valores, info)
    gerar_html(base + ".html", a.meta, a.ano, valores, info, a.exato)

    if a.site:
        gerar_site(a.site, a.meta, a.ano, valores, info, a.exato)

    print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in info.items()},
                     ensure_ascii=False, indent=2))
    for ext in ("png", "pdf", "html"):
        print(f"{base}.{ext}")


if __name__ == "__main__":
    main()
