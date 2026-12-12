#!/usr/bin/env python3
"""Especial da eleição do Santos no Gol do Peixe (pedido do Vila, 11/12/2026).

  python3 scripts/gp_eleicao.py bloco
      (re)coloca o bloco <!--eleicao--> no index.html, logo depois da frase de missão.

  python3 scripts/gp_eleicao.py resultado --vencedor 3 --votos 1:1200,2:2300,3:4100 \
        --fonte "ge" --url https://... --quando "12/12/2026 18h40" [--brancos 50] [--conselho "texto"]
      grava o resultado oficial em dados/eleicao.json. SÓ com fonte que traga os números.

  python3 scripts/gp_eleicao.py lance --hora 10h05 --texto "..." --fonte "A Tribuna" --url https://...
      acrescenta um fato do dia (com fonte) na lista "Minuto a minuto".

O bloco aparece sozinho pela hora de Brasília:
  até 12/12 0h  véspera · 12/12 até 10h contagem para abrir · 10h–17h votação aberta ·
  depois das 17h apuração · com resultado: placar · domingo 13/12: homenagem ao eleito ·
  de 14/12 em diante: some.
Regra do site: candidatos na ordem do número da chapa, com o mesmo espaço; só fato com fonte.
"""
import argparse, json, os, re, sys

D = '/home/claude/goldopeixe'
JS = os.path.join(D, 'dados', 'eleicao.json')

BASE = {
    "abre": "2026-12-12T10:00:00-03:00",
    "fecha": "2026-12-12T17:00:00-03:00",
    "homenagem": "2026-12-13",
    "mandato": "2027-2029",
    "chapas": [
        {"n": 1, "nome": "Lutar com fé e com ardor", "presidente": "Ivan Luduvice", "vice": "Wladimir Mattos", "lado": "Oposição"},
        {"n": 2, "nome": "Aliança santista", "presidente": "Maurício Maruca", "vice": "José Renato Quaresma", "lado": "Oposição"},
        {"n": 3, "nome": "Aqui é Santos", "presidente": "Marcelo Teixeira", "vice": "Fernando Bonavides", "lado": "Atual presidente, tenta a reeleição"},
    ],
    "como": [
        "Votação das 10h às 17h (horário de Brasília), presencial ou pela internet.",
        "Presencial: totens no ginásio da Vila Belmiro.",
        "Internet: site oficial da eleição, votasantosfc.com.br.",
        "Vota o sócio do Sócio Rei com 18 anos ou mais, pelo menos 3 anos de associação e mensalidades em dia até 7/12.",
        "Também são eleitas as 150 cadeiras do Conselho Deliberativo. Chapa com 50% dos votos leva todas; sem isso, a divisão é proporcional.",
    ],
    "fontes": [
        {"n": "Terra", "u": "https://www.terra.com.br/esportes/santos/como-funciona-a-eleicao-no-santos-entenda-formato-e-veja-candidatos-a-presidente,ccda1251fa24c4524620af5a624bcff7ilvrktqo.html"},
        {"n": "CBN Santos", "u": "https://www.cbnsantos.com.br/noticias/esporte/eleicao-do-santos.html"},
        {"n": "Diário do Grande ABC", "u": "https://www.dgabc.com.br/Noticia/4373584/como-funciona-a-eleicao-no-santos-entenda-formato-e-veja-candidatos-a-presidente"},
    ],
    "lances": [],
    "resultado": None,
}

