"""Modo claro/escuro. Segue o aparelho; o botão no topo troca e guarda a escolha."""
import re
ICO_SOL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
ICO_LUA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
def aplica(s, padrao, outro, css_outro, css_botao, meta_cores):
    """padrao/outro: 'escuro' ou 'claro'. css_outro: regras do tema que não é o original."""
    s=re.sub(r'<script>/\* tema \*/[\s\S]*?</script>\n?','',s); s=re.sub(r'<style id="temaCss">[\s\S]*?</style>\n?','',s); s=re.sub(r'<script>\n/\* botão de tema[\s\S]*?</script>\n?','',s)
    cedo='''<script>/* tema */(function(){var t;try{t=localStorage.getItem("tema");}catch(e){}if(t!=="claro"&&t!=="escuro")t=(window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches)?"claro":"escuro";document.documentElement.setAttribute("data-tema",t);})();</script>
<style id="temaCss">
html{color-scheme:%s}html[data-tema="%s"]{color-scheme:%s}
%s
#tma{%s}#tma svg{width:20px;height:20px}
</style>
''' % ("dark" if padrao=="escuro" else "light", outro, "dark" if outro=="escuro" else "light", css_outro, css_botao)
    s=s.replace('</head>',cedo+'</head>',1)
    js='''<script>
/* botão de tema: sol/lua ao lado do menu */
(function(){
  var m=document.getElementById("mbtn"); if(!m) return; var H=document.documentElement, CORES=%s;
  var b=document.createElement("button"); b.type="button"; b.id="tma";
  function pinta(){ var t=H.getAttribute("data-tema"); b.innerHTML=t==="claro"?%r:%r; b.setAttribute("aria-label",t==="claro"?"Mudar para o modo escuro":"Mudar para o modo claro");
    var mt=document.querySelector('meta[name="theme-color"]'); if(mt) mt.setAttribute("content",CORES[t]); }
  b.addEventListener("click",function(){ var t=H.getAttribute("data-tema")==="claro"?"escuro":"claro"; H.setAttribute("data-tema",t); try{ localStorage.setItem("tema",t); }catch(e){} pinta(); });
  pinta(); var r=document.getElementById("rld"); m.parentNode.insertBefore(b, r||m);
})();
</script>
''' % (meta_cores, ICO_LUA, ICO_SOL)
    i=s.rfind('</body>'); return s[:i]+js+s[i:]
