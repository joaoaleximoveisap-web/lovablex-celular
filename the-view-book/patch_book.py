"""Aplica as correções no book The View sem refazer as páginas aprovadas.

Páginas 03, 04 e 30: texto refeito com Jost.
Páginas 18 a 22: foto trocada pelos renders da apresentação Breve Lançamento.
"""
import io, re, sys
from PIL import Image
import numpy as np
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, NameObject, StreamObject
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

BOOK, EX, FONTS, OUT = sys.argv[1:5]
W, H = 1600, 900
for n in ("Light", "Regular", "Medium"):
    pdfmetrics.registerFont(TTFont(f"Jost-{n}", f"{FONTS}/Jost-{n}.ttf"))

def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
MARFIM, TRAV, TAUPE, GRAF, OLIVA = map(hexc, ("F7F5F0", "D7CFC2", "A59D91", "292A27", "625C49"))
CORPO = (.431373, .415686, .384314)

def label(c, x, y, txt, color, size=13, sp=6, center=False):
    c.saveState(); c.setFillColorRGB(*color)
    t = c.beginText(); t.setFont("Jost-Medium", size); t.setCharSpace(sp)
    if center:
        w = pdfmetrics.stringWidth(txt, "Jost-Medium", size) + sp * (len(txt) - 1)
        x = (W - w) / 2
    t.setTextOrigin(x, y); t.textOut(txt); t.setCharSpace(0); c.drawText(t); c.restoreState()

def text(c, x, y, txt, size, color, font="Jost-Light", center=False):
    c.setFillColorRGB(*color); c.setFont(font, size)
    (c.drawCentredString if center else c.drawString)(x, y, txt)

def fit(src, box, crop=None):
    """Recorta mantendo a proporção do quadro, sem esticar."""
    im = Image.open(src).convert("RGB")
    if crop: im = im.crop(crop)
    bw, bh = box; w, h = im.size; r = bw / bh
    if w / h > r:
        nw = round(h * r); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = round(w / r); y0 = (h - nh) // 2; im = im.crop((0, y0, w, y0 + nh))
    return im

def overlay(draw):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(W, H)); draw(c); c.save()
    buf.seek(0); return PdfReader(buf).pages[0]

def set_stream(page, writer, data):
    s = StreamObject(); s.set_data(data.encode("latin1"))
    page[NameObject("/Contents")] = writer._add_object(s)

r = PdfReader(BOOK); wr = PdfWriter(clone_from=r)
pages = wr.pages

# 03 quatro razões: página só de texto, refeita inteira
def p03(c):
    c.setFillColorRGB(*MARFIM); c.rect(0, 0, W, H, stroke=0, fill=1)
    label(c, 80, 790, "POSICIONAMENTO", OLIVA)
    text(c, 80, 710, "Quatro razões para escolher este endereço.", 56, GRAF)
    cols = [
        ("01", "Bem-estar", ["Uma rotina de cuidado", "com o corpo e a mente,", "do térreo ao rooftop."]),
        ("02", "Hospitalidade", ["Atendimento com padrão", "de hotel para quem mora", "e para quem se hospeda."]),
        ("03", "Vida urbana", ["Três lojas no térreo para", "resolver a rotina sem", "sair de casa."]),
        ("04", "Investimento", ["Compactos para morar ou", "para short stay, com", "potencial de renda."]),
    ]
    for i, (n, t, linhas) in enumerate(cols):
        x = 80 + i * 370
        label(c, x, 550, n, TAUPE, sp=3)
        c.setStrokeColorRGB(*TRAV); c.setLineWidth(1); c.line(x, 530, x + 330, 530)
        text(c, x, 480, t, 36, GRAF)
        for k, l in enumerate(linhas):
            assert pdfmetrics.stringWidth(l, "Jost-Light", 19) < 330, l
            text(c, x, 424 - k * 28.5, l, 19, CORPO)
p = pages[2]
set_stream(p, wr, "")
p.merge_page(overlay(p03))

