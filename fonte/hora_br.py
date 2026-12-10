"""Hora de Brasília no topo dos sites de informação (10/12/2026).
Linha "Agora: 03h26 em Brasília", atualizada sozinha a cada 15 s, sempre no fuso de Brasília (America/Sao_Paulo),
mesmo para quem abre de outro fuso. Bloco entre <!--hora--> e <!--/hora--> antes de </body>; rodar de novo substitui.
Uso: python3 hora_br.py <arquivo.html> <site> [--bloco-em <arquivo>]   sites: folhinha, bettrack, tnv, santos"""
import sys, re, json
ALVO = {  # elemento depois do qual a linha entra
    'folhinha': '#hoje', 'bettrack': '#hoje', 'tnv': '#resumo', 'santos': '.toprow2 p .espaco',
}
SOBE = {'folhinha': 'p'}  # sobe até o <p> que contém o alvo
BLOCO = '''<!--hora-->
<style>.hora-br{display:block;margin:6px 0 0;font-size:15px;line-height:1.35;opacity:.9}.hora-br b{font-variant-numeric:tabular-nums}</style>
<script>/* hora de Brasília no topo, sempre no fuso de Brasília */(function(){
var a=document.querySelector(__ALVO__);if(!a)return;var s=__SOBE__;if(s&&a.closest(s))a=a.closest(s);
var p=document.createElement("span");p.className="hora-br";a.insertAdjacentElement("afterend",p);
var f;try{f=new Intl.DateTimeFormat("pt-BR",{timeZone:"America/Sao_Paulo",hour:"2-digit",minute:"2-digit"});}catch(e){return;}
function t(){var h=f.format(new Date()).replace(":","h");p.innerHTML="Agora: <b>"+h+"</b> em Brasília";}
t();setInterval(t,15000);document.addEventListener("visibilitychange",function(){if(!document.hidden)t();});
})();</script>
<!--/hora-->
'''
def bloco(site):
    return BLOCO.replace('__ALVO__', json.dumps(ALVO[site])).replace('__SOBE__', json.dumps(SOBE.get(site)))
if __name__ == '__main__':
    arq, site = sys.argv[1], sys.argv[2]
    s = open(arq, encoding='utf-8').read()
    s = re.sub(r'<!--hora-->.*?<!--/hora-->\n?', '', s, flags=re.S)
    b = bloco(site); assert s.count('</body>') == 1
    open(arq, 'w', encoding='utf-8').write(s.replace('</body>', b + '</body>'))
    if '--bloco-em' in sys.argv: open(sys.argv[sys.argv.index('--bloco-em') + 1], 'w', encoding='utf-8').write(b)
    print('ok', arq, site)
