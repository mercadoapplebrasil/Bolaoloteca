"""Cartão de notificações (web push próprio) — compacto, no topo. Usado no bolaoloteca e no lotoavenida."""
import re
EXEC="https://script.google.com/macros/s/AKfycbwTXmlf5700IKkkn9KEol27qTDa4AaQzSnj7fDVmZSCJBTBgXOPOsgkc29HC7PqpWewgQ/exec"
CHAVE="BP3mwAw_Cx5-83M1JYOlnMAJ0fv8g3hyv7MVThqGEl4BeL98MdwdPLU9Um1q1laZitIfcnqsvvOGoZaqeN5eSPw"

def bloco(site, titulo, sub, app, c):
    return f'''<section id="ntf" hidden aria-label="Notificações">
  <style>
  #ntf{{max-width:680px;margin:12px auto 0;padding:0 16px;box-sizing:border-box}}
  #ntf [hidden]{{display:none!important}}
  #ntf .cx{{position:relative;background:{c["fundo"]};border:1px solid {c["borda"]};border-radius:14px;padding:12px 12px 12px 14px;color:{c["tx"]}}}
  #ntf .ln{{display:flex;align-items:center;gap:12px;padding-right:40px}}
  #ntf .ic{{flex:none;width:40px;height:40px;border-radius:50%;background:{c["icbg"]};display:flex;align-items:center;justify-content:center}}
  #ntf .ic svg{{width:22px;height:22px}}
  #ntf b.t{{display:block;font-size:16px;line-height:1.25;font-weight:700;color:{c["tit"]}}}
  #ntf span.s{{display:block;font-size:14px;line-height:1.35;color:{c["mut"]};margin-top:2px}}
  #ntf .x{{position:absolute;top:2px;right:2px;width:44px;height:44px;border:0;background:none;color:{c["mut"]};cursor:pointer;display:flex;align-items:center;justify-content:center;border-radius:50%}}
  #ntf .x svg{{width:18px;height:18px}}
  #ntf .cta{{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;min-height:46px;margin-top:10px;border:0;border-radius:10px;background:{c["cta"]};color:{c["ctatx"]};font:inherit;font-weight:700;font-size:16px;cursor:pointer}}
  #ntf .cta.alt{{background:none;border:1.5px solid {c["borda2"]};color:{c["tit"]}}}
  #ntf .cta.ok{{background:#0E7A3E;color:#fff;cursor:default}}
  #ntf .cta .sv{{width:18px;height:18px;transition:transform .2s}}
  #ntf .cta[aria-expanded="true"] .sv{{transform:rotate(180deg)}}
  #ntf ol{{margin:10px 0 2px;padding:0;list-style:none;counter-reset:p;font-size:15px;line-height:1.4}}
  #ntf ol li{{counter-increment:p;display:flex;gap:10px;align-items:flex-start;padding:6px 0}}
  #ntf ol li::before{{content:counter(p);flex:none;width:24px;height:24px;border-radius:50%;background:{c["icbg"]};color:{c["tit"]};font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center}}
  #ntf ol svg{{width:16px;height:16px;vertical-align:-3px}}
  #ntf .er{{margin:8px 0 0;font-size:14px;color:{c["erro"]}}}
  @media (prefers-reduced-motion:reduce){{#ntf .cta .sv{{transition:none}}}}
  </style>
  <div class="cx">
    <div class="ln">
      <span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="{c["icone"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10 20a2 2 0 0 0 4 0"/></svg></span>
      <span><b class="t">{titulo}</b><span class="s" id="ntfSub">{sub}</span></span>
    </div>
    <button type="button" class="x" id="ntfX" aria-label="Fechar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
    <button type="button" class="cta" id="ntfBtn" hidden>Ativar notificações</button>
    <button type="button" class="cta alt" id="ntfComo" aria-expanded="false" aria-controls="ntfPassos" hidden>Como ativar no iPhone <svg class="sv" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>
    <ol id="ntfPassos" hidden>
      <li><span>No Safari, toque em <b>Compartilhar</b> <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></span></li>
      <li><span>Escolha <b>Adicionar à Tela de Início</b> e deixe <b>Abrir como app web</b> ligado</span></li>
      <li><span>Abra o app <b>{app}</b> pelo ícone e toque em <b>Ativar notificações</b></span></li>
    </ol>
    <p class="er" id="ntfErr" role="alert" hidden></p>
  </div>
</section>'''

