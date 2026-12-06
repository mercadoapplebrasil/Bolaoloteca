# Botão "atualizar" no topo, só quando o site está aberto como app (Tela de Início). Padrão de todos os sites.
import sys,re
CFG={ # repo: (seletor do elemento antes do qual o botão entra, css extra)
 "goldopeixe":("header.top > *","#rld{position:absolute;top:10px;left:12px;color:#f5f6f4;z-index:5}"),
 "carnitabbq1":(".topo .btn.zap","#rld{color:#6b1616;margin-left:auto;width:36px}html.app .topo .wrap{gap:6px}html.app .topo .btn.zap{margin-left:0}@media(max-width:480px){html.app .marca small{display:none!important}html.app .marca img{grid-row:auto}html.app .topo .btn.zap{padding-left:9px;padding-right:9px;font-size:13px;letter-spacing:.04em}}"),
 "site-mercadoapple":(".topo .igTopo","#rld{color:#fff;margin-left:auto;width:34px}html.app .topo .igTopo{margin-left:0}@media(max-width:480px){html.app .topo .mio{gap:6px}html.app .topo .marca b{font-size:15px}html.app .topo .igTopo{width:34px;height:34px}html.app .topo .bt.zap{padding-left:10px;padding-right:10px;font-size:13px}}@media(max-width:350px){html.app .topo .igTopo{display:none}}"),
 "jcledmidia":("header .mini","#rld{color:#fff;margin-left:auto}html.app header.top{flex-wrap:nowrap;gap:8px}html.app header .mini{margin-left:0}@media(max-width:400px){html.app header .mini{padding:0 12px}}@media(max-width:340px){html.app header .brand small{display:none}}"),
}
d=sys.argv[1]; sel,css=CFG[d]; f="/home/claude/%s/index.html"%d; s=open(f).read()
s=re.sub(r'<!--rld-->.*?<!--/rld-->\n?','',s,flags=re.S)
bloco='''<!--rld--><style>#rld{display:none;flex:none;width:40px;height:40px;border:0;background:none;border-radius:50%%;align-items:center;justify-content:center;cursor:pointer;opacity:.72;padding:0;-webkit-tap-highlight-color:transparent}html.app #rld{display:flex}#rld svg{width:20px;height:20px}#rld.gira svg{animation:rldg .7s linear infinite}@keyframes rldg{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){#rld.gira svg{animation:none}}%s</style>
<script>/* Atualizar: aparece só no modo app (Tela de Início), onde não existe o botão do navegador */(function(){var app=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;if(!app)return;document.documentElement.classList.add('app');var a=document.querySelector(%r);if(!a)return;var b=document.createElement('button');b.id='rld';b.type='button';b.title='Atualizar';b.setAttribute('aria-label','Atualizar a página');b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.3 6.200"/><path d="M20 4v7h-7"/></svg>';b.onclick=function(){b.classList.add('gira');location.reload()};a.parentNode.insertBefore(b,a);var t=0;document.addEventListener('visibilitychange',function(){if(document.hidden)t=Date.now();else if(t&&Date.now()-t>180000)location.reload()})})();</script><!--/rld-->
'''%(css,sel)
if 'script-src \'self\';' in s:  # site com CSP: script tem de ser arquivo
    import re as _r
    m=_r.search(r'<script>(.*?)</script><!--/rld-->',bloco,_r.S); open('/home/claude/%s/rld.js'%d,'w').write(m.group(1)+'\n'); bloco=bloco.replace(m.group(0),'<script src="rld.js"></script><!--/rld-->')
assert s.count('</body>')==1; s=s.replace('</body>',bloco+'</body>'); open(f,'w').write(s); print(d,'ok')
