"""Botão discreto de atualizar no topo, só no modo app (Tela de Início), e recarga ao voltar para o app."""
import re
def aplica(s, css):
    s=re.sub(r'<script>\n/\* botão atualizar[\s\S]*?</script>\n?','',s)
    js='''<script>
/* botão atualizar: no app da Tela de Início não existe o recarregar do navegador */
(function(){
  var app=window.navigator.standalone===true||(window.matchMedia&&matchMedia("(display-mode: standalone)").matches);
  var m=document.getElementById("mbtn"); if(!app||!m) return;
  var st=document.createElement("style"); st.textContent=%r+" #rld svg{width:20px;height:20px} #rld.gira svg{animation:rldg .7s linear infinite} @keyframes rldg{to{transform:rotate(360deg)}} @media (prefers-reduced-motion:reduce){#rld.gira svg{animation:none}}"; document.head.appendChild(st);
  var b=document.createElement("button"); b.type="button"; b.id="rld"; b.setAttribute("aria-label","Atualizar a página");
  b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/></svg>';
  b.addEventListener("click",function(){ b.classList.add("gira"); location.reload(); });
  m.parentNode.insertBefore(b,m);
  /* voltou para o app depois de um tempo fora: atualiza sozinho */
  var saiu=0; document.addEventListener("visibilitychange",function(){ if(document.hidden){ saiu=Date.now(); return; }
    if(saiu && Date.now()-saiu>180000 && !(window.speechSynthesis&&speechSynthesis.speaking)) location.reload(); });
})();
</script>
''' % css
    i=s.rfind('</body>'); return s[:i]+js+s[i:]
if __name__=="__main__":
    base="#rld{flex:none;width:44px;height:44px;border:0;background:none;border-radius:50%%;display:flex;align-items:center;justify-content:center;cursor:pointer;%s}"
    for f,css in (('/home/claude/bolaoloteca/index.html', base % "color:#8F887D;margin-left:auto;margin-right:-2px"),
                  ('/home/claude/lotoavenida/index.html', base % "position:fixed;top:18px;right:74px;z-index:40;color:#163A8F;background:rgba(255,255,255,.85);box-shadow:0 1px 6px rgba(20,33,61,.18)"),
                  ('/home/claude/lotoavenida/boloes/index.html', base % "color:#C9D6F2;margin-left:auto;margin-right:-8px;width:34px")):
        s=open(f).read(); open(f,'w').write(aplica(s,css)); print(f)