BLOCO = r'''<!--eleicao--><style>
#eleicao{background:#0b0c0b;color:#f5f6f4;border-radius:18px;padding:18px 16px 16px;margin:0 0 18px;border-top:6px solid #f5c400;position:relative;overflow:hidden}
#eleicao[hidden]{display:none}
#eleicao h2{font-family:"Bowlby One",var(--display);font-weight:400;font-size:clamp(26px,6vw,40px);line-height:1.02;text-transform:uppercase;color:#fff;margin:6px 0 4px}
#eleicao h2 em{font-style:normal;color:#f5c400}
#eleicao h3{font-family:var(--display);font-size:20px;text-transform:uppercase;letter-spacing:.04em;color:#f5c400;margin:18px 0 8px}
#eleicao a{color:#f5c400}
#eleicao .el-selo{display:inline-flex;align-items:center;gap:7px;font-weight:800;font-size:12px;letter-spacing:.08em;text-transform:uppercase;background:#f5c400;color:#0b0c0b;border-radius:99px;padding:5px 11px}
#eleicao .el-selo i{width:8px;height:8px;border-radius:50%;background:#0b0c0b}
#eleicao.vivo .el-selo{background:#d92d20;color:#fff}#eleicao.vivo .el-selo i{background:#fff;animation:elp 1.4s ease-in-out infinite}
@keyframes elp{50%{opacity:.2}}
#eleicao .el-sub{font-size:16px;line-height:1.45;margin:0;color:#d9dcd8;max-width:62ch}
#eleicao .el-rel{display:flex;gap:8px;margin:14px 0 4px;flex-wrap:wrap}
#eleicao .el-rel div{background:#1a1c1a;border-radius:12px;padding:8px 6px;min-width:68px;text-align:center;flex:1 1 68px;max-width:110px}
#eleicao .el-rel b{display:block;font-family:"Bowlby One",var(--display);font-weight:400;font-size:30px;line-height:1;color:#f5c400;font-variant-numeric:tabular-nums}
#eleicao .el-rel span{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#b9bdb8}
#eleicao .el-bar{height:8px;border-radius:99px;background:#2a2d2a;overflow:hidden;margin-top:10px}
#eleicao .el-bar i{display:block;height:100%;background:#f5c400;border-radius:99px;transition:width 1s linear}
#eleicao .el-bl{display:flex;justify-content:space-between;font-size:12px;color:#b9bdb8;margin-top:4px}
#eleicao .el-ch{display:grid;gap:10px;grid-template-columns:repeat(3,minmax(0,1fr))}
@media(max-width:720px){#eleicao .el-ch{grid-template-columns:1fr}}
#eleicao .el-c{background:#161816;border:1px solid #2a2d2a;border-radius:14px;padding:12px 14px;display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:12px;align-items:center;position:relative}
#eleicao .el-c .el-n{grid-row:1/span 3;font-family:"Bowlby One",var(--display);font-size:34px;line-height:1;color:#0b0c0b;background:#f5f6f4;border-radius:12px;width:54px;height:54px;display:flex;align-items:center;justify-content:center}
#eleicao .el-c b{font-size:18px;line-height:1.15;color:#fff}
#eleicao .el-c span{font-size:13px;color:#b9bdb8;line-height:1.3}
#eleicao .el-c small{font-size:12px;color:#8f948e}
#eleicao .el-v{grid-column:1/-1;margin-top:10px}
#eleicao .el-v u{display:flex;justify-content:space-between;text-decoration:none;font-weight:800;font-size:15px;font-variant-numeric:tabular-nums;color:#fff}
#eleicao .el-v s{display:block;height:10px;border-radius:99px;background:#2a2d2a;overflow:hidden;margin-top:4px;text-decoration:none}
#eleicao .el-v s i{display:block;height:100%;background:#8f948e;border-radius:99px}
#eleicao .el-c.eleito{border-color:#f5c400;box-shadow:0 0 0 2px #f5c400 inset}
#eleicao .el-c.eleito .el-n{background:#f5c400;color:#0b0c0b}#eleicao .el-c.eleito .el-v s i{background:#f5c400}
#eleicao .el-c .el-tag{position:absolute;top:-9px;right:12px;background:#f5c400;color:#0b0c0b;font-size:11px;line-height:1.3;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:99px;padding:3px 9px}
#eleicao ul.el-l{list-style:none;margin:0;padding:0;display:grid;gap:8px}
#eleicao ul.el-l li{font-size:14.5px;line-height:1.4;color:#e7e9e6;padding-left:14px;position:relative}
#eleicao ul.el-l li:before{content:"";position:absolute;left:0;top:.55em;width:6px;height:6px;border-radius:50%;background:#f5c400}
#eleicao ul.el-m li b{color:#f5c400;margin-right:6px;font-variant-numeric:tabular-nums}
#eleicao ul.el-m li small{color:#8f948e}
#eleicao .el-f{font-size:12px;color:#8f948e;margin:14px 0 0;line-height:1.5}
#eleicao details{margin-top:4px;background:none;border:0;padding:0}#eleicao summary{background:none;border:0;padding:0;border-radius:0;cursor:pointer;font-family:var(--display);font-size:20px;text-transform:uppercase;letter-spacing:.04em;color:#f5c400;margin:18px 0 8px;list-style:none;display:flex;align-items:center;gap:8px;min-height:44px}
#eleicao summary::-webkit-details-marker{display:none}#eleicao summary:after{content:"+";font-family:var(--body);font-weight:700}#eleicao details[open] summary:after{content:"–"}
#eleicao .el-hom{text-align:center;padding:8px 0 4px}
#eleicao .el-hom .el-fx{font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#f5c400}
#eleicao .el-hom h2{font-size:clamp(34px,9vw,64px);margin:8px 0 6px}
#eleicao .el-hom p{margin:0 auto;max-width:56ch;font-size:16px;line-height:1.5;color:#d9dcd8}
#eleicao .el-hom .el-big{display:inline-flex;gap:18px;flex-wrap:wrap;justify-content:center;margin:14px 0 6px}
#eleicao .el-hom .el-big div b{display:block;font-family:"Bowlby One",var(--display);font-weight:400;font-size:30px;color:#f5c400;line-height:1}
#eleicao .el-hom .el-big div span{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#b9bdb8}
#eleicao .el-conf{position:absolute;inset:0;pointer-events:none;overflow:hidden;opacity:.55}
#eleicao .el-conf i{position:absolute;top:-14px;width:8px;height:14px;border-radius:2px;animation:elc linear infinite}
@keyframes elc{to{transform:translateY(700px) rotate(540deg)}}
@media(prefers-reduced-motion:reduce){#eleicao .el-conf{display:none}#eleicao.vivo .el-selo i{animation:none}}
#eleicao>*:not(.el-conf){position:relative}
</style>
<section id="eleicao" aria-label="Eleição do Santos" hidden></section>
<script>
/* Especial da eleição do Santos (12/12/2026) e homenagem ao eleito (13/12). Lê dados/eleicao.json e muda sozinho pela hora de Brasília.
   Candidatos sempre na ordem do número da chapa, com o mesmo espaço. Some sozinho em 14/12. Documentado no README. */
(function(){
  var S=document.getElementById("eleicao"); if(!S) return;
  var agora=function(){ return window.__AGORA?window.__AGORA:Date.now(); };
  var diaBR=function(t){ return new Date(t).toLocaleDateString("en-CA",{timeZone:"America/Sao_Paulo"}); };
  var esc=function(t){ return String(t==null?"":t).replace(/[&<>"]/g,function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]; }); };
  var num=function(n){ return Number(n).toLocaleString("pt-BR"); };
  var pct=function(n){ return Number(n).toLocaleString("pt-BR",{minimumFractionDigits:1,maximumFractionDigits:1})+"%"; };
  var d2=function(n){ return (n<10?"0":"")+n; };
  var D=null, manch=[], fase="", assin="";
  var RE=/elei[çc]|chapa|candidat|teixeira|maruca|luduvice|urna|apura[çc]|vota[çc]|presid|s[óo]cios? vot|pleito/i;
  var relogio=function(ms){ var s=Math.max(0,Math.floor(ms/1000)), h=Math.floor(s/3600), m=Math.floor(s%3600/60); s=s%60;
    return '<div class="el-rel" role="timer"><div><b>'+d2(h)+'</b><span>horas</span></div><div><b>'+d2(m)+'</b><span>min</span></div><div><b>'+d2(s)+'</b><span>seg</span></div></div>'; };
  var chapas=function(r){ var tot=0; if(r) r.votos.forEach(function(v){ tot+=v.votos; });
    return '<div class="el-ch">'+D.chapas.map(function(c){ var v=r&&r.votos.filter(function(x){ return x.n===c.n; })[0], p=v?(v.pct!=null?v.pct:(tot?v.votos/tot*100:0)):0, el=r&&r.vencedor===c.n;
      return '<div class="el-c'+(el?" eleito":"")+'">'+(el?'<span class="el-tag">Eleito</span>':"")+'<span class="el-n" aria-hidden="true">'+c.n+'</span><b>'+esc(c.presidente)+'</b><span>Chapa '+c.n+' · '+esc(c.nome)+'</span><small>Vice: '+esc(c.vice)+' · '+esc(c.lado)+'</small>'+
        (v?'<div class="el-v"><u><span>'+num(v.votos)+' votos</span><span>'+pct(p)+'</span></u><s><i style="width:'+Math.max(1,Math.min(100,p)).toFixed(1)+'%"></i></s></div>':"")+'</div>'; }).join("")+'</div>'; };
  var lista=function(){ var ls=(D.lances||[]).slice().reverse(), h="";
    if(ls.length) h+='<h3>Minuto a minuto</h3><ul class="el-l el-m">'+ls.map(function(l){ return '<li><b>'+esc(l.h)+'</b>'+esc(l.t)+(l.u?' <small>· <a href="'+esc(l.u)+'" target="_blank" rel="noopener">'+esc(l.f||"fonte")+'</a></small>':"")+'</li>'; }).join("")+'</ul>';
    if(manch.length) h+='<h3>Manchetes da eleição</h3><ul class="el-l el-m">'+manch.slice(0,6).map(function(m){ var q=new Date(m.q).toLocaleTimeString("pt-BR",{timeZone:"America/Sao_Paulo",hour:"2-digit",minute:"2-digit"}).replace(":","h");
        return '<li><b>'+q+'</b><a href="'+esc(m.u)+'" target="_blank" rel="noopener">'+esc(m.t)+'</a> <small>· '+esc(m.f)+'</small></li>'; }).join("")+'</ul><p class="el-f">Manchetes da imprensa, buscadas sozinhas a cada 10 minutos. O título é do veículo.</p>';
    return h; };
  var como=function(aberto){ return '<details'+(aberto?" open":"")+'><summary>Como votar</summary><ul class="el-l">'+D.como.map(function(x){ return "<li>"+esc(x)+"</li>"; }).join("")+'</ul></details>'; };
  var fontes=function(r){ var f=D.fontes.map(function(x){ return '<a href="'+esc(x.u)+'" target="_blank" rel="noopener">'+esc(x.n)+'</a>'; });
    return '<p class="el-f">'+(r?'Resultado: <a href="'+esc(r.url)+'" target="_blank" rel="noopener">'+esc(r.fonte)+'</a>'+(r.quando?", "+esc(r.quando):"")+'. ':"")+'Regras e chapas: '+f.join(", ")+'. O Gol do Peixe é independente e não apoia nenhuma chapa.</p>'; };
  var confete=function(){ var c=["#f5c400","#ffffff","#8f948e"], h=""; for(var i=0;i<26;i++) h+='<i style="left:'+(i*3.9+Math.random()*2).toFixed(1)+'%;background:'+c[i%3]+';animation-duration:'+(5+Math.random()*5).toFixed(1)+'s;animation-delay:-'+(Math.random()*8).toFixed(1)+'s"></i>'; return '<div class="el-conf" aria-hidden="true">'+h+'</div>'; };
  var pinta=function(){
    if(!D) return; var t=agora(), dia=diaBR(t), abre=Date.parse(D.abre), fecha=Date.parse(D.fecha), diaE=diaBR(abre), r=D.resultado, f, h="";
    if(dia>D.homenagem){ S.hidden=true; S.innerHTML=""; fase="fim"; return; }
    if(dia===D.homenagem) f=r?"homenagem":"apuracao";
    else if(r) f="resultado";
    else if(dia<diaE) f="vespera"; else if(t<abre) f="manha"; else if(t<fecha) f="aberta"; else f="apuracao";
    var a=f+"|"+JSON.stringify(r)+"|"+(D.lances||[]).length+"|"+(manch[0]?manch[0].u:"")+"|"+manch.length;
    var tick=(f==="manha"||f==="aberta"||f==="vespera");
    if(a===assin&&tick){ var rl=S.querySelector(".el-rel"); if(rl){ var alvo=f==="aberta"?fecha:abre; rl.outerHTML=relogio(alvo-t); }
      var bi=S.querySelector(".el-bar i"); if(bi) bi.style.width=Math.min(100,(t-abre)/(fecha-abre)*100).toFixed(2)+"%"; return; }
    if(a===assin) return; assin=a; fase=f;
    S.className=(f==="aberta"||f==="apuracao")?"vivo":"";
    var venc=r&&D.chapas.filter(function(c){ return c.n===r.vencedor; })[0];
    if(f==="vespera") h='<span class="el-selo"><i></i>Amanhã · sábado 12/12</span><h2>Eleição do <em>Santos</em></h2><p class="el-sub">Os sócios escolhem quem comanda o clube de 2027 a 2029. As urnas abrem em:</p>'+relogio(abre-t)+'<h3>As três chapas</h3>'+chapas()+como(false)+lista()+fontes();
    else if(f==="manha") h='<span class="el-selo"><i></i>Hoje · dia de eleição</span><h2>Hoje o <em>Santos</em> vota</h2><p class="el-sub">Votação das 10h às 17h, na Vila Belmiro e pela internet. As urnas abrem em:</p>'+relogio(abre-t)+'<h3>As três chapas</h3>'+chapas()+como(false)+lista()+fontes();
    else if(f==="aberta") h='<span class="el-selo"><i></i>Ao vivo · votação aberta</span><h2>O <em>Santos</em> está votando</h2><p class="el-sub">Sócios votam até as 17h, nos totens do ginásio da Vila Belmiro ou pela internet. Faltam:</p>'+relogio(fecha-t)+'<div class="el-bar" aria-hidden="true"><i style="width:'+((t-abre)/(fecha-abre)*100).toFixed(2)+'%"></i></div><div class="el-bl"><span>10h · abriu</span><span>17h · fecha</span></div>'+lista()+'<h3>As três chapas</h3>'+chapas()+como(false)+fontes();
    else if(f==="apuracao") h='<span class="el-selo"><i></i>Ao vivo · apuração</span><h2>Urnas fechadas. <em>Apuração</em></h2><p class="el-sub">A votação terminou às 17h de sábado. O resultado entra aqui assim que for divulgado oficialmente, com os votos de cada chapa e a fonte.</p>'+lista()+'<h3>As três chapas</h3>'+chapas()+fontes();
    else if(f==="resultado") h='<span class="el-selo"><i></i>Resultado</span><h2><em>'+esc(venc.presidente)+'</em> é eleito presidente do Santos</h2><p class="el-sub">A chapa '+venc.n+', '+esc(venc.nome)+', venceu a eleição para o triênio '+esc(D.mandato)+'. Vice: '+esc(venc.vice)+'.'+(r.conselho?" "+esc(r.conselho):"")+'</p><h3>Os votos</h3>'+chapas(r)+(r.outros?'<p class="el-f">'+esc(r.outros)+'</p>':"")+lista()+fontes(r);
    else { var vv=r.votos.filter(function(x){ return x.n===r.vencedor; })[0], tot=0; r.votos.forEach(function(x){ tot+=x.votos; }); var pp=vv?(vv.pct!=null?vv.pct:(tot?vv.votos/tot*100:0)):null;
      h=confete()+'<div class="el-hom"><span class="el-fx">Domingo, 13 de dezembro · homenagem</span><h2>Parabéns, <em>'+esc(venc.presidente)+'</em></h2><p>Presidente eleito do Santos para '+esc(D.mandato)+', com '+esc(venc.vice)+' de vice, pela chapa '+venc.n+', '+esc(venc.nome)+'. O Gol do Peixe deseja uma gestão à altura da camisa.</p>'+
        '<div class="el-big">'+(vv?'<div><b>'+num(vv.votos)+'</b><span>votos</span></div><div><b>'+pct(pp)+'</b><span>dos votos</span></div>':"")+'<div><b>'+esc(D.mandato)+'</b><span>mandato</span></div></div>'+
        '<p>Nosso respeito também a '+D.chapas.filter(function(c){ return c.n!==r.vencedor; }).map(function(c){ return esc(c.presidente); }).join(" e ")+', e a cada sócio que votou. Passada a eleição, o Santos é um só.</p></div><h3>Como foi a votação</h3>'+chapas(r)+(r.conselho?'<p class="el-f">'+esc(r.conselho)+'</p>':"")+(r.outros?'<p class="el-f">'+esc(r.outros)+'</p>':"")+fontes(r); }
    S.innerHTML=h; S.hidden=false;
  };
  var busca=function(){
    fetch("dados/eleicao.json?t="+Math.floor(Date.now()/60000),{cache:"no-store"}).then(function(r){ return r.ok?r.json():null; }).then(function(d){ if(d){ D=d; pinta(); } }).catch(function(){});
    fetch("dados/ultimas.json?t="+Math.floor(Date.now()/60000),{cache:"no-store"}).then(function(r){ return r.ok?r.json():null; }).then(function(d){ if(d&&d.itens){ var lim=Date.parse("2026-12-11T00:00:00-03:00"); manch=d.itens.filter(function(i){ return RE.test(i.t)&&Date.parse(i.q)>=lim; }); pinta(); } }).catch(function(){});
  };
  busca(); setInterval(pinta,1000); setInterval(function(){ if(!document.hidden&&fase!=="fim") busca(); },120000);
  document.addEventListener("visibilitychange",function(){ if(!document.hidden&&fase!=="fim") busca(); });
})();
</script><!--/eleicao-->
'''


