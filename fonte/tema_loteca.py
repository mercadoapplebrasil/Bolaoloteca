import sys; sys.path.insert(0,'/home/claude/scripts')
from bl_tema import aplica
CLARO='''html[data-tema="claro"]{--bg:#F4EFE7;--bg2:#FFFFFF;--bg3:#F0EAE0;--line:#DDD5C8;--tx:#1B1B1B;--mut:#5E574E;--rosa:#A3000F;--gold:#8A6200}
html[data-tema="claro"] body{background:var(--bg);color:var(--tx)}
'''
BOTAO="flex:none;width:44px;height:44px;border:0;background:none;border-radius:50%;display:flex;align-items:center;justify-content:center;cursor:pointer;color:#8F887D;margin-left:auto;margin-right:-6px} #tma + #rld{margin-left:0"
f='/home/claude/bolaoloteca/index.html'
extra=open('/home/claude/scripts/tema_loteca_extra.css').read() if len(sys.argv)>1 else ''
s=open(f).read(); open(f,'w').write(aplica(s,'escuro','claro',CLARO+extra,BOTAO,'{claro:"#0A0A0A",escuro:"#121212"}'))
