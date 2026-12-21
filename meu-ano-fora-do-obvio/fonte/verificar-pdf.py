# Verifica o PDF: texto selecionável, frase na capa, prompt completo e ausência de JavaScript.
import subprocess, sys, re, unicodedata
pdf = "Meu Ano Fora do Óbvio.pdf"
EMOJI = re.compile("[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F]")
norm = lambda s: re.sub(r"\s+([,)])", r"\1", re.sub(r"\s+", " ", EMOJI.sub("", unicodedata.normalize("NFC", s)))).strip()
capa = subprocess.run(["pdftotext", "-f", "1", "-l", "1", pdf, "-"], capture_output=True, text=True).stdout
tudo = norm(subprocess.run(["pdftotext", pdf, "-"], capture_output=True, text=True).stdout)
txt = open("prompt-meu-ano-fora-do-obvio.txt", encoding="utf-8").read().split("\n---\n", 1)[1]
txt = txt.split("<!DOCTYPE html>")[0]  # o código do modelo é testado à parte (testar-modelo-do-pdf)
bruto = open(pdf, "rb").read()
falhas = []
if "Anexe este PDF" not in capa or "Toque em enviar." not in capa:
    falhas.append("capa sem a ação principal")
if not norm(capa).startswith("INSTRUÇÃO PARA A IA"):
    falhas.append("a primeira coisa lida na capa não é a instrução para a IA")
junto = re.sub(r"\s", "", tudo)  # linhas longas sem espaço quebram no PDF; compara sem espaços
faltando = [l for l in (norm(x) for x in txt.splitlines()) if l and re.sub(r"\s", "", l) not in junto]
if faltando:
    falhas.append(f"{len(faltando)} linhas do prompt não aparecem como texto: {faltando[:3]}")
for marca in (b"/JavaScript", b"/JS ", b"/OpenAction", b"/AA "):
    if marca in bruto:
        falhas.append(f"PDF contém {marca.decode()}")
print("OK: capa com a ação, prompt completo em texto selecionável, sem JavaScript." if not falhas else "\n".join(falhas))
sys.exit(1 if falhas else 0)
