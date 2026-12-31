# builds nibtera-xmas-45-anim.html from the approved still, run from source/
h=open('nibtera-xmas-45.html').read()
head=h[:h.index('<img class="scene"')]
data=h[h.index('const F=['):h.index('const rd=')]
defs=h[h.index('<defs>'):h.index('</defs>')+7]
foot=h[h.index('(async()=>{'):h.index('</script>',h.index('(async()=>{'))]
foot=foot.replace("(async()=>{","window.ready=(async()=>{")
i=foot.index("const a=new Image();a.src='c_arc_y.png'"); j=foot.index("const l=els[3]")
foot=foot[:i]+"document.getElementById('bee').style.display='block';"+foot[j:]
words='የበዓል ግብይታችንን በንብተራ ኦንላይን'.split()
html=head.replace('</style>','''
#cam{left:0;top:0;width:1080px;height:1350px;transform-origin:540px 520px;will-change:transform}
#cam>*{position:absolute;left:0;top:0;width:1080px;height:1350px}
.t span{display:inline-block;will-change:transform}
#bee{left:788px;top:1190px;width:244px;height:92px;overflow:visible;filter:drop-shadow(0 2px 4px rgba(40,16,2,.7))}
</style>''')+f'''<div id="cam">
<img id="ph" src="anim45/photo.jpg"><canvas id="bok" width="1080" height="1350" style="mix-blend-mode:screen"></canvas>
<svg id="sB" viewBox="0 0 1122 1402.5"></svg>
<img id="fg" src="xmas45_fg.png"><img id="scr" src="anim45/screen.png">
<div id="warm" style="mix-blend-mode:soft-light;background:radial-gradient(620px 640px at 560px 560px,rgba(255,190,70,.9),rgba(255,160,40,.35) 55%,rgba(255,150,30,0) 100%)"></div>
<svg id="sF" viewBox="0 0 1122 1402.5"></svg>
<canvas id="fx" width="1080" height="1350" style="mix-blend-mode:screen"></canvas></div>
<svg id="sT" style="left:0;top:0" width="1080" height="1350" viewBox="0 0 1122 1402.5"></svg>
<div class="t">{' '.join(f'<span>{w}</span>' for w in words)}</div>
<div class="lg"><img src="logo3.png"></div><div class="rl"><img src="nt_online_logo.png"></div>
<div class="ft" id="ft"></div>
<svg id="bee" viewBox="0 0 1138 429" style="display:none"><defs><clipPath id="cd"><rect x="0" y="-20" width="1003" height="470"/></clipPath><clipPath id="cb"><rect x="1003" y="100" width="140" height="170"/></clipPath>
<mask id="mk" maskUnits="userSpaceOnUse" x="-40" y="-40" width="1220" height="520"><path id="bp" d="M9 425 C9 300 60 200 130 130 C210 50 320 8 430 9 C560 14 660 70 725 145 C790 225 822 320 829 398 C832 360 840 300 862 280 C890 245 940 218 1003 209" fill="none" stroke="#fff" stroke-width="46"/></mask></defs>
<g mask="url(#mk)"><image href="c_arc_y.png" width="1138" height="429" clip-path="url(#cd)"/></g>
<g id="bg"><image href="c_arc_y.png" width="1138" height="429" clip-path="url(#cb)"/></g></svg>
<script>
{data}'''+r'''
const $=i=>document.getElementById(i),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,d)=>cl((t-a)/d);
const eo=x=>1-Math.pow(1-x,3),eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,back=x=>1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2);
let sd=5;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const star=(cx,cy,R)=>{let s='';for(let k=0;k<10;k++){const r=k%2?R*.45:R,a=-Math.PI/2+k*Math.PI/5;s+=(cx+r*Math.cos(a)).toFixed(1)+','+(cy+r*Math.sin(a)).toFixed(1)+' '}return s};
const W=a=>`<text x="54" y="1283" font-family="Menbere" font-weight="400" font-size="108" textLength="500" lengthAdjust="spacingAndGlyphs" ${a}>እናሳምር!</text>`;
const DEFS=`'''+defs+r'''`;
// bottom wrap -> star. [group,index,reversed,pause after (hidden stretch behind the phone)]
const SEQ=[['B',6,1],['F',3,1],['B',5,0,.07],['B',3,1],['F',2,1],['B',2,0,.07],['B',4,1],['F',1,1],['B',1,0,.06],['B',0,1],['F',0,1]];
const rd='stroke-linecap="round" stroke-linejoin="round" fill="none"';
const PS=(n,g)=>(g==='F'?F:B).map((d,i)=>`<path class="${g}${i}" d="${d}" ${rd} ${n}/>`).join('');
const STR=g=>`<g filter="url(#g2)" class="halo" opacity=".55">${PS('stroke="#fdb913" stroke-width="22"',g)}</g><g filter="url(#g1)">${PS('stroke="#f59a00" stroke-width="19"',g)}</g><g filter="url(#tin)">${PS('stroke="#fffdf6" stroke-width="13.5"',g)}</g>`;
$('sB').innerHTML=DEFS+STR('B');
$('sF').innerHTML=DEFS+`<g transform="translate(3 9)" filter="url(#g1)" opacity=".42" clip-path="url(#ph)">${PS('stroke="#5a2c08" stroke-width="15"','F')}</g>`+STR('F')+
`<g id="st"><polygon points="${star(597,205,69)}" fill="#f59a00" opacity=".75" filter="url(#g1)"/><polygon points="${star(597,205,65)}" fill="#fdb913" filter="url(#glit)"/></g>`;
$('sT').innerHTML=DEFS+`<clipPath id="wc"><rect id="wr" x="0" y="1130" width="0" height="190"/></clipPath><rect id="scrim" x="0" y="1060" width="1122" height="343" fill="url(#sc)"/>
<g id="ghost" opacity="0">${W('fill="none" stroke="#c98a3a" stroke-width="1.6"')}</g>
<g clip-path="url(#wc)" id="wd"><g filter="url(#g2)" opacity=".55" id="wh">${W('fill="#fdb913" stroke="#fdb913" stroke-width="9"')}</g><g filter="url(#g1)">${W('fill="#f59a00" stroke="#f59a00" stroke-width="6"')}</g><g filter="url(#fz)">${W('fill="#fffdf6" stroke="#fffdf6" stroke-width="1.5"')}</g></g><g id="wq"></g>`;
// timing of every string piece, constant travel speed
const T0=1.5,T1=4.5;const segs=SEQ.map(([g,i,r,gap])=>{const p=document.querySelector('.'+g+i);return{g,i,r,L:p.getTotalLength(),p,els:[...document.querySelectorAll('.'+g+i)],gap:gap||0}});
const Lt=segs.reduce((a,s)=>a+s.L,0),Gt=segs.reduce((a,s)=>a+s.gap,0);let tt=T0;for(const s of segs){s.a=tt;s.d=(T1-T0-Gt)*s.L/Lt;tt+=s.d+s.gap}
window.marks=segs.map(s=>[s.g+s.i,+s.a.toFixed(2),+(s.a+s.d).toFixed(2)]);
const K=1080/1122;
// fixed sparkles along the string + room bokeh
const GL=[];for(let n=0;n<46;n++){const s=segs.filter(s=>s.g==='F')[[1,1,0,0,0,0,1,2,2,3][Math.floor(rnd()*10)]]||segs[1];const q=s.p.getPointAtLength(rnd()*s.L);GL.push({x:q.x*K+(rnd()-.5)*9,y:q.y*K+(rnd()-.5)*9,s,r:5+rnd()*9,w:1.6+rnd()*2.4,f:rnd()*6.28})}
const BK=[[12,549,17],[15,683,15],[48,821,15],[158,811,16],[50,957,17],[1052,58,13],[985,302,14],[940,219,17],[862,162,17],[1040,150,10],[900,118,14]].map((b,i)=>({x:b[0],y:b[1],r:b[2],w:1.1+rnd()*1.7,f:rnd()*6.28}));
const DU=[];for(let n=0;n<34;n++)DU.push({x:rnd()*1080,y:rnd()*1350,r:.8+rnd()*1.8,v:9+rnd()*16,w:.6+rnd()*1.2,f:rnd()*6.28});
const BU=[];for(let n=0;n<30;n++){const a=rnd()*6.28;BU.push({a,v:110+rnd()*230,r:2+rnd()*5,l:.7+rnd()*.7})}
const glow=(c,x,y,r,a,col='255,205,110')=>{if(a<=0.004||r<=0)return;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${col},${a})`);g.addColorStop(.35,`rgba(${col},${a*.4})`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)};
const spark=(c,x,y,r,a)=>{if(a<=.01)return;c.save();c.translate(x,y);c.globalAlpha=a;c.fillStyle='#fff6d8';for(const o of[0,Math.PI/2]){c.save();c.rotate(o);c.beginPath();c.moveTo(0,-r*2);c.quadraticCurveTo(r*.12,-r*.12,r*.0+r*.16,0);c.quadraticCurveTo(r*.12,r*.12,0,r*2);c.quadraticCurveTo(-r*.12,r*.12,-r*.16,0);c.quadraticCurveTo(-r*.12,-r*.12,0,-r*2);c.fill();c.restore()}c.restore();glow(c,x,y,r*2.4,a*.45)};
const cb=$('bok').getContext('2d'),cx=$('fx').getContext('2d'),sp=[...document.querySelectorAll('.t span')],bp=$('bp'),bL=bp.getTotalLength();
bp.style.strokeDasharray=bL+' '+bL;
window.setT=t=>{
 const draw=P(t,T0,T1-T0),lit=P(t,T1,.55),room=.40+.10*eo(P(t,0,.7))+.22*draw+.28*eo(lit);
 $('cam').style.transform=`scale(${1.075-.075*eio(P(t,0,8.4))})`;
 $('ph').style.filter=$('fg').style.filter=`brightness(${room.toFixed(4)})`;
 // screen wakes with a tiny overshoot
 const wk=P(t,.85,.35);$('scr').style.filter=`brightness(${(.07+.93*eo(wk)).toFixed(4)})`;
 const flash=Math.pow(1-P(t,T1+.02,.7),2)*(t>=T1+.02?1:0);
 $('warm').style.opacity=(.34*draw*(1-lit)+.55*flash).toFixed(3);
 for(const s of segs){const v=P(t,s.a,s.d)*s.L;for(const e of s.els){e.style.visibility=v>1?'visible':'hidden';if(v<s.L-.01){e.style.strokeDasharray=`${v} ${s.L+60}`;e.style.strokeDashoffset=s.r?-(s.L-v):0}else e.style.strokeDasharray='none'}}
 const br=.55+(t>T1?.11*Math.sin((t-T1)*2.6):0)+.3*flash;document.querySelectorAll('.halo').forEach(e=>e.setAttribute('opacity',br.toFixed(3)));
 // star
 const q=P(t,T1-.04,.55),sc=q<=0?0:Math.max(.01,back(q)),pu=t>T1+.6?1+.018*Math.sin((t-T1)*2.6):1;
 $('st').setAttribute('transform',`translate(597 205) rotate(${(-70*(1-eo(q))).toFixed(2)}) scale(${(sc*pu).toFixed(4)}) translate(-597 -205)`);$('st').style.visibility=q>0?'visible':'hidden';
 // room lights
 cb.clearRect(0,0,1080,1350);for(const b of BK)glow(cb,b.x,b.y,b.r*3.4,(.16+.16*Math.sin(t*b.w*2+b.f))*P(t,0,.6));
 for(const d of DU){const y=((d.y-d.v*t)%1350+1350)%1350;glow(cb,d.x+9*Math.sin(t*d.w+d.f),y,d.r*4,(.3+.22*Math.sin(t*2*d.w+d.f)))}
 // travelling head + glints + burst
 cx.clearRect(0,0,1080,1350);
 for(const s of segs)if(s.g==='F'&&t>=s.a&&t<s.a+s.d){const v=P(t,s.a,s.d);for(let k=0;k<7;k++){const u=cl(v-k*.012*400/s.L);const c=s.p.getPointAtLength((s.r?1-u:u)*s.L);glow(cx,c.x*K,c.y*K,k?26-k*2:78,k?.35-.04*k:.95)}const c=s.p.getPointAtLength((s.r?1-v:v)*s.L);spark(cx,c.x*K,c.y*K,15,.95)}
 for(const g of GL){const al=P(t,g.s.a+g.s.d,.4)*Math.pow(Math.max(0,Math.sin(t*g.w+g.f)),7);spark(cx,g.x,g.y,g.r,al*.95)}
 const sx=597*K,sy=205*K;if(t>T1){glow(cx,sx,sy,330,.75*flash+.17+.05*Math.sin((t-T1)*2.6),'255,190,80');for(const b of BU){const u=P(t,T1+.03,b.l);if(u<1&&u>0){const r=b.v*eo(u);spark(cx,sx+Math.cos(b.a)*r,sy+Math.sin(b.a)*r+40*u*u,b.r,(1-u))}}
  const tw=Math.pow(Math.max(0,Math.sin((t-T1)*1.7-1)),10);spark(cx,sx+22,sy-16,20,tw*.9)}
 // logos
 for(const[n,d]of[['.lg',.15],['.rl',.27]]){const e=document.querySelector(n),u=eo(P(t,d,.55));e.style.opacity=u;e.style.transform=`translateY(${-26*(1-u)}px)`}
 // tagline
 $('scrim').style.opacity=P(t,4.7,.6);
 sp.forEach((e,i)=>{const u=eo(P(t,4.95+i*.16,.5));e.style.opacity=u;e.style.transform=`translateY(${30*(1-u)}px)`});
 const w=P(t,5.85,.95),wx=40+(570-40)*w+ (w>=1?500:0);$('wr').setAttribute('width',w>0?wx:0);$('ghost').setAttribute('opacity',(.55*P(t,5.6,.25)*(1-P(t,6.7,.2))).toFixed(3));
 const fl=t>6.8&&t<7.08?(Math.floor((t-6.8)*30)%4<2?.72:1):1;$('wd').style.opacity=fl;$('wh').setAttribute('opacity',(.55+(t>7?.1*Math.sin((t-7)*2.6):0)).toFixed(3));
 if(w>0&&w<1){const X=wx*K,Y=1243*K+14*Math.sin(w*26);cx.save();cx.restore();$('wq').innerHTML=`<circle cx="${wx}" cy="${1243+16*Math.sin(w*26)}" r="26" fill="#fdb913" opacity=".7" filter="url(#g2)"/><circle cx="${wx}" cy="${1243+16*Math.sin(w*26)}" r="8" fill="#fffdf6" filter="url(#g1)"/>`}else $('wq').innerHTML='';
 // footer + bee
 const f=eo(P(t,6.95,.6));$('ft').style.transform=`translateY(${130*(1-f)}px)`;
 const bq=eio(P(t,7.45,1.15));bp.style.strokeDashoffset=bL*(1-bq);$('bee').style.opacity=t>=7.45?1:0;
 const c=bp.getPointAtLength(bL*bq),c2=bp.getPointAtLength(Math.min(bL,bL*bq+14)),c1=bp.getPointAtLength(Math.max(0,bL*bq-14));let an=Math.atan2(c2.y-c1.y,c2.x-c1.x)*57.3;const se=eo(P(t,8.3,.35));an=an*(1-se);const hov=t>8.6?5*Math.sin((t-8.6)*5)*P(t,8.6,.3)*(1-P(t,9.5,.3)):0,bz=t<8.6?1+.05*Math.sin(t*90):1;
 $('bg').setAttribute('transform',`translate(${c.x-1003} ${c.y-209+hov}) rotate(${an.toFixed(1)} 1003 209) scale(1 ${bz}) translate(0 ${(209/bz-209).toFixed(2)})`);
};
'''+foot+'</script>'
# the photo's own id must not clash with the svg clip id
html=html.replace('id="ph"><rect','id="phc"><rect').replace('url(#ph)','url(#phc)')
open('nibtera-xmas-45-anim.html','w').write(html)
