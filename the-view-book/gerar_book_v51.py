"""Book The View v5: 30 páginas 1600 x 900, inspirado no estudo do The One sem copiá-lo.

Sistema visual
- Assinatura: o símbolo oficial (as três barras do "E", com o espaçamento
  original) aparece pequeno no rótulo e no rodapé, e grande em só três
  páginas (conceito, agenda e diferenciais), sempre inteiro e longe do texto.
- Fotos inteiras, sem cantos cortados.
- Cor de destaque bronze (luzes quentes da capa), só em títulos e detalhes.
- Rótulo pequeno espaçado com traço curto, números grandes finos com
  unidade pequena e divisórias verticais, rodapé discreto sem número de página.

Uso: python3 gerar_book_v4.py <imagens_oficiais> <book_v1> <logos> <fontes> <saida.pdf>
"""
import os, sys
import numpy as np
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

OF, V1, LOGOS, FONTS, OUT = sys.argv[1:6]
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "build_tmp")
os.makedirs(TMP, exist_ok=True)
W, H, M = 1600, 900, 100

for n in ("Light", "Regular", "Medium", "SemiBold"):
    pdfmetrics.registerFont(TTFont(f"Jost-{n}", f"{FONTS}/Jost-{n}.ttf"))
L, R, MD, SB = "Jost-Light", "Jost-Regular", "Jost-Medium", "Jost-SemiBold"

def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
MARFIM, AREIA, TRAV, TAUPE, GRAF = hx("F7F5F0"), hx("ECE6DC"), hx("D7CFC2"), hx("A59D91"), hx("292A27")
NOITE, NOITE2 = hx("121C2E"), hx("1A2843")
BRONZE, BRONZE_CL = hx("8C6B40"), hx("C9A86E")
CORPO = hx("57534C")
TAUPE_ESC = hx("7A7266")   # rótulos pequenos sobre fundo claro, mais contraste
BRONZE_ESC = hx("5C4A33")
BRANCO = (1, 1, 1)
def rgb255(c): return tuple(int(v * 255) for v in c)

def of(n): return f"{OF}/c-{n}.jpg"
def nv(n): return f"{LOGOS}/nov_{n}"  # imagens novas da apresentação completa
def v1(n): return f"{V1}/b-{n}.png"
SEM_LEGENDA = 1120   # legendas gravadas nas imagens oficiais ficam abaixo desta linha

# ---------------- utilitários ----------------
_n = [0]
# preset de cor: um filtro leve igual em todas as fotos, puxando para a paleta do book
# (sombras para o azul-noite, luzes para o marfim quente, saturação um pouco menor)
PRESET = 0.20
def preset(im):
    a = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
    l = (a @ np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None]
    a = a + (l - a) * 0.12                                   # tira 12% da saturação
    sombra = np.array([18, 28, 46], dtype=np.float32) / 255   # NOITE
    luz = np.array([246, 236, 218], dtype=np.float32) / 255   # marfim quente
    tom = sombra + (luz - sombra) * l
    tom = tom + (l - (tom @ np.array([0.299, 0.587, 0.114], dtype=np.float32))[..., None])  # mantém o brilho
    a = a + (tom - a) * PRESET
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")

def pre(src):
    """Caminho de uma cópia da imagem com o preset aplicado."""
    _n[0] += 1; p = f"{TMP}/p{_n[0]:02d}.jpg"; preset(Image.open(src)).save(p, quality=94, subsampling=0); return p

def foto(c, src, x, y, w, h, box=None, fx=0.5, fy=0.5, corte=None, s=170):
    """Recorta mantendo a proporção do quadro, nunca estica. corte = tl, tr, bl ou br."""
    im = Image.open(src).convert("RGB")
    if box: im = im.crop(box)
    iw, ih = im.size; r = w / h
    if iw / ih > r:
        nw = round(ih * r); x0 = round((iw - nw) * fx); im = im.crop((x0, 0, x0 + nw, ih))
    else:
        nh = round(iw / r); y0 = round((ih - nh) * fy); im = im.crop((0, y0, iw, y0 + nh))
    _n[0] += 1; p = f"{TMP}/f{_n[0]:02d}.jpg"; preset(im).save(p, quality=94, subsampling=0)
    c.saveState()
    if corte:
        d = s * 0.62   # inclinação das hastes da logo
        pts = {"tr": [(x, y), (x + w, y), (x + w, y + h - s), (x + w - d, y + h), (x, y + h)],
               "tl": [(x, y), (x + w, y), (x + w, y + h), (x + d, y + h), (x, y + h - s)],
               "br": [(x, y), (x + w - d, y), (x + w, y + s), (x + w, y + h), (x, y + h)],
               "bl": [(x + d, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + s)]}[corte]
        pa = c.beginPath(); pa.moveTo(*pts[0])
        for q in pts[1:]: pa.lineTo(*q)
        pa.close(); c.clipPath(pa, stroke=0, fill=0)
    c.drawImage(p, x, y, w, h)
    c.restoreState()

def degrade(c, x, y, w, h, lado="baixo", forca=0.8):
    gw, gh = 400, 225
    if lado == "baixo": t = np.linspace(0, 1, gh)[:, None].repeat(gw, 1)
    elif lado == "topo": t = np.linspace(1, 0, gh)[:, None].repeat(gw, 1)
    else: t = np.linspace(1, 0, gw)[None, :].repeat(gh, 0)
    a = t ** 1.6 * forca
    im = Image.new("RGBA", (gw, gh), rgb255(NOITE) + (0,)); im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    c.drawImage(ImageReader(im), x, y, w, h, mask="auto")

def fundo(c, cor):
    c.setFillColorRGB(*cor); c.rect(0, 0, W, H, stroke=0, fill=1)

# Símbolo oficial: as três barras do "E" da logo, com o espaçamento original
# (o vão de baixo é um pouco maior que o de cima). Medidas do arquivo oficial.
SIMB = hx("756A5F")
_SW, _SH, _G1, _G2 = 751.37, 91.64, 116.45, 127.32

def barras(x, y, w):
    """Retângulos do símbolo com base em (x, y) e largura w, de cima para baixo."""
    k = w / _SW; h, g1, g2 = _SH * k, _G1 * k, _G2 * k
    return [(x, y + 2 * h + g1 + g2, w, h), (x, y + h + g2, w, h), (x, y, w, h)]

def altura_simbolo(w): return (3 * _SH + _G1 + _G2) * w / _SW

def simbolo(c, x, y, w, cor=SIMB, alfa=1):
    c.saveState(); c.setFillColorRGB(*cor); c.setFillAlpha(alfa)
    for r in barras(x, y, w): c.rect(*r, stroke=0, fill=1)
    c.restoreState()

def simbolo_painel(c, x0, x1, x, y, w, alfa=0.16):
    """Símbolo no painel claro ao lado da foto, cortado só pelas bordas do painel.
    Cada página usa posição e escala próprias, para não repetir a composição."""
    assert y >= 200, "Símbolo encostando no nome do ambiente"
    c.saveState(); pa = c.beginPath(); pa.rect(x0, 0, x1 - x0, H); c.clipPath(pa, stroke=0, fill=0)
    simbolo(c, x, y, w, cor=BRONZE, alfa=alfa); c.restoreState()

