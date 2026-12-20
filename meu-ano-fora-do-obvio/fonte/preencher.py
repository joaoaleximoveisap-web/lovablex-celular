# Preenche o modelo HTML com um arquivo de dados JSON.
# Uso: python3 fonte/preencher.py modelo/modelo.html dados.json saida.html
import json, re, sys
modelo, dados, saida = sys.argv[1:4]
d = json.dumps(json.load(open(dados, encoding="utf-8")), ensure_ascii=False, indent=1)
html = open(modelo, encoding="utf-8").read()
html = re.sub(r'(<script id="dados" type="application/json">).*?(</script>)',
              lambda m: m.group(1) + "\n" + d + "\n" + m.group(2), html, count=1, flags=re.S)
open(saida, "w", encoding="utf-8").write(html)