# 04 arquitetura: mantém foto, reforça a sombra atrás do texto e refaz o texto
g = np.zeros((450, 800), np.float32)
yy = np.linspace(1, 0, 450)[:, None]            # 1 embaixo, 0 em cima
xx = np.linspace(0, 1, 800)[None, :]
vert = np.clip((yy - 0.42) / 0.58, 0, 1) ** 1.4  # some acima de 42% da altura
horiz = 1 - 0.55 * np.clip((xx - 0.45) / 0.55, 0, 1)
a = (vert * horiz * 0.78 * 255).astype(np.uint8)
grad = Image.new("RGBA", (800, 450), tuple(int(v * 255) for v in GRAF) + (0,))
grad.putalpha(Image.fromarray(a[::-1]))  # linha 0 da imagem = topo
def p04(c):
    c.drawImage(ImageReader(grad), 0, 0, W, H, mask="auto")
    label(c, 80, 230, "ARQUITETURA", (1, 1, 1))
    text(c, 80, 160, "Uma presença que marca a paisagem.", 52, (1, 1, 1))
    text(c, 80, 96, "Linhas limpas, pensadas para serem vistas de longe e para ver a cidade do alto.", 19, (1, 1, 1))
    c.saveState(); c.translate(1566, 200); c.rotate(90)
    c.setFillColorRGB(1, 1, 1); c.setFillAlpha(0.6); c.setFont("Jost-Light", 10)
    c.drawString(0, 0, "Imagens ilustrativas. Cores, acabamentos, mobiliário e paisagismo podem variar na execução.")
    c.restoreState()
p = pages[3]
s = p.get_contents().get_data().decode("latin1")
s = s[: s.index("q\n1 1 1 rg\nBT")]  # só as duas imagens
set_stream(p, wr, s)
p.merge_page(overlay(p04))

# 30 contracapa: showroom e protocolo do RI
def p30(c):
    label(c, 0, 400, "VISITE O SHOWROOM DAJ", TRAV, size=14, sp=8, center=True)
    text(c, W / 2, 352, "Av. Madre Leônia Milito, 1330, sala 5, térreo", 20, TAUPE, center=True)
    text(c, W / 2, 324, "Gleba Palhano, Londrina, Paraná", 20, TAUPE, center=True)
    text(c, W / 2, 36, "Protocolo do RI 525.363. Imagens ilustrativas.", 11, TAUPE, center=True)
p = pages[29]
s = p.get_contents().get_data().decode("latin1")
s2 = re.sub(r"q\n[^\n]*rg\nBT[^\n]*\(CONHE\\001A O DECORADO\) Tj ET\nQ\n", "", s)
assert s2 != s
set_stream(p, wr, s2)
p.merge_page(overlay(p30))

# 18 a 22: troca das fotos, mesmo quadro e mesma proporção
trocas = {
    18: ("ee8ac2da", (1600, 900), "a-029-038.png", None),
    19: [("9ef3e109", (1000, 900), "a-023-031.png", None),
         ("0d7bb78e", (440, 300), "a-022-030.png", None)],
    20: ("423752af", (780, 900), "a-024-032.png", (1215, 0, 2400, 1215)),  # metade direita da montagem
    21: ("4bd8709a", (1600, 900), "a-025-033.png", None),
    22: ("81743 4b9".replace(" ", ""), (700, 900), "a-017-023.png", (700, 0, 1720, 1215)),  # sem a legenda gravada
}
for pg, lst in trocas.items():
    for key, box, f, crop in (lst if isinstance(lst, list) else [lst]):
        im = fit(f"{EX}/{f}", box, crop)
        alvo = [x for x in pages[pg - 1].images if key in x.name]
        assert len(alvo) == 1, (pg, key)
        alvo[0].replace(im, quality=93)
        print(pg, f, im.size)

wr.compress_identical_objects()
with open(OUT, "wb") as fh: wr.write(fh)
print("ok", OUT)