def simbolo_grande(c, x, y, w, livre, brilho=0.0, cor=None):
    """Símbolo em escala de arquitetura, só em poucas páginas.
    Regras: as três barras sempre inteiras na altura da página, só vaza pela
    lateral e nunca encosta em texto (livre = caixa de texto mais próxima)."""
    h = altura_simbolo(w)
    assert y >= 0 and y + h <= H, "Símbolo grande cortado em cima ou embaixo"
    lx0, ly0, lx1, ly1 = livre
    assert x + w <= lx0 or x >= lx1 or y + h <= ly0 or y >= ly1, "Símbolo grande atrás de texto"
    c.saveState()
    pa = c.beginPath()
    for r in barras(x, y, w): pa.rect(*r)
    c.setFillColorRGB(*(cor or NOITE2)); c.drawPath(pa, stroke=0, fill=1)
    if brilho:
        c.clipPath(pa, stroke=0, fill=0)
        g = 300; yy, xx = np.mgrid[0:g, 0:g]
        d = np.sqrt((xx - g / 2) ** 2 + (yy - g / 2) ** 2) / (g / 2)
        a = np.clip(1 - d, 0, 1) ** 1.8 * brilho
        im = Image.new("RGBA", (g, g), rgb255(BRONZE_CL) + (0,)); im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
        rr = 520
        c.drawImage(ImageReader(im), W - rr, y - rr, 2 * rr, 2 * rr, mask="auto")
    c.restoreState()

def marca_dagua(c, x, y, w, livre, escuro, lado="dir", area=(0, W)):
    """Símbolo grande e apagado, como marca d'água. Some em degradê a partir da
    borda por onde vaza. Sempre inteiro na altura e nunca atrás de texto."""
    h = altura_simbolo(w); ax0, ax1 = area
    assert 60 <= y and y + h <= H - 20, "Marca d'água cortada em cima ou embaixo"
    assert (x < ax0 < x + w) or (x < ax1 < x + w), "Marca d'água precisa vazar por uma borda"
    for lx0, ly0, lx1, ly1 in livre:
        assert x + w <= lx0 or x >= lx1 or y + h <= ly0 or y >= ly1, "Marca d'água atrás de texto"
    c.saveState()
    pa = c.beginPath(); pa.rect(ax0, 0, ax1 - ax0, H); c.clipPath(pa, stroke=0, fill=0)
    pb = c.beginPath()
    for r in barras(x, y, w): pb.rect(*r)
    c.clipPath(pb, stroke=0, fill=0)
    if escuro: c.setFillColorRGB(*hx("1B2741")); c.setFillAlpha(1)
    else: c.setFillColorRGB(*SIMB); c.setFillAlpha(0.035)
    c.rect(x - 5, y - 5, w + 10, h + 10, stroke=0, fill=1)
    c.restoreState()

def esp_txt(c, x, y, txt, cor, tam=11, esp=4, fonte=MD, alinha="esq", alfa=1):
    tam = max(tam, 14); esp = min(esp, 2.6); fonte = SB   # letras pequenas mais grossas, legíveis no celular
    if cor == TAUPE: cor = TAUPE_ESC
    alfa = max(alfa, 0.9)
    larg = pdfmetrics.stringWidth(txt, fonte, tam) + esp * (len(txt) - 1)
    if alinha == "dir": x -= larg
    elif alinha == "centro": x -= larg / 2
    c.saveState(); c.setFillColorRGB(*cor); c.setFillAlpha(alfa)
    t = c.beginText(); t.setFont(fonte, tam); t.setCharSpace(esp); t.setTextOrigin(x, y); t.textOut(txt)
    t.setCharSpace(0); c.drawText(t); c.restoreState()
    return larg

def linhas(c, x, y, ls, tam, cor, fonte=L, entre=1.22, maxw=None, alinha="esq"):
    if fonte == L and tam < 26: fonte = R    # texto corrido nunca em traço fino
    tam = max(tam, 20)                        # nada de texto corrido miúdo
    c.setFillColorRGB(*cor); c.setFont(fonte, tam)
    for i, l in enumerate(ls):
        w = pdfmetrics.stringWidth(l, fonte, tam)
        if maxw: assert w <= maxw, f"Texto vaza da caixa: {l!r} ({w:.0f} > {maxw})"
        yy = y - i * tam * entre
        if alinha == "dir": c.drawRightString(x, yy, l)
        elif alinha == "centro": c.drawCentredString(x, yy, l)
        else: c.drawString(x, yy, l)
    return y - (len(ls) - 1) * tam * entre

def marca(c, x, y, escuro=False):
    simbolo(c, x, y - 34, 26, cor=BRANCO if escuro else SIMB, alfa=0.9 if escuro else 1)

def cabeca(c, x, y, rot, titulo, escuro=False, tam=56, maxw=None):
    """Rótulo espaçado, símbolo pequeno e título fino. Devolve a linha de base da última linha."""
    esp_txt(c, x, y, rot, TAUPE if escuro else BRONZE, tam=11, esp=4)
    marca(c, x, y, escuro)
    return linhas(c, x, y - 40 - tam, titulo, tam, BRANCO if escuro else BRONZE, maxw=maxw, entre=1.14)

def corpo(c, x, y, ls, escuro=False, tam=20, maxw=None):
    return linhas(c, x, y, ls, tam, TRAV if escuro else CORPO, entre=1.6, maxw=maxw)

def numero(c, x, y, num, unid, legenda, escuro=False, tam=72, divisoria=True, pre="", maxw=300):
    cor = BRANCO if escuro else GRAF
    if divisoria:
        c.setStrokeColorRGB(*(TAUPE if escuro else TRAV)); c.setLineWidth(1); c.line(x - 30, y - 56, x - 30, y + tam * 0.78)
    xx = x
    if pre:
        c.setFillColorRGB(*(BRONZE_CL if escuro else BRONZE)); c.setFont(L, tam * 0.32); c.drawString(xx, y, pre)
        xx += pdfmetrics.stringWidth(pre, L, tam * 0.32) + 6
    c.setFillColorRGB(*cor); c.setFont(L, tam); c.drawString(xx, y, num)
    if unid:
        c.setFillColorRGB(*(BRONZE_CL if escuro else BRONZE)); c.setFont(L, tam * 0.32)
        c.drawString(xx + pdfmetrics.stringWidth(num, L, tam) + 6, y, unid)
    for i, l in enumerate(legenda if isinstance(legenda, list) else [legenda]):
        larg = esp_txt(c, x, y - 36 - i * 18, l.upper(), TRAV if escuro else CORPO, tam=10.5, esp=2.4)
        assert larg <= maxw, f"Legenda vaza: {l!r} ({larg:.0f} > {maxw})"

def legenda(c, x, y, txt, cor=BRANCO, tam=20):
    c.setFillColorRGB(*cor); c.setFont(L, tam); c.drawString(x, y, txt)

RODAPE = "BOOK DE LANÇAMENTO  ·  BAIRRO AURORA  ·  LONDRINA, PARANÁ"
def rodape(c, escuro=False, imagem=False, sobre_foto_dir=False):
    cor = BRANCO if escuro else TAUPE; a = 0.65 if escuro else 1
    simbolo(c, M, 33, 15, cor=BRANCO if escuro else SIMB, alfa=a if escuro else 1)
    esp_txt(c, M + 27, 34, RODAPE, cor, tam=9, esp=3, alfa=a)
    if imagem:
        cd = BRANCO if (escuro or sobre_foto_dir) else TAUPE
        esp_txt(c, W - M, 34, "IMAGEM ILUSTRATIVA", cd, tam=9, esp=3, alinha="dir", alfa=0.75 if cd == BRANCO else 1)

