"""Menu "Configurar notificações" (por tipo de aviso) nos sites com push. Bloco entre <!--ntfcfg--> e <!--/ntfcfg--> antes de </body>.
Uso: python3 ntfcfg.py <arquivo.html> <site: loteca|avenida|santos>"""
import sys, re, json
OPC = {
 "loteca": [["inicio","Bola rolando","quando começa um jogo do bolão"],["gol","Gols","cada gol dos jogos do bolão, na hora"],["fim","Fim de jogo e resumo","placar final e os acertos do dia"],["aviso","Avisos do bolão","bolão à venda e lembretes"]],
 "avenida": [["sorteio","Hora do sorteio","quando o sorteio vai começar"],["resultado","Resultados","os números sorteados"],["aviso","Bolões e avisos","bolão novo e lembretes"]],
 "santos": [["noticia","Notícias do Peixe","o resumo das principais notícias"],["jogo","Dia de jogo","início e placar final dos jogos do Santos"]],
}
BLOCO = r'''<!--ntfcfg-->
<style>
#ntfCfg{max-width:680px;margin:18px auto;padding:0 16px;font-size:15px}
#ntfCfg .nc-b{width:100%;display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:50px;padding:0 16px;border-radius:14px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font:inherit;font-weight:700;cursor:pointer;text-align:left}
#ntfCfg .nc-b svg{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
#ntfCfg .nc-b span{display:flex;align-items:center;gap:10px}
#ntfCfg .nc-p{margin-top:8px;padding:6px 16px 14px;border-radius:14px;border:1.5px solid rgba(128,128,128,.4)}
#ntfCfg label{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;border-bottom:1px solid rgba(128,128,128,.25);cursor:pointer}
#ntfCfg label b{display:block;font-weight:700}
#ntfCfg label small{display:block;font-size:13px;opacity:.72;margin-top:2px}
#ntfCfg input{appearance:none;-webkit-appearance:none;flex:none;width:50px;height:30px;border-radius:99px;background:rgba(128,128,128,.45);position:relative;cursor:pointer;margin:0;transition:background .15s}
#ntfCfg input::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.35);transition:transform .15s}
#ntfCfg input:checked{background:#1c9a4b}
#ntfCfg input:checked::after{transform:translateX(20px)}
#ntfCfg input:focus-visible{outline:3px solid #2f7bf5;outline-offset:2px}
#ntfCfg .nc-s{margin:10px 0 0;font-size:13px;opacity:.75;min-height:18px}
#ntfCfg .nc-x{margin-top:8px;min-height:44px;padding:0 4px;border:0;background:transparent;color:inherit;font:inherit;font-size:14px;font-weight:700;text-decoration:underline;cursor:pointer}
@media(prefers-reduced-motion:reduce){#ntfCfg input,#ntfCfg input::after{transition:none}}
</style>
<script>/* Configurar notificações: cada pessoa escolhe os tipos de aviso que quer receber neste aparelho */(function(){
var SITE="__SITE__",OPC=__OPC__,URL_AV="https://script.google.com/macros/s/AKfycbwTXmlf5700IKkkn9KEol27qTDa4AaQzSnj7fDVmZSCJBTBgXOPOsgkc29HC7PqpWewgQ/exec",CH="ntf-off-"+SITE;
if(!("serviceWorker" in navigator)||!("PushManager" in window)||!("Notification" in window)) return;
function off(){ try{ return JSON.parse(localStorage.getItem(CH)||"[]"); }catch(e){ return []; } }
function manda(sub,lista){ return fetch(URL_AV,{method:"POST",mode:"no-cors",body:JSON.stringify({acao:"entra",site:SITE,endpoint:sub.endpoint,off:lista})}); }
function monta(sub){ if(document.getElementById("ntfCfg")) return;
 var s=document.createElement("section"); s.id="ntfCfg"; s.setAttribute("aria-label","Configurar notificações");
 var b=document.createElement("button"); b.type="button"; b.className="nc-b"; b.setAttribute("aria-expanded","false"); b.setAttribute("aria-controls","ntfCfgP");
 b.innerHTML='<span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9a6 6 0 1 1 12 0c0 6 2.5 7 2.5 7h-17S6 15 6 9zM10 20a2 2 0 0 0 4 0"/></svg>Configurar notificações</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
 var p=document.createElement("div"); p.className="nc-p"; p.id="ntfCfgP"; p.hidden=true; var st=document.createElement("p"); st.className="nc-s"; st.setAttribute("role","status");
 var atual=off(), t=null;
 function salva(){ var l=[]; p.querySelectorAll("input").forEach(function(i){ if(!i.checked) l.push(i.value); }); try{ localStorage.setItem(CH,JSON.stringify(l)); }catch(e){}
  st.textContent="Salvando…"; clearTimeout(t); t=setTimeout(function(){ manda(sub,l).then(function(){ st.textContent=l.length===OPC.length?"Salvo. Você não vai receber nenhum aviso deste site.":"Salvo. Vale para este aparelho."; },function(){ st.textContent="Não deu para salvar agora. Confira a internet e tente de novo."; }); },500); }
 OPC.forEach(function(o){ var lb=document.createElement("label"),tx=document.createElement("span"),n=document.createElement("b"),d=document.createElement("small"),i=document.createElement("input");
  n.textContent=o[1]; d.textContent=o[2]; tx.appendChild(n); tx.appendChild(d); i.type="checkbox"; i.setAttribute("role","switch"); i.value=o[0]; i.checked=atual.indexOf(o[0])<0; i.addEventListener("change",salva); lb.appendChild(tx); lb.appendChild(i); p.appendChild(lb); });
 p.appendChild(st);
 var x=document.createElement("button"); x.type="button"; x.className="nc-x"; x.textContent="Desativar todas as notificações";
 x.addEventListener("click",function(){ x.disabled=true; fetch(URL_AV,{method:"POST",mode:"no-cors",body:JSON.stringify({acao:"sai",site:SITE,endpoint:sub.endpoint})}).catch(function(){}).then(function(){ return sub.unsubscribe(); }).then(function(){ try{ localStorage.removeItem(CH); }catch(e){} p.textContent=""; var f=document.createElement("p"); f.className="nc-s"; f.textContent="Notificações desativadas neste aparelho. Para voltar, recarregue a página e toque em Ativar notificações."; p.appendChild(f); },function(){ x.disabled=false; st.textContent="Não deu para desativar agora. Tente de novo."; }); });
 p.appendChild(x);
 b.addEventListener("click",function(){ p.hidden=!p.hidden; b.setAttribute("aria-expanded",String(!p.hidden)); });
 s.appendChild(b); s.appendChild(p);
 var f=document.querySelector("footer"); if(f&&f.parentNode) f.parentNode.insertBefore(s,f); else document.body.appendChild(s);
 if(location.hash==="#notificacoes"){ p.hidden=false; b.setAttribute("aria-expanded","true"); s.scrollIntoView(); }
 if(atual.length) manda(sub,atual).catch(function(){});   /* reenvia: o cadastro pode ter sido refeito */
}
function confere(){ navigator.serviceWorker.getRegistration().then(function(r){ return r&&r.pushManager.getSubscription(); }).then(function(sub){ if(sub) monta(sub); }).catch(function(){}); }
confere(); var n=0, iv=setInterval(function(){ if(++n>20||document.getElementById("ntfCfg")){ clearInterval(iv); return; } confere(); },3000);
})();</script>
<!--/ntfcfg-->
'''
arq, site = sys.argv[1], sys.argv[2]
s = open(arq, encoding='utf-8').read()
s = re.sub(r'<!--ntfcfg-->.*?<!--/ntfcfg-->\n?', '', s, flags=re.S)
b = BLOCO.replace('__SITE__', site).replace('__OPC__', json.dumps(OPC[site], ensure_ascii=False))
assert s.count('</body>') == 1
open(arq, 'w', encoding='utf-8').write(s.replace('</body>', b + '</body>'))
print('ok', arq, site)
