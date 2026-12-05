"""Modo escuro do lotoavenida: gera as regras a partir do CSS claro (troca cor por cor, conforme a propriedade)."""
import re,sys; sys.path.insert(0,'/home/claude/scripts')
from bl_tema import aplica
FUNDO={'#fff':'#17203A','#ffffff':'#17203A','#fbf6ec':'#0E1528','#fbf8ef':'#0E1528','var(--creme)':'#0E1528','#eaf0fb':'#1D2A4D','var(--claro)':'#1D2A4D','#dce4f7':'#22315A','#f1ece0':'#1A2440','#f1ecdf':'#1A2440','#efe8d8':'#1A2440','#e7e0cf':'#1A2440','#e9e4dc':'#1A2440','#e5e0d2':'#1A2440','#e6ddcb':'#2B3757','var(--linha)':'#2B3757','#d9d2c3':'#2B3757',
       '#e7f6ec':'#12301F','#e3f7ea':'#12301F','#e4faec':'#12301F','#fde8dd':'#3A2015','#fff1b8':'#3A3210','#e6f0ff':'#1D2A4D'}
TEXTO={'#14213d':'#E8ECF5','var(--tinta)':'#E8ECF5','var(--verde3)':'#E8ECF5','#4a5468':'#A9B3C7','var(--cinza)':'#A9B3C7','#163a8f':'#A9C0FF','var(--verde)':'#A9C0FF','#122f75':'#A9C0FF','var(--verde2)':'#A9C0FF','#2d4fa8':'#A9C0FF',
       '#0e7a3e':'#5FD08B','#0f6b35':'#5FD08B','#178a47':'#5FD08B','#9a3412':'#FFB38A','var(--laranja)':'#FFB38A','#c2500f':'#FFB38A','#d9480f':'#FFB38A','#b42318':'#FF8A80','var(--verm)':'#FF8A80','#b3261e':'#FF8A80','#c8102e':'#FF8A80','#3a3f47':'#C9D1E0','#121212':'#E8ECF5'}
BORDA={'#c9d6f2':'#2B3757','var(--borda)':'#2B3757','#e6ddcb':'#2B3757','var(--linha)':'#2B3757','#dce4f7':'#2B3757','#eaf0fb':'#2B3757','var(--claro)':'#2B3757','#d9d2c3':'#2B3757','#e5e0d2':'#2B3757','#e7e0cf':'#2B3757','#fff':'#2B3757','#163a8f':'#5C7BD6','var(--verde)':'#5C7BD6','#14213d':'#5C7BD6'}
TOK=r'#[0-9a-fA-F]{3,8}\b|var\(--[a-z0-9]+\)'
def troca(val,mapa):
    mud=[False]
    def f(m):
        k=m.group(0).lower()
        if k in mapa: mud[0]=True; return mapa[k]
        return m.group(0)
    return re.sub(TOK,f,val),mud[0]
def gera(css, pular=()):
    css=re.sub(r'/\*[\s\S]*?\*/','',css); out=[]
    for m in re.finditer(r'([^{}@]+)\{([^{}]*)\}',css):
        sel=m.group(1).strip(); 
        if not sel or sel.startswith(('from','to')) or re.match(r'^[\d%, ]+$',sel) or sel==':root' or '#ntf' in sel or '#tma' in sel or '#rld' in sel or any(p in sel for p in pular): continue
        decl=[]
        for d in m.group(2).split(';'):
            if ':' not in d: continue
            p,v=d.split(':',1); p=p.strip().lower(); v=v.strip()
            if p in('background','background-color'): nv,ok=troca(v,FUNDO); 
            elif p=='color' or p=='fill' or p=='stroke': nv,ok=troca(v,TEXTO)
            elif p.startswith('border') and p not in('border-radius',) and 'radius' not in p:
                nv,ok=troca(v,BORDA)
                if ok:
                    c=re.findall(TOK,nv); p2={'border':'border-color','border-top':'border-top-color','border-bottom':'border-bottom-color','border-left':'border-left-color','border-right':'border-right-color'}.get(p,p)
                    if p2!=p and c: p,nv=p2,c[-1]
            else: continue
            if ok: decl.append(p+':'+nv)
        if decl:
            ss=','.join('html[data-tema="escuro"] '+x.strip() if not x.strip().startswith(('html','body')) else 'html[data-tema="escuro"] '+x.strip().replace('html','',1).strip() for x in sel.split(','))
            out.append(ss+'{'+';'.join(decl)+'}')
    return '\n'.join(out)
BOT="flex:none;width:44px;height:44px;border:0;background:none;border-radius:50%;display:flex;align-items:center;justify-content:center;cursor:pointer;"
NTF='''html[data-tema="escuro"] #ntf .cx{background:#17203A;border-color:#2B3757;color:#E8ECF5}
html[data-tema="escuro"] #ntf b.t{color:#E8ECF5}html[data-tema="escuro"] #ntf span.s,html[data-tema="escuro"] #ntf .x{color:#A9B3C7}
html[data-tema="escuro"] #ntf .ic,html[data-tema="escuro"] #ntf ol li::before{background:#22315A;color:#E8ECF5}html[data-tema="escuro"] #ntf .ic svg{stroke:#A9C0FF}
html[data-tema="escuro"] #ntf .cta{background:#3D63D1}html[data-tema="escuro"] #ntf .cta.ok{background:#0E7A3E}
html[data-tema="escuro"] #ntf .cta.alt{background:none;border-color:#3A4A75;color:#E8ECF5}html[data-tema="escuro"] #ntf .er{color:#FF8A80}
'''
def roda(f, botao, extra=''):
    s=open(f).read()
    s2=re.sub(r'<style id="temaCss">[\s\S]*?</style>\n?','',s)
    css=''.join(re.findall(r'<style[^>]*>([\s\S]*?)</style>',s2))
    regras='html[data-tema="escuro"] body{background:#0E1528;color:#E8ECF5}\n'+gera(css)+'\n'+NTF+extra
    open(f,'w').write(aplica(s,'claro','escuro',regras,botao,'{claro:"#163A8F",escuro:"#0E1528"}'))
    return len(regras)
if __name__=="__main__":
    ex=open('/home/claude/scripts/tema_avenida_extra.css').read() if len(sys.argv)>1 else ''
    print(roda('/home/claude/lotoavenida/index.html', BOT+"position:fixed;top:18px;right:74px;z-index:40;color:#163A8F;background:rgba(255,255,255,.85);box-shadow:0 1px 6px rgba(20,33,61,.18)} #tma:has(+ #rld){right:124px", ex))
    print(roda('/home/claude/lotoavenida/boloes/index.html', BOT+"color:#C9D6F2;margin-left:auto;margin-right:-8px;width:34px} #tma + #rld{margin-left:0", ex))