def logo(c, nome, x, y, w):
    im = Image.open(f"{LOGOS}/{nome}.png"); h = w * im.size[1] / im.size[0]
    c.drawImage(f"{LOGOS}/{nome}.png", x, y, w, h, mask="auto"); return h

cv = canvas.Canvas(OUT, pagesize=(W, H))
cv.setTitle("The View - Book de lançamento"); cv.setAuthor("DAJ Empreendimentos")
def ladrilho(c, src, x, y, w, h, titulo, rot=None, box=None, fx=0.5, fy=0.5, tam=40, direita=False):
    """Foto num quadro do mosaico, com sombra só na base para o nome do ambiente."""
    foto(c, src, x, y, w, h, box=box, fx=fx, fy=fy)
    c.saveState(); pa = c.beginPath(); pa.rect(x, y, w, h); c.clipPath(pa, stroke=0, fill=0)
    degrade(c, x, y, w, min(h, 170), "baixo", forca=0.5); c.restoreState()
    # sem rótulo pequeno: com a sombra mais leve ele não ficaria legível
    if direita: linhas(c, x + w - 40, y + 50, [titulo], tam, BRANCO, maxw=w - 80, alinha="dir")
    else: linhas(c, x + 40, y + 50, [titulo], tam, BRANCO, maxw=w - 80)

def razao(src, box=None):
    w, h = Image.open(src).size
    if box: w, h = box[2] - box[0], box[3] - box[1]
    return w / h

def galeria(c, cor, rot, titulo, itens, escuro=False, hmax=470):
    """Fotos lado a lado, todas com a mesma altura e na proporção original,
    ocupando a largura útil; nome de cada ambiente embaixo, fora da foto.
    itens: (src, box, nome)."""
    fundo(c, cor)
    cabeca(c, M, 800, rot, [titulo], escuro=escuro, tam=44)
    G = 24; rs = [razao(src, box) for src, box, nome in itens]
    h = min((W - 2 * M - G * (len(itens) - 1)) / sum(rs), hmax)
    tot = h * sum(rs) + G * (len(itens) - 1)
    x = (W - tot) / 2; y = (90 + 690) / 2 - (h - 56) / 2   # bloco foto + legenda centrado entre título e rodapé
    for (src, box, nome), r in zip(itens, rs):
        w = h * r; foto(c, src, x, y, w, h, box=box)
        assert y - 56 > 60 and y + h < 700 and x + w <= W - M + 0.5, nome
        c.setStrokeColorRGB(*(BRONZE_CL if escuro else BRONZE)); c.setLineWidth(1.2); c.line(x, y - 18, x + 28, y - 18)
        linhas(c, x, y - 50, [nome], 24, BRANCO if escuro else GRAF, fonte=R, maxw=w)
        x += w + G
    rodape(c, escuro=escuro, imagem=True)

paginas = []
def pagina(f): paginas.append(f); return f

# 01 capa
@pagina
def capa(c):
    foto(c, of("001-000"), 0, 0, W, H)
    degrade(c, 0, 0, W, 120, "baixo", forca=0.45)
    esp_txt(c, M, H - 64, "BOOK DE LANÇAMENTO", BRANCO, tam=12, esp=5)
    esp_txt(c, W - M, H - 64, "BAIRRO AURORA  ·  LONDRINA, PARANÁ", BRANCO, tam=12, esp=5, alinha="dir")
    esp_txt(c, M, 52, "COMPACTOS DE LUXO", BRANCO, tam=12, esp=5)
    esp_txt(c, W - M, 52, "ENTREGA EM DEZEMBRO DE 2030", BRANCO, tam=12, esp=5, alinha="dir")

# 02 manifesto
@pagina
def manifesto(c):
    # espelhada em relação à página 3: texto à direita, símbolo vazando pela esquerda
    fundo(c, MARFIM)
    X = 700
    marca_dagua(c, -200, 440, 560, [(X, 80, W - M, 760)], escuro=False, lado="esq")
    esp_txt(c, X, 680, "PARA O INVESTIDOR", BRONZE, tam=11, esp=4)
    marca(c, X, 680)
    T = 104
    linhas(c, X, 500, ["Um produto feito"], T, GRAF, maxw=W - M - X)
    c.setFillColorRGB(*GRAF); c.setFont(L, T); c.drawString(X, 382, "para dar ")
    c.setFillColorRGB(*BRONZE); c.drawString(X + pdfmetrics.stringWidth("para dar ", L, T), 382, "resultado")
    assert X + pdfmetrics.stringWidth("para dar resultado", L, T) < W - M
    linhas(c, X, 264, ["ao investidor."], T, GRAF, maxw=W - M - X)
    c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(X, 180, X + 80, 180)
    linhas(c, X, 124, ["Viver só, receber bem, investir melhor."], 26, CORPO, maxw=W - M - X)
    rodape(c)

# 03 conceito
@pagina
def conceito(c):
    fundo(c, NOITE)
    marca_dagua(c, 1240, 80, 420, [(M, 560, 1180, 760), (M, 290, 940, 560)], escuro=True)
    simbolo(c, M, 700, 34, cor=BRANCO, alfa=0.9)
    T = 120
    linhas(c, M, 580, ["O primeiro compacto"], T, BRANCO, maxw=1100)
    c.setFillColorRGB(*BRANCO); c.setFont(L, T); c.drawString(M, 450, "de luxo ")
    c.setFillColorRGB(*BRONZE_CL); c.drawString(M + pdfmetrics.stringWidth("de luxo ", L, T), 450, "wellness")
    assert M + pdfmetrics.stringWidth("de luxo wellness", L, T) < 940
    linhas(c, M, 320, ["de Londrina."], T, BRANCO, maxw=840)
    rodape(c, escuro=True)

# 04 arquitetura
@pagina
def arquitetura(c):
    # fachada frontal inteira, sem sombra e sem texto por cima, na proporção original
    src = of("009-053"); iw, ih = Image.open(src).size
    fundo(c, NOITE); h = W * ih / iw; c.drawImage(pre(src), 0, (H - h) / 2, W, h)

# 05 assinatura
@pagina
def assinatura(c):
    fundo(c, AREIA)
    marca_dagua(c, -110, 70, 330, [(M, 380, 700, 800)], escuro=False, lado="esq", area=(0, 760))
    foto(c, of("010-054"), 760, 0, 840, H, box=(603, 0, 1563, 1237), fy=0.4)
    y = cabeca(c, M, 720, "ARQUITETURA", ["Impressiona", "por fora."], tam=64, maxw=600)
    linhas(c, M, y - 64 * 1.14 - 10, ["Encanta", "por dentro."], 64, BRONZE_ESC, maxw=600, entre=1.14)
    rodape(c, imagem=True, sobre_foto_dir=True)


