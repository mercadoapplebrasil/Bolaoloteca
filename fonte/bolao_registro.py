"""Bolão da Loteca registrado na Caixa: tira o "On-line em breve", grava restam e o valor da cota da Caixa
e publica o aviso.json (notificação "à venda" em até 3 min). Rodar na raiz do repositório:
    python3 fonte/bolao_registro.py <restam> ["R$ 37,03"]
Depois: git add -A, commit e push."""
import json, re, sys
def atualiza(fn):
    d = json.load(open('dados.json', encoding='utf-8')); fn(d)
    open('dados.json', 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
    s = open('index.html', encoding='utf-8').read()
    s, n = re.subn(r'(<script type="application/json" id="dados">).*?(</script>)',
                   lambda m: m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(2), s, count=1, flags=re.S)
    assert n == 1; open('index.html', 'w', encoding='utf-8').write(s); return d
if __name__ == "__main__":
    restam = int(sys.argv[1]); valor = sys.argv[2] if len(sys.argv) > 2 else None
    def f(d):
        b = d['bolao']; b.pop('registrado', None); b['restam'] = restam
        if valor: b['valor'] = valor
    d = atualiza(f); b = d['bolao']
    hora = re.search(r'T(\d\d):(\d\d)', d['fechamento']); h = int(hora.group(1)); m = hora.group(2)
    aviso = {"id": "%s-a-venda" % d['concurso'], "titulo": "🍀 Bolão da Loteca %s à venda" % d['concurso'],
             "texto": "Prêmio estimado %s · %s · %s cotas de %s · compra on-line até %sh%s" % (d['premio'], b['formato'], b['cotas'], b['valor'], h, '' if m == '00' else m),
             "url": "/#bolao"}
    open('aviso.json', 'w', encoding='utf-8').write(json.dumps(aviso, ensure_ascii=False))
    print(b); print(aviso)
