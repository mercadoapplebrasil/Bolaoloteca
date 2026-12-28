/* Bolão Loteca: recebe o aviso e mostra a notificação. O texto vem do nosso servidor (fonte/avisos-Codigo.gs.txt). */
self.addEventListener("install", function(){ self.skipWaiting(); });
self.addEventListener("activate", function(e){ e.waitUntil(self.clients.claim()); });
var AVISOS="https://script.google.com/macros/s/AKfycbwTXmlf5700IKkkn9KEol27qTDa4AaQzSnj7fDVmZSCJBTBgXOPOsgkc29HC7PqpWewgQ/exec?site=loteca";
/* guarda no aparelho o id do último aviso mostrado */
function ultimo(){ return caches.open("bl-avisos").then(function(c){ return c.match("/ultimo-aviso"); }).then(function(r){ return r?r.text():""; }).then(Number).catch(function(){ return 0; }); }
function anota(id){ return caches.open("bl-avisos").then(function(c){ return c.put("/ultimo-aviso", new Response(String(id))); }).catch(function(){}); }
function espera(ms){ return new Promise(function(ok){ setTimeout(ok,ms); }); }
/* tenta 3 vezes; se o servidor não responder, o aviso sai genérico (o aviso.json não serve de reserva: pode ser de semanas atrás) */
function busca(ep, n){
  return fetch(AVISOS+"&ep="+encodeURIComponent(ep)+"&t="+Date.now(), {cache:"no-store"}).then(function(r){ return r.json(); }).then(function(a){ if(!a||!a.texto) throw 0; return a; })
    .catch(function(){ return n>1 ? espera(2000).then(function(){ return busca(ep, n-1); }) : {}; });
}
function mostra(a){ return self.registration.showNotification(a.titulo || "Bolão Loteca", { body: a.texto || "Tem novidade no site.", icon: "/icon-192.png", badge: "/icon-192.png", tag: "bl-"+(a.id||""), data: { url: a.url || "/" } }); }
self.addEventListener("push", function(e){
  e.waitUntil(self.registration.pushManager.getSubscription().catch(function(){ return null; }).then(function(s){ return Promise.all([busca(s?s.endpoint:"", 3), ultimo()]); }).then(function(x){
    var a=x[0], ult=x[1];
    /* mostra todos os que ainda não apareceram; sem nenhum novo, repete o mais recente (o navegador exige uma notificação por push, e a mesma tag não duplica) */
    var L=ult ? (a.lista||[]).filter(function(v){ return Number(v.id)>ult; }) : [];
    if(!L.length) L=[a];
    return L.reduce(function(p,v){ return p.then(function(){ return mostra(v); }); }, Promise.resolve()).then(function(){ var id=Number(L[L.length-1].id); if(id>ult) return anota(id); });
  }));
});
self.addEventListener("notificationclick", function(e){ e.notification.close(); var u=(e.notification.data&&e.notification.data.url)||"/";
  e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(function(L){ for(var i=0;i<L.length;i++){ if("focus" in L[i]){ L[i].navigate&&L[i].navigate(u); return L[i].focus(); } } return self.clients.openWindow(u); }));
});
