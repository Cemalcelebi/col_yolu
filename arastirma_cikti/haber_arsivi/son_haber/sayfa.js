(()=>{const $=(q,k=document)=>k.querySelector(q),$$=(q,k=document)=>[...k.querySelectorAll(q)],V=JSON.parse($("#veri").textContent),kok=document.documentElement;
let b=20;try{b=+localStorage.getItem("yazi")||20}catch{}
const yazi=()=>{kok.style.setProperty("--b",b+"px");try{localStorage.setItem("yazi",b)}catch{}};yazi();
$("#buyut").onclick=()=>{b=Math.min(32,b+2);yazi()};$("#kucult").onclick=()=>{b=Math.max(16,b-2);yazi()};
const AY="Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara".split(" "),tr=x=>x.toLocaleString("tr-TR",{minimumFractionDigits:2,maximumFractionDigits:2});
const gun=g=>+g.slice(8)+" "+AY[+g.slice(5,7)-1],yz=x=>(x>=0?"+":"-")+"%"+Math.abs(x*100).toLocaleString("tr-TR",{minimumFractionDigits:1,maximumFractionDigits:1});
const ort=(c,i,n)=>{if(i<n-1)return null;let t=0;for(let j=i-n+1;j<=i;j++)t+=c[j];return t/n};
const NS="http://www.w3.org/2000/svg",el=(a,o,k)=>{const x=document.createElementNS(NS,a);for(const q in o)x.setAttribute(q,o[q]);k&&k.append(x);return x};
function ciz(d){const s=d.dataset.s,M=V[s].m,kutu=$(".gr",d),n=+$(".dn [aria-pressed=true]",d).dataset.n,W=Math.max(280,kutu.clientWidth),Hh=300,alt=52,sag=58,ust=8,c=M.map(m=>m[4]);
const a=Math.max(0,M.length-n),g=M.slice(a),N=g.length,dx=(W-sag)/N,X=i=>(i-a+.5)*dx,bb=[];
for(let i=a;i<M.length;i++){const o=ort(c,i,20);if(o==null){bb.push(null);continue}let v=0;for(let j=i-19;j<=i;j++)v+=(c[j]-o)**2;v=2*Math.sqrt(v/20);bb.push([o-v,o+v])}
const mum=g.every(m=>m[1]!=null),lo=Math.min(...g.map(m=>mum?m[3]:m[4])),hi=Math.max(...g.map(m=>mum?m[2]:m[4])),p=(hi-lo)*.06||1,y0=lo-p,y1=hi+p,Y=v=>ust+(y1-v)/(y1-y0)*(Hh-ust-alt),kes=v=>Math.max(y0,Math.min(y1,v));
const svg=el("svg",{viewBox:`0 0 ${W} ${Hh}`,height:Hh,role:"img","aria-label":`${s} fiyat grafiği, son kapanış ${tr(c.at(-1))} dolar`});
const bi=bb.map((x,i)=>x&&[X(a+i),Y(kes(x[1])),Y(kes(x[0]))]).filter(Boolean);if(bi.length)el("path",{d:"M"+bi.map(q=>q[0].toFixed(1)+" "+q[1].toFixed(1)).join("L")+"L"+bi.reverse().map(q=>q[0].toFixed(1)+" "+q[2].toFixed(1)).join("L")+"Z",fill:"var(--band)"},svg);
const ham=(y1-y0)/4,us=10**Math.floor(Math.log10(ham)),ad=[1,2,2.5,5,10].map(k=>k*us).find(k=>k>=ham);
for(let v=Math.ceil(y0/ad)*ad;v<=y1;v+=ad){el("line",{x1:0,x2:W-sag,y1:Y(v),y2:Y(v),stroke:"var(--cizgi)"},svg);el("text",{x:W-sag+6,y:Y(v)+5},svg).textContent=(v+0).toLocaleString("tr-TR",{maximumFractionDigits:ad<.1?2:ad<1?2:ad<10&&ad%1?1:0})}
let sx=-99;g.forEach((m,i)=>{if(i&&m[0].slice(0,7)!==g[i-1][0].slice(0,7)){const x=X(a+i);if(x-sx>54&&x<W-sag-20){el("text",{x,y:Hh-6},svg).textContent=AY[+m[0].slice(5,7)-1];sx=x}}});
for(const [k,r,t] of [[200,"--s200","7 5"],[50,"--s50",""]]){let q="",ac=0;for(let i=a;i<M.length;i++){const o=ort(c,i,k);if(o==null||o<y0||o>y1){ac=0;continue}q+=(ac?"L":"M")+X(i).toFixed(1)+" "+Y(o).toFixed(1);ac=1}if(q)el("path",{d:q,fill:"none",stroke:`var(${r})`,"stroke-width":2,"stroke-dasharray":t||"none"},svg)}
if(mum)g.forEach((m,i)=>{const x=X(a+i),up=m[4]>=m[1],r=up?"var(--iyi)":"var(--kotu)",t=Y(Math.max(m[1],m[4])),h=Math.max(1,Math.abs(Y(m[1])-Y(m[4]))),w=Math.max(1.2,dx*.7);el("line",{x1:x,x2:x,y1:Y(m[2]),y2:Y(m[3]),stroke:r,"stroke-width":Math.min(1.5,Math.max(.8,dx*.25))},svg);el("rect",{x:x-w/2,y:t,width:w,height:h,fill:r},svg)});
else el("path",{d:"M"+g.map((m,i)=>X(a+i).toFixed(1)+" "+Y(m[4]).toFixed(1)).join("L"),fill:"none",stroke:"var(--ink)","stroke-width":2,"stroke-linejoin":"round"},svg);
let son=99999;[...V[s].h].filter(h=>h[0]>=a).sort((p,q)=>q[0]-p[0]).forEach(h=>{const x=X(h[0]);let u=Math.min(x,W-sag-4,son-24);son=u;const r=`var(--${h[1]})`;el("line",{x1:x,x2:x,y1:ust,y2:Hh-alt+4,stroke:r,"stroke-dasharray":"3 4"},svg);el("circle",{cx:u,cy:Hh-alt+17,r:11,fill:r},svg);el("text",{x:u,y:Hh-alt+22,class:"no","text-anchor":"middle"},svg).textContent=h[2]});
const im=el("line",{y1:ust,y2:Hh-alt,stroke:"var(--ink)","stroke-width":1,visibility:"hidden"},svg),ok=$(".oku",d);
const yaz=i=>{const m=M[i];ok.textContent=`${gun(m[0])}: ${tr(m[4])} $`+(i?` (${yz(m[4]/M[i-1][4]-1)})`:"")};yaz(M.length-1);
const bas=ev=>{const r=svg.getBoundingClientRect(),i=Math.max(a,Math.min(M.length-1,a+Math.floor((ev.clientX-r.left)*W/r.width/dx)));im.setAttribute("x1",X(i));im.setAttribute("x2",X(i));im.setAttribute("visibility","visible");yaz(i)};
svg.addEventListener("pointermove",bas);svg.addEventListener("pointerdown",bas);svg.addEventListener("pointerleave",()=>{im.setAttribute("visibility","hidden");yaz(M.length-1)});kutu.replaceChildren(svg)}
$$("details").forEach(d=>{const bl=p=>{$$(".sek button",d).forEach(x=>x.setAttribute("aria-selected",x.dataset.p===p));$$("section",d).forEach(x=>x.hidden=x.dataset.p!==p);p==="grafik"&&ciz(d)};
$$(".sek button",d).forEach(x=>x.onclick=()=>bl(x.dataset.p));$$(".dn button",d).forEach(x=>x.onclick=()=>{$$(".dn button",d).forEach(q=>q.setAttribute("aria-pressed",q===x));ciz(d)})});
let bekle;addEventListener("resize",()=>{clearTimeout(bekle);bekle=setTimeout(()=>$$("details[open]").forEach(d=>$("[data-p=grafik]:is(section)",d).hidden||ciz(d)),150)});
/* liste: her hisse ayrı belge liste/<KOD> = {durum:"takip"|"cikti", zaman} */
let db=null,L={},hazir=false;const not=t=>$("#not").textContent=t,dug=(t,f)=>{const x=document.createElement("button");x.type="button";x.textContent=t;x.onclick=f;return x},sat=(t,x)=>{const k=document.createElement("div"),p=document.createElement("p");p.textContent=t;k.append(p,x);return k};
const goster=()=>{$$("details").forEach(d=>d.hidden=L[d.dataset.s]==="cikti");
$("#bekleyen").replaceChildren(...Object.keys(L).filter(s=>L[s]==="takip"&&!V[s]).sort().map(s=>sat(`${s} eklendi. Haberi, grafiği ve araştırması hazırlanıyor.`,dug("Vazgeç",()=>yazdb(s,"cikti")))));
$("#cikan").replaceChildren(...Object.keys(L).filter(s=>L[s]==="cikti"&&V[s]).sort().map(s=>sat(`${s} listeden çıktı.`,dug("Geri ekle",()=>yazdb(s,"takip")))))};
async function yazdb(s,durum){if(!db){not("Liste şu an kaydedilemiyor. Sayfayı yeniden açıp dene.");return false}const eski=L[s];L[s]=durum;goster();
try{await db.doc("liste/"+s).set({durum,zaman:new Date().toISOString()});return true}catch{if(eski)L[s]=eski;else delete L[s];goster();not("Kaydedilemedi. Bir kez daha dene.");return false}}
$$(".cik").forEach(x=>x.onclick=()=>yazdb(x.dataset.s,"cikti"));
$("#ekle").onsubmit=async ev=>{ev.preventDefault();const s=$("#kod").value.trim().toLocaleUpperCase("en-US");if(!/^[A-Z][A-Z.\-]{0,5}$/.test(s)){not("Kodu harflerle yaz, örneğin AAPL.");return}
if((V[s]&&L[s]!=="cikti")||L[s]==="takip"){not(s+" zaten listende.");return}if(await yazdb(s,"takip")){$("#kod").value="";not(s+" eklendi.")}};
(async()=>{try{db=window.claude&&claude.use?await claude.use("db"):null;if(db)db.collection("liste").onSnapshot(q=>{L={};q.docs.forEach(d=>{L[d.id]=d.data().durum});goster()},()=>not("Liste okunamadı. Sayfayı yeniden aç."))}catch{db=null}})();
})();