# localização: mapa ilustrativo e vista real, cada um ocupando a página
def pagina_inteira(c, src):
    """Imagem cobrindo a página sem esticar: escala única, corta só a sobra mínima."""
    iw, ih = Image.open(src).size; k = max(W / iw, H / ih); w, h = iw * k, ih * k
    c.saveState(); pa = c.beginPath(); pa.rect(0, 0, W, H); c.clipPath(pa, stroke=0, fill=0)
    c.drawImage(pre(src), (W - w) / 2, (H - h) / 2, w, h); c.restoreState()

@pagina
def mapa(c):
    # mapa inteiro encostado à esquerda, texto de localização à direita
    fundo(c, MARFIM)
    src = f"{LOGOS}/loc_mapa.jpg"; iw, ih = Image.open(src).size
    mw = 1040; mh = mw * ih / iw; my = (H - mh) / 2 + 20
    c.drawImage(pre(src), 0, my, mw, mh)
    X = 1120
    y = cabeca(c, X, my + mh - 20, "LOCALIZAÇÃO", ["Bairro Aurora,", "Londrina."], tam=50, maxw=W - M - X + 20)
    c.setStrokeColorRGB(*BRONZE); c.setLineWidth(1.2); c.line(X, y - 60, X + 44, y - 60)
    corpo(c, X, y - 110, ["Próximo ao Shopping Catuaí", "e ao Vale das Araucárias."], tam=20, maxw=W - M - X + 20)
    rodape(c, imagem=True)

@pagina
def vista_real(c):
    pagina_inteira(c, f"{LOGOS}/loc_vista_limpa.jpg")

# 06 Londrina
def londrina(c):  # removida a pedido do cliente
    foto(c, of("004-020"), 0, 0, W, H, fy=0.55)
    degrade(c, 0, 520, W, 380, "topo", forca=0.6)
    degrade(c, 0, 0, W, 520, "baixo", forca=0.8)
    cabeca(c, M, 800, "A CIDADE", ["Londrina em expansão."], escuro=True, tam=60)
    dados = [("58", "mil", ["passageiros por mês", "no aeroporto"], ""), ("1,8", "bi", ["em empresas chegando", "à cidade"], "R$"),
             ("+29", "mil", ["universitários"], ""), ("2,8", "mi", ["pessoas atendidas", "pelo HU"], "")]
    for i, (n, u, d, p) in enumerate(dados):
        numero(c, M + 30 + i * 360, 150, n, u, d, escuro=True, tam=64, divisoria=i > 0, pre=p)
    rodape(c, escuro=True, imagem=True)