def le():
    return json.load(open(JS, encoding='utf-8')) if os.path.exists(JS) else json.loads(json.dumps(BASE))


def grava(d):
    open(JS, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


def bloco():
    p = os.path.join(D, 'index.html'); s = open(p, encoding='utf-8').read()
    if '<!--eleicao-->' in s:
        s = re.sub(r'<!--eleicao-->.*?<!--/eleicao-->\n', lambda m: BLOCO, s, count=1, flags=re.S)
    else:
        a = '<!--/missao-->\n'; assert s.count(a) == 1
        s = s.replace(a, a + BLOCO, 1)
    open(p, 'w', encoding='utf-8').write(s)
    if not os.path.exists(JS):
        grava(BASE)
    print('bloco ok')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('bloco')
    r = sub.add_parser('resultado')
    r.add_argument('--vencedor', type=int, required=True); r.add_argument('--votos', required=True)
    r.add_argument('--fonte', required=True); r.add_argument('--url', required=True); r.add_argument('--quando', default='')
    r.add_argument('--conselho', default=''); r.add_argument('--outros', default='')
    l = sub.add_parser('lance')
    l.add_argument('--hora', required=True); l.add_argument('--texto', required=True); l.add_argument('--fonte', required=True); l.add_argument('--url', required=True)
    a = ap.parse_args()
    if a.cmd == 'bloco':
        bloco()
    elif a.cmd == 'resultado':
        d = le(); votos = []
        for par in a.votos.split(','):
            n, v = par.split(':'); votos.append({"n": int(n), "votos": int(v)})
        assert sorted(x['n'] for x in votos) == [1, 2, 3], 'informe os votos das três chapas'
        assert max(votos, key=lambda x: x['votos'])['n'] == a.vencedor, 'o vencedor não é o mais votado: conferir'
        d['resultado'] = {"vencedor": a.vencedor, "votos": votos, "fonte": a.fonte, "url": a.url, "quando": a.quando}
        if a.conselho: d['resultado']['conselho'] = a.conselho
        if a.outros: d['resultado']['outros'] = a.outros
        grava(d); print('resultado gravado')
    else:
        d = le(); d.setdefault('lances', []).append({"h": a.hora, "t": a.texto, "f": a.fonte, "u": a.url}); grava(d); print('lance gravado')
