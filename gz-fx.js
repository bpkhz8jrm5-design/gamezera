/* GAMEZERA ambient FX: a light, shared "alive world" layer for every game.
   Adds theme particles (snow, embers, fireflies, confetti...), soft light beams and a vignette
   on a canvas between the game view and the HUD. Off when Settings > Graphics is "low".
   Cheap by design: one small canvas, <= 70 particles, drawn at DPR <= 1.5, sleeps when hidden. */
(function(){'use strict';
if(window.GZFX)return;
var lo=false;try{lo=JSON.parse(localStorage.getItem('zc:gfx'))==='lo'}catch(e){}
var mq=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)');
var T=(document.title||'').toUpperCase();
var G=/SNOW/.test(T)?'snow':/BLAST/.test(T)?'blast':/BRIDGE/.test(T)?'bridge':/GIFT/.test(T)?'gift':/LASER/.test(T)?'laser':/PAINT/.test(T)?'paint':/PARTY/.test(T)?'party':/PUZZLE/.test(T)?'puzzle':/ROCK/.test(T)?'rock':/WARS/.test(T)?'wars':'';
// k: particle kind, n: count (phone), c: colours, beams: light shafts, vig: vignette strength, tint: top light colour
var TH={
 snow:  {k:'flake',n:46,c:['#ffffff','#e6f4ff','#cfe9ff'],vig:.42,tint:'rgba(170,220,255,.16)',beams:0},
 gift:  {k:'flake',n:34,c:['#ffffff','#fff3d6','#ffe9a8'],vig:.4,tint:'rgba(255,214,150,.14)',beams:2,bc:'255,226,170'},
 blast: {k:'ember',n:26,c:['#ffcf6b','#ff9a3c','#ffe7a6'],vig:.45,tint:'rgba(255,190,110,.14)',beams:2,bc:'255,214,150',dust:1},
 bridge:{k:'firefly',n:22,c:['#c9ff7a','#fff4a0','#8affd6'],vig:.5,tint:'rgba(150,230,255,.12)',beams:3,bc:'210,245,255',mist:1},
 laser: {k:'mote',n:34,c:['#6ff6ff','#ff5ce6','#b48cff','#ffffff'],vig:.5,tint:'rgba(120,200,255,.12)',beams:0},
 paint: {k:'blob',n:24,c:['#ff4fa3','#ffd23f','#3ce0ff','#7dff5a','#b46bff','#ff8a3c'],vig:.32,tint:'rgba(255,240,200,.12)',beams:2,bc:'255,246,220'},
 party: {k:'spark',n:30,c:['#fff3a6','#ffd23f','#ffffff','#ff9be8','#8ff0ff'],vig:.36,tint:'rgba(255,230,180,.12)',beams:0},
 puzzle:{k:'dust',n:30,c:['#fff1c9','#ffe2a0','#ffffff'],vig:.48,tint:'rgba(255,214,150,.16)',beams:3,bc:'255,228,170'},
 rock:  {k:'confetti',n:26,c:['#ff4fd8','#ffd23f','#3ce0ff','#ffffff','#8a5bff'],vig:.45,tint:'rgba(255,120,240,.12)',beams:4,bc:'255,170,250',spot:1},
 wars:  {k:'dust',n:30,c:['#ffe0b0','#f2c48a','#ffffff'],vig:.42,tint:'rgba(255,200,130,.14)',beams:1,bc:'255,226,180',wind:1}
}[G];
window.GZFX={game:G,on:!!TH&&!lo};
if(!TH||lo)return;
var still=mq&&mq.matches;

function css(){var s=document.createElement('style');s.id='gzfx-css';
 s.textContent='#gzfx,#gzfxv,#gzfxb{position:fixed;inset:0;pointer-events:none;z-index:'+(G==='party'?3:G==='puzzle'?1:2)+'}'+
 '#gzfx{width:100%;height:100%}'+
 '#gzfxv{background:radial-gradient(ellipse 120% 90% at 50% 45%,rgba(0,0,0,0) 55%,rgba(8,4,24,'+TH.vig+') 100%),linear-gradient(180deg,'+TH.tint+',rgba(0,0,0,0) 32%)}'+
 '#gzfxb{overflow:hidden}'+
 '#gzfxb i{position:absolute;top:-30%;height:160%;transform-origin:50% 0;filter:blur(6px);animation:gzfxsw 9s ease-in-out infinite alternate;opacity:.0}'+
 '@keyframes gzfxsw{0%{transform:rotate(var(--a)) translateX(-4%);opacity:var(--o0)}50%{opacity:var(--o1)}100%{transform:rotate(calc(var(--a) + 7deg)) translateX(4%);opacity:var(--o0)}}'+
 '.gzfx-hide #gzfx,.gzfx-hide #gzfxb{display:none}';
 document.head.appendChild(s)}

function beams(){if(!TH.beams||still)return;var b=document.createElement('div');b.id='gzfxb';
 for(var i=0;i<TH.beams;i++){var e=document.createElement('i'),w=18+Math.random()*16,x=(i+.5)/TH.beams*100-w/2+(Math.random()-.5)*14;
  var c=TH.bc||'255,255,255',a=TH.spot?(i%2?-22:22):(-18+Math.random()*10);
  e.style.cssText='left:'+x+'%;width:'+w+'%;--a:'+a+'deg;--o0:'+(TH.spot?.10:.05)+';--o1:'+(TH.spot?.28:.16)+';animation-duration:'+(TH.spot?4+i*1.3:8+i*2.5)+'s;animation-delay:-'+(i*1.7)+'s;background:linear-gradient(180deg,rgba('+c+',.55),rgba('+c+',.12) 55%,rgba('+c+',0))'+(TH.spot?';clip-path:polygon(44% 0,56% 0,100% 100%,0 100%)':'');
  b.appendChild(e)}
 document.body.appendChild(b)}

var cv,cx,W=0,H=0,D=1,P=[],clouds=[],last=0,run=true;
function rnd(a,b){return a+Math.random()*(b-a)}
function pick(a){return a[Math.random()*a.length|0]}
function mk(p,init){var k=TH.k;p.c=pick(TH.c);p.x=rnd(0,W);p.t=rnd(0,6.28);p.a=0;
 if(k==='flake'){p.y=init?rnd(-H*.1,H):rnd(-40,-8);p.r=rnd(1.2,3.6);p.vy=rnd(22,58)*(p.r/3);p.vx=rnd(-10,10);p.sw=rnd(.6,1.6)}
 else if(k==='ember'){p.y=init?rnd(0,H*1.1):H+rnd(5,40);p.r=rnd(1,2.6);p.vy=-rnd(18,46);p.vx=rnd(-8,8);p.sw=rnd(1,2.4);p.life=rnd(4,9);p.age=init?rnd(0,p.life):0}
 else if(k==='firefly'){p.y=rnd(H*.15,H*.95);p.r=rnd(1.6,3);p.vx=rnd(-12,12);p.vy=rnd(-10,10);p.sw=rnd(.6,1.4)}
 else if(k==='mote'){p.y=init?rnd(0,H):H+10;p.r=rnd(.8,2.2);p.vy=-rnd(6,22);p.vx=rnd(-4,4);p.sw=rnd(1.5,4)}
 else if(k==='blob'){p.y=init?rnd(0,H):H+20;p.r=rnd(3,8);p.vy=-rnd(10,26);p.vx=rnd(-6,6);p.sw=rnd(.5,1.2)}
 else if(k==='spark'){p.y=rnd(0,H);p.r=rnd(1.2,3.2);p.vy=-rnd(4,14);p.vx=rnd(-4,4);p.sw=rnd(1.2,3);p.life=rnd(2.5,6);p.age=init?rnd(0,p.life):0}
 else if(k==='confetti'){p.y=init?rnd(-H*.2,H):rnd(-30,-6);p.r=rnd(3,6);p.vy=rnd(40,90);p.vx=rnd(-20,20);p.sw=rnd(2,6);p.rot=rnd(0,6.28)}
 else {p.y=rnd(0,H);p.r=rnd(.8,2.2);p.vx=TH.wind?rnd(18,46):rnd(-5,5);p.vy=rnd(-6,6);p.sw=rnd(.4,1.2)}
 return p}
function resize(){D=Math.min(1.5,window.devicePixelRatio||1);W=innerWidth;H=innerHeight;cv.width=Math.round(W*D);cv.height=Math.round(H*D);
 var n=Math.round(TH.n*Math.min(1.6,Math.max(.8,W*H/(390*844))));P=[];for(var i=0;i<n;i++)P.push(mk({},true));
 clouds=[];if(TH.clouds)for(var j=0;j<4;j++)clouds.push({x:rnd(-.2,1.1)*W,y:rnd(.08,.92)*H,s:rnd(.7,1.4),v:rnd(5,11)*(j%2?1:-1)})}
var dotC={};function dot(c){if(dotC[c])return dotC[c];var s=document.createElement('canvas');s.width=s.height=32;var x=s.getContext('2d'),g=x.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,'#fff');g.addColorStop(.25,c);g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,32,32);return dotC[c]=s}
var cloudI=null;function cloudImg(){if(cloudI)return cloudI;var s=document.createElement('canvas');s.width=256;s.height=110;var x=s.getContext('2d');
 [[70,66,46],[120,52,58],[176,64,44],[140,78,40],[96,80,36]].forEach(function(a){var g=x.createRadialGradient(a[0],a[1],0,a[0],a[1],a[2]);g.addColorStop(0,'rgba(255,255,255,.9)');g.addColorStop(.6,'rgba(255,255,255,.55)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.beginPath();x.arc(a[0],a[1],a[2],0,7);x.fill()});return cloudI=s}
function step(ts){requestAnimationFrame(step);if(document.hidden||!run){last=0;return}
 var t=ts/1000,dt=Math.min(.05,last?t-last:0);last=t;
 cx.setTransform(D,0,0,D,0,0);cx.clearRect(0,0,W,H);
 for(var j=0;j<clouds.length;j++){var c=clouds[j];c.x+=c.v*dt;if(c.x>W+200)c.x=-260;if(c.x<-280)c.x=W+180;cx.globalAlpha=.22;cx.drawImage(cloudImg(),c.x,c.y,256*c.s,110*c.s)}
 var k=TH.k;cx.globalCompositeOperation=(k==='flake'||k==='confetti'||k==='blob'||k==='dust')?'source-over':'lighter';
 for(var i=0;i<P.length;i++){var p=P[i];p.t+=dt*p.sw;
  if(k==='flake'){p.x+=(p.vx+Math.sin(p.t)*14)*dt;p.y+=p.vy*dt;if(p.y>H+10)mk(p);cx.globalAlpha=.55+.35*(p.r/3.6);cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,p.r,0,6.283);cx.fill()}
  else if(k==='ember'||k==='spark'){p.age+=dt;if(p.age>p.life||p.y<-10){mk(p);if(k==='ember')p.y=H+rnd(5,30)}p.x+=(p.vx+Math.sin(p.t)*10)*dt;p.y+=p.vy*dt;var f=Math.sin(Math.PI*Math.min(1,p.age/p.life));var tw=k==='spark'?(.5+.5*Math.sin(p.t*3)):1;cx.globalAlpha=f*tw*.9;var s=p.r*(k==='spark'?5:4);cx.drawImage(dot(p.c),p.x-s,p.y-s,s*2,s*2)}
  else if(k==='firefly'){p.vx+=Math.sin(p.t*1.3)*8*dt;p.vy+=Math.cos(p.t*1.1)*8*dt;p.vx*=.995;p.vy*=.995;p.x+=p.vx*dt;p.y+=p.vy*dt;if(p.x<-20)p.x=W+10;if(p.x>W+20)p.x=-10;if(p.y<H*.1)p.vy+=6*dt;if(p.y>H)p.vy-=6*dt;cx.globalAlpha=.35+.65*Math.max(0,Math.sin(p.t*2.2));var s2=p.r*5;cx.drawImage(dot(document.documentElement.classList.contains('lava')?'#ff9a3c':p.c),p.x-s2,p.y-s2,s2*2,s2*2)}
  else if(k==='mote'){p.x+=(p.vx+Math.sin(p.t)*3)*dt;p.y+=p.vy*dt;if(p.y<-10)mk(p);cx.globalAlpha=.3+.5*Math.abs(Math.sin(p.t));var s3=p.r*4;cx.drawImage(dot(p.c),p.x-s3,p.y-s3,s3*2,s3*2)}
  else if(k==='blob'){p.x+=(p.vx+Math.sin(p.t)*8)*dt;p.y+=p.vy*dt;if(p.y<-20)mk(p);cx.globalAlpha=.22;cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,p.r,0,6.283);cx.fill();cx.globalAlpha=.5;cx.fillStyle='#fff';cx.beginPath();cx.arc(p.x-p.r*.35,p.y-p.r*.35,p.r*.22,0,6.283);cx.fill()}
  else if(k==='confetti'){p.x+=(p.vx+Math.sin(p.t)*18)*dt;p.y+=p.vy*dt;p.rot+=dt*p.sw;if(p.y>H+10)mk(p);cx.globalAlpha=.75;cx.fillStyle=p.c;cx.save();cx.translate(p.x,p.y);cx.rotate(p.rot);cx.scale(1,Math.cos(p.t*2));cx.fillRect(-p.r/2,-p.r/4,p.r,p.r/2);cx.restore()}
  else {p.x+=(p.vx+Math.sin(p.t)*4)*dt;p.y+=(p.vy+Math.cos(p.t)*3)*dt;if(p.x>W+10)p.x=-10;if(p.x<-10)p.x=W+10;if(p.y>H+10)p.y=-10;if(p.y<-10)p.y=H+10;cx.globalAlpha=.25+.35*Math.abs(Math.sin(p.t*1.7));cx.fillStyle=p.c;cx.beginPath();cx.arc(p.x,p.y,p.r,0,6.283);cx.fill();
   if(TH.wind&&i%6===0){cx.globalAlpha=.08;cx.fillRect(p.x-40,p.y,40,1)}}
 }
 cx.globalAlpha=1;cx.globalCompositeOperation='source-over'}
function init(){if(document.getElementById('gzfx'))return;css();
 var v=document.createElement('div');v.id='gzfxv';document.body.appendChild(v);beams();
 if(still)return;cv=document.createElement('canvas');cv.id='gzfx';cx=cv.getContext('2d');document.body.appendChild(cv);
 resize();addEventListener('resize',resize);requestAnimationFrame(step)}
window.GZFX.pause=function(b){run=!b;document.documentElement.classList.toggle('gzfx-hide',!!b)};
if(document.body)init();else addEventListener('DOMContentLoaded',init);
})();