# 07 empresas
def empresas(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    cabeca(c, M, 780, "POTENCIAL DA REGIÃO", ["Empresas que escolheram Londrina."], tam=56)
    itens = [("600", "TCS"), ("300", "J.Macêdo"), ("260", "Hospital Unimed"), ("132", "Shopee"),
             ("121,9", "Hospital do Câncer"), ("115", "Obramax"), ("100", "RD Saúde"), ("95", "Base industrial")]
    for i, (v, n) in enumerate(itens):
        numero(c, M + 30 + (i % 4) * 350, 470 - (i // 4) * 220, v, "mi", [n], tam=60, divisoria=(i % 4) > 0, pre="R$", maxw=300)
    esp_txt(c, M, 90, "INVESTIMENTOS ANUNCIADOS NA CIDADE", TAUPE, tam=9.5, esp=2.6)
    rodape(c)

# 08 agenda
def agenda(c):  # removida a pedido do cliente
    fundo(c, NOITE)
    simbolo_grande(c, 1140, 455, 560, livre=(M, 120, 1460, 450), brilho=0.45)
    y = cabeca(c, M, 780, "AGENDA DA CIDADE", ["Um ano inteiro de eventos."], escuro=True, tam=58)
    corpo(c, M, y - 56, ["Negócios, cultura e esporte mantêm a procura por hospedagem nos doze meses."], escuro=True, maxw=1300)
    grupos = [("Negócios", ["Congresso Brangus", "Startup Day Londrina", "ELI Summit", "Health Connect Summit"]),
              ("Cultura", ["FILO", "Festival de Música", "Londrina Matsuri", "Londrina Criativa"]),
              ("Esporte", ["Maratona de Londrina", "500 Milhas no Autódromo", "Fórmula Truck", "Copa Brasil de Vôlei"]),
              ("Festas", ["Carnaval", "Rodeio PBR", "LondriNatal", "Aniversário de Londrina"])]
    for i, (g, ev) in enumerate(grupos):
        x = M + 30 + i * 340
        if i: c.setStrokeColorRGB(*TAUPE); c.setLineWidth(1); c.line(x - 30, 150, x - 30, 440)
        linhas(c, x, 410, [g], 30, BRONZE_CL, maxw=290)
        linhas(c, x, 350, ev, 19, TRAV, entre=1.65, maxw=290)
    esp_txt(c, M, 90, "AGENDA 2026  ·  DATAS SUJEITAS A ATUALIZAÇÃO PELOS ORGANIZADORES", TAUPE, tam=9.5, esp=2.6)
    rodape(c, escuro=True)

# 09 bairro Aurora
def bairro(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    foto(c, of("008-052"), 0, 0, 960, H, fx=0.45)
    legenda(c, 40, 70, "Vista aérea real")
    y = cabeca(c, 1060, 720, "BAIRRO AURORA", ["No caminho", "do que a cidade", "tem de melhor."], tam=54, maxw=440)
    corpo(c, 1060, y - 90, ["Terreno de esquina, entre a", "Gleba Palhano e a região do", "Shopping Catuaí."], maxw=440)
    rodape(c, imagem=False)

# 10 vizinhança
def vizinhanca(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    c.setFillColorRGB(*AREIA); c.rect(0, 0, W, 360, stroke=0, fill=1)
    cabeca(c, M, 790, "VIZINHANÇA", ["Compras, saúde e gastronomia por perto."], tam=54)
    foto(c, v1("008-013"), M, 130, 860, 460)
    foto(c, v1("008-014"), M + 890, 130, 510, 460)
    legenda(c, M + 24, 156, "Catuaí, Muffato e Hospital Unimed")
    legenda(c, M + 914, 156, "Vale das Araucárias")
    rodape(c)

# 11 chegada
def entrada(c):  # removida a pedido do cliente
    # foto vertical quase na proporção original; nome no canto inferior do painel
    fundo(c, MARFIM)
    foto(c, of("013-068"), 0, 0, 880, H, box=(551, 0, 1647, SEM_LEGENDA))
    simbolo_painel(c, 880, W, 1230, H - 80 - altura_simbolo(560), 560, alfa=0.13)
    esp_txt(c, 940, 62 + 44 + 30, "TÉRREO", BRONZE)
    linhas(c, 940, 62, ["Entrada"], 44, BRONZE, maxw=560)

@pagina
def conveniencia(c):
    fundo(c, AREIA)
    foto(c, of("018-073"), 820, 0, 780, H, box=(380, 0, 1560, 1237))
    simbolo_painel(c, 0, 820, M, H - 110 - altura_simbolo(220), 220, alfa=0.22)
    esp_txt(c, M, 62 + 44 + 30, "TÉRREO", BRONZE)
    linhas(c, M, 62, ["Mercado 24 horas"], 44, BRONZE, maxw=680)


@pagina
def recepcao(c):
    ladrilho(c, of("014-069"), 0, 0, W, H, "Recepção e saguão", box=(0, 0, 2200, SEM_LEGENDA), fx=0.6, tam=44)

# 12 hospitalidade
def hospitalidade(c):  # juntada a outra página
    foto(c, of("014-069"), 0, 0, W, H, box=(0, 0, 2200, SEM_LEGENDA))
    degrade(c, 0, 0, W, 440, "baixo", forca=0.85)
    cabeca(c, M, 240, "TÉRREO", ["Recepção e saguão"], escuro=True, tam=64, maxw=1300)
    rodape(c, escuro=True, imagem=True)

# 13 conveniência
@pagina
def praticidade(c):
    galeria(c, MARFIM, "TÉRREO", "Praticidade", [
        (nv("lavanderia.jpg"), None, "Lavanderia"), (nv("delivery.jpg"), None, "Delivery room")])

# 14 lazer
@pagina
def area_piscina(c):
    ladrilho(c, of("020-075"), 0, 0, W, H, "Área da piscina", tam=44)

@pagina
def agua(c):
    galeria(c, MARFIM, "TÉRREO", "Água e sol", [
        (nv("piscina.jpg"), None, "Piscina coberta aquecida"), (of("021-076"), None, "Deck")])

# 16 área da piscina e deck
def deck(c):  # juntada a outra página
    fundo(c, MARFIM)
    c.setFillColorRGB(*AREIA); c.rect(0, 0, W, 400, stroke=0, fill=1)
    cabeca(c, M, 790, "TÉRREO", ["Área da piscina e deck"], tam=50, maxw=1400)
    foto(c, of("020-075"), M, 100, 900, 560)
    foto(c, of("021-076"), M + 930, 100, 470, 560)
    rodape(c)

# 17 rooftop
def rooftop(c):  # juntada a outra página
    fundo(c, NOITE)
    foto(c, of("022-080"), 0, 0, 720, H)
    marca_dagua(c, 1300, 80, 400, [(830, 370, 1400, 800)], escuro=True, area=(720, W))
    cabeca(c, 830, 560, "22º ANDAR", ["Rooftop"], escuro=True, tam=84, maxw=560)
    rodape(c, escuro=True, imagem=True)

# 18 academia
@pagina
def spa(c):
    ladrilho(c, nv("spa.jpg"), 0, 0, W, H, "Spa", tam=44)

@pagina
def sauna(c):
    # foto vertical inteira na altura da página, encostada à direita
    fundo(c, AREIA)
    src = nv("sauna.jpg"); w = H * razao(src, None)
    foto(c, src, W - w, 0, w, H)
    simbolo_painel(c, 0, W - w, -230, 300, 620, alfa=0.1)
    esp_txt(c, M, 62 + 44 + 30, "ROOFTOP", BRONZE)
    linhas(c, M, 62, ["Sauna"], 44, BRONZE, maxw=500)

@pagina
def academia(c):
    galeria(c, NOITE, "ROOFTOP", "Academia wellness", [
        (nv("acad_ext.png"), (0, 0, 1672, 860), "Área externa"),   # sai a legenda gravada na base
        (nv("acad_int.jpg"), None, "Área interna")], escuro=True)
    # mesmo tamanho e mesma linha de base do título, discreto
    xr = W - M; c.setFillColorRGB(*BRONZE_CL); c.setFont(R, 18); c.drawRightString(xr, 716, "m²")
    xn = xr - pdfmetrics.stringWidth("m²", R, 18) - 5
    c.setFont(L, 44); c.drawRightString(xn, 716, "200")
    esp_txt(c, xr, 800, "SOMANDO ÁREA COBERTA E DESCOBERTA", TRAV, tam=10, esp=3, alinha="dir")
@pagina
def gourmet(c):
    ladrilho(c, of("026-084"), 0, 0, W, H, "Espaço gourmet", tam=44)

@pagina
def trabalho(c):
    galeria(c, AREIA, "ROOFTOP", "Trabalho", [
        (of("028-086"), None, "Coworking"), (of("027-085"), (604, 0, 1588, 1237), "Podcast room")])

# 21 podcast
def podcast(c):  # juntada a outra página
    fundo(c, NOITE)
    foto(c, of("027-085"), 860, 0, 740, H, box=(604, 0, 1588, 1237))
    marca_dagua(c, 500, 80, 440, [(M, 400, 760, 800)], escuro=True, area=(0, 860))
    cabeca(c, M, 640, "ROOFTOP", ["Podcast room"], escuro=True, tam=66, maxw=640)
    rodape(c, escuro=True, imagem=True)

# 22 sala de jogos
def jogos(c):  # juntada a outra página
    foto(c, of("030-088"), 0, 0, W, H)
    degrade(c, 0, 0, W, 420, "baixo", forca=0.85)
    cabeca(c, M, 240, "ROOFTOP", ["Sala de jogos"], escuro=True, tam=64, maxw=1300)
    rodape(c, escuro=True, imagem=True)

# 23 diferenciais


@pagina
def cafe_bar(c):
    ladrilho(c, of("029-087"), 0, 0, W, H, "Café bar", box=(0, 0, 2200, SEM_LEGENDA), tam=44)

@pagina
def jogos(c):
    # foto emoldurada pela cor do fundo, quase inteira; nome embaixo à esquerda
    fundo(c, AREIA)
    bx = (0, 0, 2200, SEM_LEGENDA); h = 700; w = h * razao(of("030-088"), bx)
    foto(c, of("030-088"), (W - w) / 2, H - 60 - h, w, h, box=bx)
    linhas(c, (W - w) / 2, 62, ["Sala de jogos"], 44, BRONZE, maxw=600)
    esp_txt(c, (W + w) / 2, 66, "ROOFTOP", BRONZE, alinha="dir")

# 20 coworking e café bar
def lazer(c):  # removida a pedido do cliente
    # fundo azul-noite com leve calor bronze no canto inferior direito
    g = 256; yy, xx = np.mgrid[0:g, 0:g] / (g - 1)
    t = np.clip((xx + yy) / 2, 0, 1)[..., None]   # 0 no alto à esquerda, 1 embaixo à direita
    a, b = np.array(rgb255(NOITE)), np.array(rgb255(hx("3B2F24")))
    im = Image.fromarray((a + (b - a) * t ** 1.6).astype(np.uint8), "RGB")
    c.drawImage(ImageReader(im), 0, 0, W, H)
    esp_txt(c, M, 790, "ÁREAS COMUNS E LAZER", TAUPE, tam=11, esp=4)
    marca(c, M, 790, escuro=True)
    linhas(c, M, 700, ["Do térreo ao rooftop."], 46, BRANCO, maxw=800)
    c.setFillColorRGB(*BRONZE_CL); c.setFont(L, 120); c.drawRightString(W - M, 690, "+20")
    esp_txt(c, W - M - pdfmetrics.stringWidth("+20", L, 120) - 36, 712, "ITENS DE LAZER", TRAV, tam=11, esp=4, alinha="dir")
    X0, GAP = 420, 24; CW = (W - M - X0 - 2 * GAP) / 3
    linhas_ = [("TÉRREO", "09", 640, 230, [("Chegada", ["Recepção", "Saguão", "Delivery room"]),
                                          ("Conveniência", ["Mercado 24 horas", "Lavanderia", "Espaço pet"]),
                                          ("Água e sol", ["Piscina coberta aquecida", "Pool gourmet", "Deck"])]),
               ("ROOFTOP, 22º ANDAR", "12", 386, 270, [("Bem-estar", ["Spa", "Ofurô e sauna", "Academia wellness", "Mindfulness"]),
                                                     ("Trabalho", ["Coworking", "Outdoor work", "Podcast room", "Café bar"]),
                                                     ("Convívio", ["Salão gourmet", "Varanda gourmet", "Varanda bar", "Sala de jogos"])])]
    total = 0
    for rot, n, topo, alt, grupos in linhas_:
        esp_txt(c, M, topo - 24, rot, BRONZE_CL, tam=11, esp=4)
        c.setFillColorRGB(*BRANCO); c.setFont(L, 104); c.drawString(M - 6, topo - 136, n)
        esp_txt(c, M, topo - 172, "ESPAÇOS", TRAV, tam=10, esp=3)
        for k, (titulo, itens) in enumerate(grupos):
            x = X0 + k * (CW + GAP); y0 = topo - alt
            c.saveState()
            c.setFillColorRGB(*BRANCO); c.setFillAlpha(0.045)
            c.setStrokeColorRGB(*BRANCO); c.setStrokeAlpha(0.14); c.setLineWidth(1)
            c.roundRect(x, y0, CW, alt, 14, stroke=1, fill=1); c.restoreState()
            lg = esp_txt(c, x + 26, topo - 42, titulo.upper(), BRONZE_CL, tam=15, esp=3)
            assert lg < CW - 52, titulo
            c.setStrokeColorRGB(*BRONZE_CL); c.setLineWidth(1.2); c.line(x + 26, topo - 60, x + 70, topo - 60)
            for i, it in enumerate(itens):
                yy_ = topo - 98 - i * 42
                c.setFillColorRGB(*BRONZE_CL); c.circle(x + 30, yy_ + 6, 2.4, stroke=0, fill=1)
                linhas(c, x + 44, yy_, [it], 19, BRANCO, maxw=CW - 70)
                if i < len(itens) - 1:
                    c.saveState(); c.setStrokeColorRGB(*BRANCO); c.setStrokeAlpha(0.1); c.setLineWidth(0.8)
                    c.line(x + 26, yy_ - 15, x + CW - 26, yy_ - 15); c.restoreState()
            assert topo - 98 - (len(itens) - 1) * 42 - 20 > y0, titulo
            total += len(itens)
    assert total == 21
    rodape(c, escuro=True)

# 15 piscina

@pagina
def diferenciais(c):
    # painel escuro com os quatro destaques; painel claro com os demais itens
    fundo(c, MARFIM)
    PX = 660
    c.setFillColorRGB(*NOITE); c.rect(0, 0, PX, H, stroke=0, fill=1)
    y = cabeca(c, M, 790, "DIFERENCIAIS", ["O luxo está", "nos detalhes."], escuro=True, tam=54, maxw=PX - 2 * M)
    destaques = ["Chuveiro a gás", "Concierge", "Gestão profissional", "Piscina 100% aquecida"]
    passo = 92; topo = 470
    for k, t in enumerate(destaques):
        yy = topo - k * passo
        c.setStrokeColorRGB(*TAUPE); c.setLineWidth(0.8); c.line(M, yy + 52, PX - M, yy + 52)
        c.setFillColorRGB(*BRONZE_CL); c.setFont(L, 22); c.drawString(M, yy + 4, f"{k + 1:02d}")
        linhas(c, M + 60, yy, [t], 32, BRANCO, maxw=PX - 2 * M - 60)
    assert y - 90 > topo + 52
    simbolo(c, M, 33, 15, cor=BRANCO, alfa=0.65); esp_txt(c, M + 27, 34, "BOOK DE LANÇAMENTO", BRANCO, alfa=0.65)
    itens = [("Piso vinílico", ["Conforto acústico e térmico,", "com manutenção simples"]),
             ("Rebaixo de gesso", ["Acabamento superior, com", "pontos de iluminação"]),
             ("Esquadrias 8 mm", ["Mais isolamento acústico", "e segurança"]),
             ("Tecnologia no lazer", ["Presente nos ambientes", "de lazer"]),
             ("Fechadura digital", ["Entregue em todas", "as unidades"]),
             ("Lazer equipado e decorado", ["Área de lazer entregue", "pronta para usar"])]
    X0 = PX + 90; cw = (W - 90 - X0 - 60) / 2
    for i, (t, d) in enumerate(itens):
        x = X0 + (i % 2) * (cw + 60); yt = 700 - (i // 2) * 235
        c.setStrokeColorRGB(*TRAV); c.setLineWidth(0.8); c.line(x, yt + 44, x + cw, yt + 44)
        c.setFillColorRGB(*BRONZE); c.setFont(L, 22); c.drawString(x, yt, f"{i + 5:02d}")
        linhas(c, x, yt - 48, [t], 27, GRAF, maxw=cw)
        corpo(c, x, yt - 90, d, tam=19, maxw=cw)

# 24 e 25 plantas
PLANTAS = [("026-050", "59", "Apartamento 01", "38", "2 quartos,|sendo 1 suíte"),
           ("024-048", "51", "Apartamento 02", "38", "2 quartos"),
           ("025-049", "55", "Apartamento 03", "38", "2 quartos,|sendo 1 suíte"),
           ("023-047", "26", "Compacto", "209", "Ideal para morar|só ou para|short stay")]
# recorte só do desenho da planta (sai o texto miúdo gravado embaixo)
RECORTE = {"023-047": (396, 97, 1307, 1894), "024-048": (137, 305, 1563, 1542),
           "025-049": (132, 419, 1569, 1426), "026-050": (139, 425, 1564, 1423)}
def plantas(c, lista):
    fundo(c, MARFIM)
    cabeca(c, M, 800, "AS PLANTAS", ["Quatro plantas, do compacto ao apartamento."], tam=44, maxw=1400)
    gap = 30; cw = (W - 2 * M - 3 * gap) / 4; y0, ch = 260, 430; pad = 26
    for i, (img, m2, nome, un, desc) in enumerate(lista):
        x = M + i * (cw + gap)
        im = Image.open(v1(img)).convert("RGB"); bx = RECORTE[img]
        pl = im.crop(bx); a = np.asarray(pl).astype(int)
        fundo_ = (a.min(2) > 226) & (a.max(2) - a.min(2) < 14)          # fundo cinza-claro do render sai
        pl = pl.convert("RGBA"); pl.putalpha(Image.fromarray(np.where(fundo_, 0, 255).astype(np.uint8)))
        esc = min((cw - 2 * pad) / pl.size[0], (ch - 2 * pad) / pl.size[1]); w, h = pl.size[0] * esc, pl.size[1] * esc
        c.drawImage(ImageReader(pl), x + (cw - w) / 2, y0 + 10, w, h, mask="auto")   # sem quadro: plantas apoiadas na mesma linha
        c.setFillColorRGB(*BRONZE); c.setFont(L, 60); c.drawString(x, 172, m2)
        c.setFont(L, 22); c.drawString(x + pdfmetrics.stringWidth(m2, L, 60) + 6, 172, "m²")
        c.setStrokeColorRGB(*TRAV); c.setLineWidth(0.8); c.line(x, 150, x + cw, 150)
        linhas(c, x, 108, [nome], 22, GRAF, fonte=R, maxw=cw)   # só metragem e nome, sem frases extras
    assert y0 + ch < 700
    esp_txt(c, W - M, 34, "PLANTAS ILUSTRATIVAS  ·  MOBILIÁRIO NÃO INCLUSO", TAUPE, tam=9, esp=3, alinha="dir")
    simbolo(c, M, 33, 15); esp_txt(c, M + 27, 34, RODAPE, TAUPE, tam=9, esp=3)

@pagina
def plantas_todas(c): plantas(c, [PLANTAS[3], PLANTAS[1], PLANTAS[2], PLANTAS[0]])

# 26 premissas
def premissas(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    cabeca(c, M, 790, "INTELIGÊNCIA PATRIMONIAL", ["Como a estimativa foi construída."], tam=54)
    rows = [("Diária comum", ["R$ 350 em janeiro e julho, R$ 375 em fevereiro, maio", "e setembro, R$ 420 nos demais meses"]),
            ("Noites de evento", ["10 noites a R$ 1.000 na ExpoLondrina, 2 noites a R$ 900", "em cada show sertanejo de junho e agosto e 2 noites", "a R$ 500 no vestibular da UEL. O resto do mês segue a diária comum"]),
            ("Custo da operação", ["R$ 3.500 por mês, descontado em todos os cenários"]),
            ("Aluguel tradicional", ["R$ 2.000 por mês, valor bruto"]),
            ("Cenários", ["15, 20 ou 30 diárias ocupadas por mês"])]
    y = 560
    for t, d in rows:
        c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(M, y + 34, 1000, y + 34)
        linhas(c, M, y, [t], 20, GRAF, fonte=R, maxw=240)
        yb = linhas(c, M + 260, y, d, 18, CORPO, entre=1.45, maxw=660)
        y = yb - 74
    c.setFillColorRGB(*AREIA); c.rect(1060, 0, W - 1060, H, stroke=0, fill=1)
    x = 1110
    esp_txt(c, x, 640, "PROVA DE MERCADO  ·  JH PALHANO", BRONZE, tam=10, esp=3)
    im = Image.open(v1("027-051")); w = 400; h = w * im.size[1] / im.size[0]
    foto(c, v1("027-051"), x, 600 - h, w, h)
    numero(c, x, 600 - h - 110, "493", "por noite", ["diária anunciada no airbnb"], tam=72, divisoria=False, pre="R$", maxw=300)
    corpo(c, x, 600 - h - 200, ["Residencial adaptado e forte no Airbnb,", "na Rua João Huss, 520, Gleba Palhano."], tam=16, maxw=400)
    rodape(c)

# 27 estimativa
def mensal(d):
    comum = [350, 375, 420, 420, 375, 420, 350, 420, 375, 420, 420, 420]
    evento = {3: (10, 1000), 5: (2, 900), 7: (2, 900), 9: (2, 500)}
    out = []
    for m in range(12):
        n, p = evento.get(m, (0, 0))
        out.append(n * p + (d - n) * comum[m] - 3500)
    return out
CEN = [("Pessimista", 15), ("Realista", 20), ("Otimista", 30)]
assert [sum(mensal(d)) for _, d in CEN] == [37355, 61180, 108830]

def curva(c, pts):
    """Curva monótona (Fritsch-Carlson): suave e sem passar dos valores reais."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(pts)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0: m[i] = m[i + 1] = 0; continue
        a_, b_ = m[i] / d[i], m[i + 1] / d[i]; s_ = a_ * a_ + b_ * b_
        if s_ > 9: t = 3 / s_ ** 0.5; m[i] = t * a_ * d[i]; m[i + 1] = t * b_ * d[i]
    p = c.beginPath(); p.moveTo(xs[0], ys[0])
    for i in range(n - 1):
        h = xs[i + 1] - xs[i]
        p.curveTo(xs[i] + h / 3, ys[i] + m[i] * h / 3, xs[i + 1] - h / 3, ys[i + 1] - m[i + 1] * h / 3, xs[i + 1], ys[i + 1])
    return p

def br(v): return f"{v:,.0f}".replace(",", ".")

def estimativa(c):  # removida a pedido do cliente
    fundo(c, NOITE)
    cabeca(c, M, 790, "ESTIMATIVA DE RENDA, POR COMPACTO", ["Short stay e aluguel tradicional."], escuro=True, tam=54)
    x0, x1, y0, y1 = M + 60, 1020, 170, 540
    vmax = 16000
    def X(m): return x0 + (x1 - x0) * m / 11
    def Y(v): return y0 + (y1 - y0) * v / vmax
    for v in range(0, vmax + 1, 4000):
        c.setStrokeColorRGB(*NOITE2); c.setLineWidth(1); c.line(x0, Y(v), x1, Y(v))
        c.setFillColorRGB(*TAUPE); c.setFont(L, 12); c.drawRightString(x0 - 14, Y(v) - 4, f"{v // 1000} mil" if v else "0")
    for m, t in enumerate("JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()):
        esp_txt(c, X(m), y0 - 34, t, TAUPE, tam=10, esp=2, alinha="centro")
    tons = {15: TAUPE, 20: BRONZE_CL, 30: BRANCO}
    larg = {15: 1.4, 20: 3.2, 30: 1.4}
    for nome, d in CEN:
        pts = [(X(m), Y(v)) for m, v in enumerate(mensal(d))]
        c.setStrokeColorRGB(*tons[d]); c.setLineWidth(larg[d]); c.drawPath(curva(c, pts), stroke=1, fill=0)
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(1.2); c.setDash(6, 5); c.line(x0, Y(2000), x1, Y(2000)); c.setDash()
    x = 1130
    esp_txt(c, x, 610, "NO ANO, LÍQUIDO", TAUPE, tam=10, esp=3)
    y = 540
    for nome, d in CEN:
        c.setStrokeColorRGB(*tons[d]); c.setLineWidth(larg[d]); c.line(x, y + 8, x + 28, y + 8)
        esp_txt(c, x + 42, y + 3, f"{nome}, {d} diárias".upper(), TRAV, tam=9.5, esp=2.4)
        c.setFillColorRGB(*BRONZE_CL); c.setFont(L, 18); c.drawString(x, y - 52, "R$")
        c.setFillColorRGB(*BRANCO); c.setFont(L, 44); c.drawString(x + 30, y - 52, br(sum(mensal(d))))
        y -= 115
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(1.2); c.setDash(6, 5); c.line(x, y + 8, x + 28, y + 8); c.setDash()
    esp_txt(c, x + 42, y + 3, "ALUGUEL TRADICIONAL, BRUTO", TRAV, tam=9.5, esp=2.4)
    c.setFillColorRGB(*BRONZE_CL); c.setFont(L, 18); c.drawString(x, y - 52, "R$")
    c.setFillColorRGB(*BRANCO); c.setFont(L, 44); c.drawString(x + 30, y - 52, br(24000))
    esp_txt(c, M, 90, "VALOR ESTIMADO, UMA PREVISÃO  ·  NÃO REPRESENTA GARANTIA DE RENTABILIDADE", TAUPE, tam=9.5, esp=2.6)
    rodape(c, escuro=True)

# 28 ficha técnica
def ficha(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    foto(c, of("012-059"), 1000, 0, 600, H, fx=0.45)
    cabeca(c, M, 790, "FICHA TÉCNICA", ["O projeto em números."], tam=54, maxw=860)
    dados = [("3", "mil m²", "de terreno"), ("21", "", "pavimentos e rooftop"), ("323", "", "unidades"),
             ("17", "", "unidades por andar"), ("218", "", "vagas cobertas"), ("4", "", "elevadores panorâmicos")]
    for i, (n, u, d) in enumerate(dados):
        numero(c, M + 30 + (i % 3) * 290, 470 - (i // 3) * 210, n, u, [d], tam=76, divisoria=(i % 3) > 0, maxw=250)
    c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(M, 160, 900, 160)
    esp_txt(c, M, 112, "ENTREGA", BRONZE, tam=10, esp=3)
    linhas(c, M + 130, 104, ["Dezembro de 2030"], 34, GRAF)
    rodape(c, imagem=True, sobre_foto_dir=True)

# equipe técnica
def logo_caixa(c, nome, cx, cy, bw, bh):
    """Logo de parceiro centralizada numa caixa, sem esticar."""
    im = Image.open(f"{LOGOS}/{nome}.png"); r = im.size[0] / im.size[1]
    w, h = (bw, bw / r) if r > bw / bh else (bh * r, bh)
    c.drawImage(f"{LOGOS}/{nome}.png", cx - w / 2, cy - h / 2, w, h, mask="auto")

def logo_otica(c, nome, cx, cy, area=11000, wmax=210, hmax=88):
    """Logo recortada pela transparência e dimensionada pela área, para todas
    parecerem do mesmo peso visual, sem esticar."""
    im = Image.open(f"{LOGOS}/{nome}.png").convert("RGBA"); im = im.crop(im.getchannel("A").getbbox())
    r = im.size[0] / im.size[1]; w = (area * r) ** 0.5; h = w / r
    k = min(1, wmax / w, hmax / h); w, h = w * k, h * k
    c.drawImage(ImageReader(im), cx - w / 2, cy - h / 2, w, h, mask="auto")

# 29 DAJ
def daj(c):  # juntada à contracapa
    fundo(c, NOITE)
    # esquerda: marca e posicionamento; direita: grade 2 x 2 de números, tudo centrado na altura
    esp_txt(c, M, 676, "A INCORPORADORA", TAUPE)   # sem o símbolo: a logo DAJ já é a marca da página
    logo(c, "daj_branca_g", M, 530, 250)
    linhas(c, M, 430, ["Uma incorporadora que", "constrói para o investidor."], 40, BRANCO, maxw=640)
    corpo(c, M, 310, ["DAJ: Design e Arquitetura Juntos."], escuro=True)
    XD = 820
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(0.8); c.line(XD, 250, XD, 720)
    dados = [("+15", "anos", ["de experiência do CEO", "no mercado imobiliário"]),
             ("1º", "", ["short stay de Londrina:", "The One Palhano"]),
             ("+70", "%", ["do The One vendido", "em cinco meses"]),
             ("2º", "", ["projeto da", "incorporadora"])]
    X0 = XD + 90; CWD = (W - M - X0) / 2
    for i, (n, u, d) in enumerate(dados):
        x = X0 + (i % 2) * CWD; y = 600 - (i // 2) * 250
        numero(c, x, y, n, u, d, escuro=True, tam=76, divisoria=False, maxw=CWD - 30)
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(0.8); c.line(X0, 475, W - M, 475)
    rodape(c, escuro=True)

def equipe(c):  # removida a pedido do cliente
    fundo(c, MARFIM)
    cabeca(c, M, 790, "EQUIPE TÉCNICA", ["Parceiros que assinam o projeto."], tam=54)
    cw = (W - 2 * M) / 5   # grade única de cinco colunas para as duas linhas
    def linha(y, titulo, itens, cw=cw):
        esp_txt(c, M, y + 22, titulo, BRONZE)
        c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(M, y, W - M, y)
        for i, (nome, rot) in enumerate(itens):
            cx = M + i * cw + cw / 2
            logo_otica(c, nome, cx, y - 92, area=14000 if nome == "par_monpag" else 11000, wmax=260 if nome == "par_monpag" else 210)
            lg = esp_txt(c, cx, y - 175, rot, CORPO, alinha="centro")
            assert lg < cw - 16, rot
    linha(590, "PROJETOS TÉCNICOS", [("par_zocco", "ESTRUTURAL"), ("par_inova", "HIDROSSANITÁRIO"),
                                     ("par_lar", "ARQUITETÔNICO"), ("par_wind", "CLIMATIZAÇÃO"), ("par_sz", "ELÉTRICO")])
    linha(320, "GESTÃO DA OBRA E DOS NEGÓCIOS", [("par_monpag", "GESTÃO DA OBRA"), ("par_uni", "GESTÃO DE NEGÓCIOS")],
          cw=(W - 2 * M) / 2)   # duas metades: as logos ficam distribuídas pela largura toda
    rodape(c)

# showroom
@pagina
def showroom(c):
    fundo(c, MARFIM)
    # foto inteira do showroom, sem recorte, na proporção original
    src = f"{LOGOS}/showroom_daj.png"; iw, ih = Image.open(src).size
    fw = 960; fh = fw * ih / iw; fx0 = W - fw; fy0 = (H - fh) / 2
    c.drawImage(pre(src), fx0, fy0, fw, fh)
    y = cabeca(c, M, 720, "VISITE", ["Conheça o projeto", "de perto."], tam=50, maxw=460)
    linhas(c, M, y - 90, ["Showroom DAJ"], 26, GRAF, fonte=R)
    corpo(c, M, y - 136, ["Av. Madre Leônia Milito, 1330", "Sala 5, térreo", "Gleba Palhano, Londrina, Paraná"], maxw=460, tam=20)
    c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(M, 260, 560, 260)
    corpo(c, M, 210, ["Plantas, condições e atendimento", "com a equipe comercial da", "DAJ Empreendimentos."], maxw=460, tam=18)
    rodape(c)

# 30 contracapa
@pagina
def contracapa(c):
    # contracapa: o nome The View em destaque; a DAJ discreta, numa faixa embaixo
    fundo(c, NOITE)
    lw = 600; lh = lw * 888 / 2184
    logo(c, "theview_branca", (W - lw) / 2, 560 - lh / 2, lw)
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(0.6); c.line(M, 290, W - M, 290)
    logo(c, "daj_branca_g", M, 168, 130)
    linhas(c, M + 170, 212, ["Uma incorporadora que constrói", "para o investidor."], 20, TRAV, maxw=420)
    dados = [("+15", "anos", ["de experiência", "do CEO"]), ("1º", "", ["short stay", "de Londrina"]),
             ("+70", "%", ["do The One vendido", "em cinco meses"]), ("2º", "", ["projeto da", "incorporadora"])]
    X0 = 730; cw = (W - M - X0) / 4
    for k, (n, u, d) in enumerate(dados):
        x = X0 + k * cw
        c.setFillColorRGB(*BRANCO); c.setFont(L, 36); c.drawString(x, 216, n)
        if u:
            c.setFillColorRGB(*BRONZE_CL); c.setFont(R, 15); c.drawString(x + pdfmetrics.stringWidth(n, L, 36) + 4, 216, u)
        linhas(c, x, 180, d, 16, TRAV, fonte=R, maxw=cw - 16, entre=1.3)

for f in paginas:
    f(cv); cv.showPage()
cv.save()
print(len(paginas), "páginas ->", OUT)
