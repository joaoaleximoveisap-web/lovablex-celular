"""Book The View v3: redesenho completo, 30 páginas 1600 x 900.

Uso: python3 gerar_book_v3.py <pasta_imagens_oficiais> <pasta_book_v1> <pasta_logos> <pasta_fontes> <saida.pdf>
Só usa imagens oficiais (Apresentação final compacta) e, fora do lazer,
as vistas aéreas reais e o print do Airbnb que já estavam no book v1.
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
W, H, M = 1600, 900, 96

for n in ("Light", "Regular", "Medium"):
    pdfmetrics.registerFont(TTFont(f"Jost-{n}", f"{FONTS}/Jost-{n}.ttf"))
L, R, MD = "Jost-Light", "Jost-Regular", "Jost-Medium"

def hx(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
MARFIM, TRAV, TAUPE, GRAF = hx("F7F5F0"), hx("D7CFC2"), hx("A59D91"), hx("292A27")
NOITE = hx("121C2E")      # azul noite tirado do céu da capa
CORPO = hx("6E6A62")      # texto corrido sobre marfim
BRANCO = (1, 1, 1)
NOITE255 = tuple(int(v * 255) for v in NOITE)

def of(n): return f"{OF}/c-{n}.jpg"
def v1(n): return f"{V1}/b-{n}.png"

# ---------- utilitários ----------
_n = [0]
def foto(c, src, x, y, w, h, box=None, fx=0.5, fy=0.5):
    """Recorta mantendo a proporção do quadro (nunca estica) e desenha."""
    im = Image.open(src).convert("RGB")
    if box: im = im.crop(box)
    iw, ih = im.size; r = w / h
    if iw / ih > r:
        nw = round(ih * r); x0 = round((iw - nw) * fx); im = im.crop((x0, 0, x0 + nw, ih))
    else:
        nh = round(iw / r); y0 = round((ih - nh) * fy); im = im.crop((0, y0, iw, y0 + nh))
    _n[0] += 1; p = f"{TMP}/f{_n[0]:02d}.jpg"; im.save(p, quality=94, subsampling=0)
    c.drawImage(p, x, y, w, h)

def degrade(c, x, y, w, h, lado="baixo", forca=0.8, alcance=1.0):
    """Sombra em azul noite atrás do texto. lado = baixo, esquerda ou topo."""
    gw, gh = 400, 225
    if lado == "baixo": t = np.linspace(0, 1, gh)[:, None].repeat(gw, 1)          # 1 embaixo
    elif lado == "topo": t = np.linspace(1, 0, gh)[:, None].repeat(gw, 1)
    else: t = np.linspace(1, 0, gw)[None, :].repeat(gh, 0)
    a = np.clip((t - (1 - alcance)) / alcance, 0, 1) ** 1.6 * forca
    if lado == "baixo": a = a  # linha 0 = topo da imagem
    im = Image.new("RGBA", (gw, gh), NOITE255 + (0,)); im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    c.drawImage(ImageReader(im), x, y, w, h, mask="auto")

def fundo(c, cor):
    c.setFillColorRGB(*cor); c.rect(0, 0, W, H, stroke=0, fill=1)

def rotulo(c, x, y, txt, cor, tam=13, esp=5, alinha="esq"):
    largura = pdfmetrics.stringWidth(txt, MD, tam) + esp * (len(txt) - 1)
    if alinha == "dir": x -= largura
    elif alinha == "centro": x -= largura / 2
    c.saveState(); c.setFillColorRGB(*cor)
    t = c.beginText(); t.setFont(MD, tam); t.setCharSpace(esp); t.setTextOrigin(x, y); t.textOut(txt)
    t.setCharSpace(0); c.drawText(t); c.restoreState()

def linhas(c, x, y, ls, tam, cor, fonte=L, entre=1.22, maxw=None, alinha="esq"):
    c.setFillColorRGB(*cor); c.setFont(fonte, tam)
    for i, l in enumerate(ls):
        w = pdfmetrics.stringWidth(l, fonte, tam)
        if maxw: assert w <= maxw, f"Texto vaza da caixa: {l!r} ({w:.0f} > {maxw})"
        yy = y - i * tam * entre
        if alinha == "dir": c.drawRightString(x, yy, l)
        elif alinha == "centro": c.drawCentredString(x, yy, l)
        else: c.drawString(x, yy, l)
    return y - (len(ls) - 1) * tam * entre

def aviso(c, cor=BRANCO, x=W - 34):
    c.saveState(); c.translate(x, 260); c.rotate(90)
    c.setFillColorRGB(*cor); c.setFillAlpha(0.7); c.setFont(L, 10)
    c.drawString(0, 0, "Imagens ilustrativas. Cores, acabamentos, mobiliário e paisagismo podem variar na execução.")
    c.restoreState()

def legenda(c, x, y, txt, cor=BRANCO):
    rotulo(c, x, y, txt.upper(), cor, tam=11, esp=3.5)

def fio(c, x1, y, x2, cor=TRAV, w=1):
    c.setStrokeColorRGB(*cor); c.setLineWidth(w); c.line(x1, y, x2, y)

def logo(c, nome, x, y, w):
    im = Image.open(f"{LOGOS}/{nome}.png"); h = w * im.size[1] / im.size[0]
    c.drawImage(f"{LOGOS}/{nome}.png", x, y, w, h, mask="auto"); return h

# legenda gravada nas imagens oficiais fica abaixo de y=1120: corta fora
SEM_LEGENDA = 1120

cv = canvas.Canvas(OUT, pagesize=(W, H))
cv.setTitle("The View - Book de lançamento"); cv.setAuthor("DAJ Empreendimentos")
paginas = []
def pagina(f): paginas.append(f); return f

# 01 capa
@pagina
def capa(c):
    foto(c, of("001-000"), 0, 0, W, H)
    degrade(c, 0, 0, W, 150, "baixo", forca=0.7)
    rotulo(c, M, H - 64, "BOOK DE LANÇAMENTO", BRANCO, tam=12, esp=5)
    rotulo(c, W - M, H - 64, "BAIRRO AURORA  ·  LONDRINA, PARANÁ", BRANCO, tam=12, esp=5, alinha="dir")
    rotulo(c, M, 52, "COMPACTOS DE LUXO", BRANCO, tam=12, esp=5)
    rotulo(c, W - M, 52, "ENTREGA EM DEZEMBRO DE 2030", BRANCO, tam=12, esp=5, alinha="dir")

# 02 manifesto
@pagina
def manifesto(c):
    fundo(c, MARFIM)
    foto(c, of("003-009"), 0, 0, 760, H, fy=0.35)
    aviso(c, x=760 - 30)
    x = 880
    rotulo(c, x, 720, "MANIFESTO", NOITE)
    y = linhas(c, x, 630, ["Viver só,", "receber bem,", "investir melhor."], 66, GRAF, maxw=620)
    linhas(c, x, y - 110, ["Poucos metros, pensados em cada detalhe.", "Lazer do térreo ao rooftop.",
                           "Serviços que devolvem tempo.", "Um endereço para quem escolheu", "viver com leveza."],
           21, CORPO, entre=1.55, maxw=620)

# 03 conceito
@pagina
def conceito(c):
    fundo(c, NOITE)
    rotulo(c, M, 780, "O CONCEITO", TAUPE)
    linhas(c, M, 690, ["Dois pilares no mesmo edifício."], 60, BRANCO, maxw=W - 2 * M)
    linhas(c, M, 630, ["Moradia individual e short stay, os dois voltados ao bem-estar."], 22, TRAV, maxw=W - 2 * M)
    dados = [("1 em 5", ["lares brasileiros têm um", "único morador"]),
             ("49%", ["das famílias querem comprar", "um imóvel em até 24 meses"]),
             ("13,8 anos", ["é a duração média do", "casamento até o divórcio"])]
    for i, (n, d) in enumerate(dados):
        x = M + i * 480
        fio(c, x, 420, x + 420, cor=TAUPE)
        linhas(c, x, 320, [n], 84, BRANCO, maxw=420)
        linhas(c, x, 260, d, 20, TRAV, entre=1.45, maxw=420)
    rotulo(c, M, 100, "COMPORTAMENTO", TAUPE, tam=11, esp=4)

# 04 arquitetura
@pagina
def arquitetura(c):
    foto(c, of("008-045"), 0, 0, W, H, fy=0.5)
    degrade(c, 0, 0, W, 460, "baixo", forca=0.85)
    rotulo(c, M, 250, "ARQUITETURA", BRANCO)
    linhas(c, M, 170, ["Uma presença que marca a paisagem."], 58, BRANCO, maxw=1300)
    linhas(c, M, 112, ["Linhas limpas, pensadas para serem vistas de longe e para ver a cidade do alto."], 21, BRANCO, maxw=1300)
    aviso(c)

# 05 assinatura
@pagina
def assinatura(c):
    fundo(c, TRAV)
    foto(c, of("010-054"), 800, 0, 800, H, box=(603, 0, 1563, 1237), fy=0.4)
    aviso(c)
    rotulo(c, M, 720, "ASSINATURA", NOITE)
    y = linhas(c, M, 630, ["Madeira, vidro", "e horizonte."], 66, GRAF, maxw=620)
    linhas(c, M, y - 110, ["Brises em madeira desenham a fachada", "do térreo e abrem a chegada", "para a cidade."],
           21, CORPO, entre=1.55, maxw=620)

# 06 Londrina
@pagina
def londrina(c):
    foto(c, of("004-020"), 0, 0, W, H, fy=0.55)
    degrade(c, 0, 520, W, 380, "topo", forca=0.6)
    degrade(c, 0, 0, W, 520, "baixo", forca=0.78)
    rotulo(c, M, 800, "LOCALIZAÇÃO", BRANCO)
    linhas(c, M, 720, ["Londrina em expansão."], 62, BRANCO)
    dados = [("58 mil", "passageiros por mês no aeroporto"), ("R$ 1,8 bi", "em empresas chegando à cidade"),
             ("+29 mil", "universitários"), ("2,8 mi", "pessoas atendidas pelo HU")]
    for i, (n, d) in enumerate(dados):
        x = M + i * 360
        fio(c, x, 200, x + 320, cor=(1, 1, 1), w=0.6)
        linhas(c, x, 130, [n], 48, BRANCO, maxw=320)
        linhas(c, x, 92, [d], 16, TRAV, maxw=320)

# 07 empresas
@pagina
def empresas(c):
    fundo(c, MARFIM)
    rotulo(c, M, 780, "POTENCIAL DA REGIÃO", NOITE)
    linhas(c, M, 700, ["Empresas que escolheram Londrina."], 60, GRAF)
    itens = [("R$ 600 mi", "TCS"), ("R$ 300 mi", "J.Macêdo"), ("R$ 260 mi", "Hospital Unimed"), ("R$ 132 mi", "Shopee"),
             ("R$ 121,9 mi", "Hospital do Câncer"), ("R$ 115 mi", "Obramax"), ("R$ 100 mi", "RD Saúde"), ("R$ 95 mi", "Base industrial")]
    for i, (v, n) in enumerate(itens):
        x = M + (i % 4) * 352; y = 500 - (i // 4) * 220
        fio(c, x, y + 70, x + 310)
        linhas(c, x, y, [v], 46, GRAF, maxw=310)
        linhas(c, x, y - 40, [n], 19, CORPO, maxw=310)
    linhas(c, M, 70, ["Investimentos anunciados na cidade."], 15, TAUPE)

# 08 agenda
@pagina
def agenda(c):
    fundo(c, NOITE)
    rotulo(c, M, 780, "AGENDA DA CIDADE", TAUPE)
    linhas(c, M, 700, ["Um ano inteiro de eventos."], 60, BRANCO)
    linhas(c, M, 640, ["Negócios, cultura e esporte mantêm a procura por hospedagem nos doze meses."], 22, TRAV, maxw=W - 2 * M)
    grupos = [("Negócios", ["Congresso Brangus", "Startup Day Londrina", "ELI Summit", "Health Connect Summit"]),
              ("Cultura", ["FILO", "Festival de Música", "Londrina Matsuri", "Londrina Criativa"]),
              ("Esporte", ["Maratona de Londrina", "500 Milhas no Autódromo", "Fórmula Truck", "Copa Brasil de Vôlei"]),
              ("Festas", ["Carnaval", "Rodeio PBR", "LondriNatal", "Aniversário de Londrina"])]
    for i, (g, ev) in enumerate(grupos):
        x = M + i * 352
        fio(c, x, 470, x + 310, cor=TAUPE)
        linhas(c, x, 420, [g], 30, BRANCO, maxw=310)
        linhas(c, x, 360, ev, 19, TRAV, entre=1.6, maxw=310)
    linhas(c, M, 70, ["Agenda 2026. Datas sujeitas a atualização pelos organizadores."], 14, TAUPE)

# 09 bairro Aurora
@pagina
def bairro(c):
    fundo(c, MARFIM)
    foto(c, of("008-052"), 0, 0, 980, H, fx=0.45)
    legenda(c, 40, 40, "Vista aérea real")
    x = 1080
    rotulo(c, x, 720, "BAIRRO AURORA", NOITE)
    y = linhas(c, x, 630, ["No caminho", "do que a cidade", "tem de melhor."], 56, GRAF, maxw=440)
    linhas(c, x, y - 100, ["Terreno de esquina, entre a", "Gleba Palhano e a região do", "Shopping Catuaí."],
           21, CORPO, entre=1.55, maxw=440)

# 10 vizinhança
@pagina
def vizinhanca(c):
    fundo(c, TRAV)
    rotulo(c, M, 780, "VIZINHANÇA", NOITE)
    linhas(c, M, 700, ["Compras, saúde e gastronomia por perto."], 60, GRAF)
    foto(c, v1("008-013"), M, 150, 840, 420)
    foto(c, v1("008-014"), M + 870, 150, 538, 420)
    legenda(c, M, 116, "Shopping Catuaí, Super Muffato Alphaville e Hospital Unimed", NOITE)
    legenda(c, M + 870, 116, "Vale das Araucárias", NOITE)

# 11 chegada
@pagina
def chegada(c):
    fundo(c, MARFIM)
    foto(c, of("013-068"), 0, 0, 880, H, box=(551, 0, 1647, SEM_LEGENDA))
    aviso(c, x=880 - 30)
    x = 980
    rotulo(c, x, 720, "CHEGADA", NOITE)
    y = linhas(c, x, 630, ["Uma entrada", "à altura de", "quem chega."], 60, GRAF, maxw=520)
    linhas(c, x, y - 100, ["Pedra natural e jardim vertical", "recebem quem chega pela rua."],
           21, CORPO, entre=1.55, maxw=520)

# 12 hospitalidade
@pagina
def hospitalidade(c):
    foto(c, of("014-069"), 0, 0, W, H, box=(0, 0, 2200, SEM_LEGENDA))
    degrade(c, 0, 0, W, 420, "baixo", forca=0.85)
    rotulo(c, M, 230, "HOSPITALIDADE", BRANCO)
    linhas(c, M, 150, ["Mais tempo para o que importa."], 58, BRANCO)
    linhas(c, M, 95, ["Recepção e saguão pensados para receber moradores e hóspedes com o mesmo cuidado."], 21, BRANCO, maxw=1300)
    aviso(c)

# 13 conveniência
@pagina
def conveniencia(c):
    fundo(c, MARFIM)
    foto(c, of("018-073"), 840, 0, 760, H, box=(380, 0, 1560, 1237))
    legenda(c, 880, 40, "Mercado 24 horas")
    aviso(c)
    rotulo(c, M, 720, "CONVENIÊNCIA", NOITE)
    y = linhas(c, M, 630, ["O que faltar,", "a um elevador", "de distância."], 60, GRAF, maxw=640)
    linhas(c, M, y - 100, ["Para a despensa, a qualquer hora", "do dia ou da noite."], 21, CORPO, entre=1.55, maxw=640)

# 14 lazer completo
@pagina
def lazer(c):
    fundo(c, NOITE)
    rotulo(c, M, 780, "LAZER", TAUPE)
    linhas(c, M, 620, ["+20"], 190, BRANCO)
    linhas(c, M, 420, ["itens de lazer,", "do térreo ao rooftop."], 34, TRAV, entre=1.3)
    cols = [("Térreo", "9 espaços", ["Recepção", "Saguão", "Delivery room", "Mercado 24 horas", "Lavanderia",
                                     "Espaço pet", "Piscina coberta aquecida", "Pool gourmet", "Deck"]),
            ("Rooftop, 22º andar", "12 espaços", ["Spa", "Ofurô e sauna", "Academia wellness", "Mindfulness",
                                                 "Coworking", "Outdoor work", "Podcast room", "Café bar",
                                                 "Salão gourmet", "Varanda gourmet", "Varanda bar", "Sala de jogos"])]
    x0 = 760
    for i, (t, n, itens) in enumerate(cols):
        x = x0 + i * 400
        linhas(c, x, 780, [t], 28, BRANCO, maxw=360)
        rotulo(c, x, 745, n.upper(), TAUPE, tam=11, esp=3)
        fio(c, x, 720, x + 340, cor=TAUPE)
        linhas(c, x, 680, itens, 20, TRAV, entre=1.75, maxw=340)

# 15 piscina
@pagina
def piscina(c):
    foto(c, of("019-074"), 0, 0, W, H, fy=0.6)
    degrade(c, 0, 450, W, 450, "topo", forca=0.75)
    rotulo(c, M, 800, "ÁGUA", BRANCO)
    linhas(c, M, 720, ["O privilégio de desacelerar."], 58, BRANCO)
    legenda(c, M, 40, "Piscina coberta aquecida")
    aviso(c)

# 16 área da piscina e deck
@pagina
def deck(c):
    fundo(c, MARFIM)
    foto(c, of("020-075"), 600, 0, 1000, H)
    legenda(c, 640, 40, "Área da piscina")
    aviso(c)
    rotulo(c, M, 760, "ÁGUA E SOL", NOITE)
    linhas(c, M, 680, ["Um refúgio para", "todos os dias, em", "qualquer estação."], 40, GRAF, maxw=420)
    foto(c, of("021-076"), M, 120, 420, 290)
    legenda(c, M, 84, "Deck", NOITE)

# 17 rooftop
@pagina
def rooftop(c):
    fundo(c, NOITE)
    foto(c, of("022-080"), 0, 0, 720, H)
    aviso(c, x=720 - 30)
    x = 820
    rotulo(c, x, 720, "ROOFTOP", TAUPE)
    y = linhas(c, x, 630, ["A cidade", "aos seus pés."], 66, BRANCO, maxw=680)
    linhas(c, x, y - 110, ["No topo da torre, bem-estar, trabalho e", "convívio com a vista aberta para Londrina."],
           21, TRAV, entre=1.55, maxw=680)

# 18 academia
@pagina
def academia(c):
    foto(c, of("025-083"), 0, 0, W, H, box=(0, 0, 2200, SEM_LEGENDA))
    degrade(c, 0, 0, 1000, H, "esquerda", forca=0.92)
    rotulo(c, M, 520, "MOVIMENTO", BRANCO)
    linhas(c, M, 440, ["Comece o dia", "acima da cidade."], 58, BRANCO, maxw=700)
    legenda(c, M, 40, "Academia wellness")
    aviso(c)

# 19 espaço gourmet
@pagina
def gourmet(c):
    foto(c, of("026-084"), 0, 0, W, H)
    degrade(c, 0, 0, W, 400, "baixo", forca=0.85)
    rotulo(c, M, 200, "CONVÍVIO", BRANCO)
    linhas(c, M, 120, ["Momentos que merecem ser vividos."], 58, BRANCO)
    rotulo(c, W - M, 40, "ESPAÇO GOURMET", BRANCO, tam=11, esp=3.5, alinha="dir")
    aviso(c)

# 20 coworking e café bar
@pagina
def coworking(c):
    fundo(c, MARFIM)
    foto(c, of("028-086"), 0, 0, 1000, H)
    legenda(c, 40, 40, "Coworking")
    aviso(c, x=1000 - 30)
    x = 1090
    rotulo(c, x, 760, "TRABALHO", NOITE)
    linhas(c, x, 680, ["Produtividade", "em outra", "perspectiva."], 42, GRAF, maxw=420)
    foto(c, of("029-087"), x, 150, 420, 290)
    legenda(c, x, 114, "Café bar", NOITE)

# 21 podcast
@pagina
def podcast(c):
    fundo(c, NOITE)
    foto(c, of("027-085"), 880, 0, 720, H, box=(604, 0, 1588, 1237))
    aviso(c)
    rotulo(c, M, 720, "PODCAST ROOM", TAUPE)
    y = linhas(c, M, 630, ["Sua voz,", "seu estúdio."], 66, BRANCO, maxw=680)
    linhas(c, M, y - 110, ["Um espaço equipado para gravar,", "produzir e se conectar."], 21, TRAV, entre=1.55, maxw=680)

# 22 salão de jogos
@pagina
def jogos(c):
    foto(c, of("030-088"), 0, 0, W, H)
    degrade(c, 0, 0, W, 400, "baixo", forca=0.85)
    rotulo(c, M, 200, "CONVIVÊNCIA", BRANCO)
    linhas(c, M, 120, ["Para fechar o dia em boa companhia."], 58, BRANCO, maxw=1300)
    rotulo(c, W - M, 40, "SALA DE JOGOS", BRANCO, tam=11, esp=3.5, alinha="dir")
    aviso(c)

# 23 diferenciais
@pagina
def diferenciais(c):
    fundo(c, MARFIM)
    rotulo(c, M, 780, "DIFERENCIAIS", NOITE)
    linhas(c, M, 700, ["O luxo está nos detalhes."], 60, GRAF)
    itens = [("Piso vinílico", ["Conforto acústico e térmico,", "com manutenção simples"]),
             ("Rebaixo de gesso", ["Acabamento superior, com", "pontos de iluminação"]),
             ("Esquadrias 8 mm", ["Mais isolamento acústico", "e segurança"]),
             ("Tecnologia em todo o prédio", ["Do acesso à operação,", "presente no dia a dia"]),
             ("Aquecimento a gás", ["Chuveiro a gás, com", "eficiência e economia"]),
             ("Fechadura digital", ["Entregue em todas", "as unidades"]),
             ("Concierge", ["Atendimento dedicado", "a quem mora"]),
             ("Gestão profissional", ["Condomínio administrado", "por especialistas"]),
             ("Lazer decorado", ["Todo o lazer entregue", "equipado e decorado"])]
    for i, (t, d) in enumerate(itens):
        x = M + (i % 3) * 470; y = 560 - (i // 3) * 170
        rotulo(c, x, y + 46, f"{i + 1:02d}", TAUPE, tam=11, esp=3)
        fio(c, x, y + 30, x + 420)
        linhas(c, x, y - 10, [t], 26, GRAF, maxw=420)
        linhas(c, x, y - 46, d, 17, CORPO, entre=1.4, maxw=420)

# 24 e 25 plantas
PLANTAS = [("026-050", "59", "Apartamento 01", "38", "2 quartos,|sendo 1 suíte"),
           ("024-048", "51", "Apartamento 02", "38", "2 quartos"),
           ("025-049", "55", "Apartamento 03", "38", "2 quartos,|sendo 1 suíte"),
           ("023-047", "26", "Studio", "209", "Ideal para morar|só ou para|short stay")]
def plantas(c, par):
    fundo(c, MARFIM)
    rotulo(c, M, 800, "PLANTAS", NOITE)
    for i, (img, m2, nome, un, desc) in enumerate(par):
        x = M + i * 720
        foto(c, v1(img), x, 110, 500, 588)
        tx = x + 524
        c.setFillColorRGB(*GRAF); c.setFont(L, 80); c.drawString(tx, 610, m2)
        c.setFont(L, 26); c.drawString(tx + pdfmetrics.stringWidth(m2, L, 80) + 6, 654, "m²")
        linhas(c, tx, 560, [nome], 22, GRAF, fonte=R, maxw=180)
        rotulo(c, tx, 524, f"{un} UNIDADES", TAUPE, tam=11, esp=3)
        fio(c, tx, 502, tx + 170)
        ls = desc.split("|")
        linhas(c, tx, 468, ls, 18, CORPO, entre=1.45, maxw=180)
    linhas(c, M, 60, ["Plantas ilustrativas. Mobiliário não incluso e medidas sujeitas ao projeto aprovado."], 13, TAUPE)

@pagina
def plantas1(c): plantas(c, [PLANTAS[3], PLANTAS[1]])
@pagina
def plantas2(c): plantas(c, [PLANTAS[2], PLANTAS[0]])

# 26 premissas
@pagina
def premissas(c):
    fundo(c, MARFIM)
    rotulo(c, M, 780, "INTELIGÊNCIA PATRIMONIAL", NOITE)
    linhas(c, M, 700, ["Como a estimativa foi construída."], 60, GRAF)
    rows = [("Diária comum", ["R$ 350 em janeiro e julho, R$ 375 em fevereiro, maio", "e setembro, R$ 420 nos demais meses"]),
            ("Noites de evento", ["10 noites a R$ 1.000 na ExpoLondrina, 2 noites a R$ 900", "em cada show sertanejo de junho e agosto e 2 noites", "a R$ 500 no vestibular da UEL. O resto do mês segue a diária comum"]),
            ("Custo da operação", ["R$ 3.500 por mês, descontado em todos os cenários"]),
            ("Aluguel tradicional", ["R$ 2.000 por mês, valor bruto"]),
            ("Cenários", ["15, 20 ou 30 diárias ocupadas por mês"])]
    y = 570
    for t, d in rows:
        fio(c, M, y + 34, 1000)
        linhas(c, M, y, [t], 20, GRAF, fonte=R, maxw=240)
        yb = linhas(c, M + 260, y, d, 18, CORPO, entre=1.45, maxw=660)
        y = yb - 78
    x = 1060
    rotulo(c, x, 610, "REFERÊNCIA REAL DE MERCADO", NOITE, tam=11, esp=3)
    im = Image.open(v1("027-051")); w = 444; h = w * im.size[1] / im.size[0]
    foto(c, v1("027-051"), x, 560 - h, w, h)
    linhas(c, x, 560 - h - 44, ["Diária anunciada de R$ 493 no JH Palhano,", "residencial adaptado e forte no Airbnb,",
                                "na Rua João Huss, 520, Gleba Palhano."], 17, CORPO, entre=1.45, maxw=414)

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

def br(v): return "R$ " + f"{v:,.0f}".replace(",", ".")

@pagina
def estimativa(c):
    fundo(c, NOITE)
    rotulo(c, M, 780, "ESTIMATIVA DE RENDA, POR COMPACTO", TAUPE)
    linhas(c, M, 700, ["Short stay e aluguel tradicional."], 56, BRANCO)
    x0, x1, y0, y1 = M + 60, 1040, 170, 560
    vmax = 16000
    def X(m): return x0 + (x1 - x0) * m / 11
    def Y(v): return y0 + (y1 - y0) * v / vmax
    c.setFont(L, 12)
    for v in range(0, vmax + 1, 4000):
        c.setStrokeColorRGB(*TAUPE); c.setLineWidth(0.4); c.setDash(2, 4); c.line(x0, Y(v), x1, Y(v)); c.setDash()
        c.setFillColorRGB(*TAUPE); c.drawRightString(x0 - 14, Y(v) - 4, f"{v // 1000} mil" if v else "0")
    meses = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
    for m, t in enumerate(meses):
        c.setFillColorRGB(*TAUPE); c.setFont(MD, 11); c.drawCentredString(X(m), y0 - 34, t)
    tons = {15: TAUPE, 20: BRANCO, 30: TRAV}
    larg = {15: 1.4, 20: 3, 30: 1.4}
    for nome, d in CEN:
        pts = [(X(m), Y(v)) for m, v in enumerate(mensal(d))]
        c.setStrokeColorRGB(*tons[d]); c.setLineWidth(larg[d]); c.drawPath(curva(c, pts), stroke=1, fill=0)
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(1.2); c.setDash(6, 5); c.line(x0, Y(2000), x1, Y(2000)); c.setDash()
    # totais
    x = 1150
    rotulo(c, x, 600, "NO ANO, LÍQUIDO", TAUPE, tam=11, esp=3)
    y = 540
    for nome, d in CEN:
        c.setStrokeColorRGB(*tons[d]); c.setLineWidth(larg[d]); c.line(x, y + 8, x + 28, y + 8)
        linhas(c, x + 42, y, [f"{nome}, {d} diárias"], 16, TRAV, maxw=310)
        linhas(c, x, y - 50, [br(sum(mensal(d)))], 40, BRANCO, maxw=350)
        y -= 115
    c.setStrokeColorRGB(*TAUPE); c.setLineWidth(1.2); c.setDash(6, 5); c.line(x, y + 8, x + 28, y + 8); c.setDash()
    linhas(c, x + 42, y, ["Aluguel tradicional, bruto"], 16, TRAV, maxw=310)
    linhas(c, x, y - 50, [br(24000)], 40, BRANCO, maxw=350)
    linhas(c, M, 60, ["Valor estimado, uma previsão. Não representa garantia de rentabilidade."], 14, TAUPE)

# 28 ficha técnica
@pagina
def ficha(c):
    fundo(c, TRAV)
    foto(c, of("012-059"), 1000, 0, 600, H, fx=0.45)
    aviso(c)
    rotulo(c, M, 780, "FICHA TÉCNICA", NOITE)
    dados = [("3 mil", "m² de terreno"), ("21", "pavimentos e rooftop"), ("323", "unidades"),
             ("17", "unidades por andar"), ("218", "vagas cobertas"), ("4", "elevadores panorâmicos")]
    for i, (n, d) in enumerate(dados):
        x = M + (i % 3) * 290; y = 600 - (i // 3) * 210
        linhas(c, x, y, [n], 72, GRAF, maxw=260)
        linhas(c, x, y - 44, [d], 18, CORPO, maxw=260)
    fio(c, M, 250, 900, cor=TAUPE)
    rotulo(c, M, 190, "ENTREGA", NOITE, tam=11, esp=3)
    linhas(c, M, 130, ["Dezembro de 2030"], 44, GRAF)

# 29 DAJ
@pagina
def daj(c):
    fundo(c, NOITE)
    rotulo(c, M, 780, "A INCORPORADORA", TAUPE)
    logo(c, "daj_branca_g", M, 560, 300)
    linhas(c, M, 470, ["Uma incorporadora que", "constrói para o investidor."], 40, BRANCO, maxw=640)
    linhas(c, M, 340, ["DAJ: Design e Arquitetura Juntos."], 20, TRAV)
    dados = [("+15 anos", "de experiência do CEO no mercado imobiliário, em uma empresa de Londrina"),
             ("1º", "short stay de Londrina: The One Palhano"),
             ("+70%", "do The One vendido em cinco meses"),
             ("2º", "projeto da incorporadora")]
    x = 900; y = 700
    for n, d in dados:
        fio(c, x, y + 50, W - M, cor=TAUPE, w=0.6)
        linhas(c, x, y - 10, [n], 44, BRANCO, maxw=200)
        ls, cur = [], ""
        for p in d.split():
            t = (cur + " " + p).strip()
            if pdfmetrics.stringWidth(t, L, 18) > 360: ls.append(cur); cur = p
            else: cur = t
        ls.append(cur)
        linhas(c, x + 230, y + 4, ls, 18, TRAV, entre=1.4, maxw=370)
        y -= 160

# 30 contracapa
@pagina
def contracapa(c):
    fundo(c, NOITE)
    logo(c, "theview_branca", W / 2 - 260, 430, 520)
    logo(c, "daj_branca_g", W / 2 - 75, 90, 150)

for f in paginas:
    f(cv); cv.showPage()
cv.save()
print(len(paginas), "páginas ->", OUT)