def script(site, pronto):
    return '''<script>
/* notificações próprias (web push, sem serviço de terceiros). No iPhone só funciona com o site na Tela de Início. */
(function(){
  var URL_AVISOS="%s", CHAVE="%s", SITE="%s";
  function $(i){ return document.getElementById(i); }
  var sec=$("ntf"), btn=$("ntfBtn"), como=$("ntfComo"), pas=$("ntfPassos"), sub=$("ntfSub"), err=$("ntfErr"), x=$("ntfX");
  if(!sec||!URL_AVISOS) return;
  try{ if(Date.now()-(+localStorage.getItem("av_nao")||0)<7*864e5) return; }catch(e){}
  x.addEventListener("click",function(){ sec.hidden=true; try{ localStorage.setItem("av_nao",String(Date.now())); }catch(e){} });
  var ua=navigator.userAgent, ios=/iPhone|iPad|iPod/.test(ua)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
  var app=window.navigator.standalone===true||(window.matchMedia&&matchMedia("(display-mode: standalone)").matches);
  var pode=("serviceWorker" in navigator)&&("PushManager" in window)&&("Notification" in window);
  if(ios&&!app){ sec.hidden=false; como.hidden=false;
    como.addEventListener("click",function(){ var a=como.getAttribute("aria-expanded")!=="true"; como.setAttribute("aria-expanded",a?"true":"false"); pas.hidden=!a; }); return; }
  if(!pode||Notification.permission==="denied") return;
  function falha(m){ err.hidden=false; err.textContent=m; }
  function chave(){ var b=atob(CHAVE.replace(/-/g,"+").replace(/_/g,"/")), o=new Uint8Array(b.length); for(var i=0;i<b.length;i++) o[i]=b.charCodeAt(i); return o; }
  function manda(s){ return fetch(URL_AVISOS,{method:"POST",mode:"no-cors",body:JSON.stringify({acao:"entra",site:SITE,endpoint:s.endpoint})}).catch(function(){}); }
  function mostra(){ sec.hidden=false; btn.hidden=false; btn.disabled=false; btn.className="cta"; btn.textContent="Ativar notificações"; }
  var REG=navigator.serviceWorker.register("/sw.js");
  /* quem já ativou não vê o cartão de novo */
  REG.then(function(r){ return r.pushManager.getSubscription(); }).then(function(s){ if(s) manda(s); else mostra(); }).catch(mostra);
  btn.addEventListener("click",function(){ err.hidden=true; btn.disabled=true; btn.textContent="Ativando…";
    Promise.resolve(Notification.requestPermission()).then(function(p){ if(p!=="granted") throw "neg";
      return REG.then(function(){ return navigator.serviceWorker.ready; }).then(function(r){ return r.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:chave()}); });
    }).then(function(s){ return manda(s); }).then(function(){ btn.className="cta ok"; btn.textContent="Notificações ativadas ✓"; sub.textContent="%s"; x.hidden=true; setTimeout(function(){ sec.hidden=true; },4500); })
    .catch(function(e){ mostra(); falha(e==="neg"?"Você não permitiu as notificações. Dá para liberar depois nos Ajustes do aparelho.":"Não deu para ativar agora. Tente de novo em instantes."); });
  });
})();
</script>''' % (EXEC,CHAVE,site,pronto)

def aplica(s, antes, site, titulo, sub, app, pronto, cores):
    # tira versões antigas (cartão "avisos", estilo e script)
    for ident in ('avisos','ntf'):
        m=re.search(r'<section[^>]*id="%s"[\s\S]*?</section>\s*'%ident,s)
        if m: s=s[:m.start()]+s[m.end():]
    s=re.sub(r'<style>\n\.avs\{[\s\S]*?</style>\n','',s)
    s=re.sub(r'<script>\n/\* (avisos|notificações) própri[oa]s \(web push[\s\S]*?</script>\n?','',s)
    assert 'id="avBtn"' not in s and 'avPassos' not in s, "sobrou resto do cartão antigo"
    assert s.count(antes)==1
    s=s.replace(antes,bloco(site,titulo,sub,app,cores)+'\n\n'+antes)
    i=s.rfind('</body>'); return s[:i]+script(site,pronto)+'\n'+s[i:]

LOTECA=dict(fundo="#1E1E1E",borda="#3A3A3A",borda2="#555",tx="#F6F2EC",tit="#fff",mut="#B9B2A7",icbg="#2E2E2E",icone="#FF5A52",cta="#D5261F",ctatx="#fff",erro="#ff8a80")
AVENIDA=dict(fundo="#fff",borda="#C9D6F2",borda2="#C9D6F2",tx="#14213D",tit="#163A8F",mut="#4A5468",icbg="#EAF0FB",icone="#163A8F",cta="#163A8F",ctatx="#fff",erro="#B42318")
if __name__=="__main__":
    f='/home/claude/bolaoloteca/index.html'; s=open(f).read()
    open(f,'w').write(aplica(s,'<div class="hero">','loteca','Ative as notificações','Gol dos nossos jogos e placar final, na hora.','Bolão Loteca','Pronto! Você recebe os gols e o placar final.',LOTECA))
    f='/home/claude/lotoavenida/index.html'; s=open(f).read()
    open(f,'w').write(aplica(s,'<div class="hero">','avenida','Ative as notificações','Hora do sorteio e bolão novo, no seu celular.','Lotérica Avenida','Pronto! Você recebe a hora do sorteio e os bolões novos.',AVENIDA))
    f='/home/claude/lotoavenida/boloes/index.html'; s=open(f).read()
    open(f,'w').write(aplica(s,'<div class="hero" id="topo">','avenida','Ative as notificações','Hora do sorteio e bolão novo, no seu celular.','Lotérica Avenida','Pronto! Você recebe a hora do sorteio e os bolões novos.',AVENIDA))
    print("ok")
