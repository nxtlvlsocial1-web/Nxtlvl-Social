// v5 graphics, drawn as transparent frames. Usage: node build/overlay.cjs text|cards [frames...]   -> overlay/text/o_0001.png ... or overlay/cards/...
//   text : captions, the "Clip 1 / Clip 2" badge, the visible-cut timeline, what else works instead of a mug
//   cards: the two clips side by side, put together, then full screen (needs SRC = folder with the final frames f_0113 ... f_0178)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),P=path.join(__dirname,'..')+'/';
const b64=(f,m)=>`data:${m};base64,${fs.readFileSync(f[0]=='/'?f:P+f).toString('base64')}`,ph=Object.fromEntries(JSON.parse(fs.readFileSync(P+'plan/phrases.json')).map(p=>[p.line,p]));
const LAYER=process.argv[2],NF=605;
// captions: [line, when it goes, size, [share of the line, word]...]; * = key word
// captions: every word appears when it is spoken (plan/heard.json, in script order); * = yellow; number = size; second number = stays until
const HW=JSON.parse(fs.readFileSync(P+'plan/heard.json'));let hi=0;
// recognition can put the first word of a line too early, into the pause before it: never show a word before its line starts
{let k=0;for(const p of JSON.parse(fs.readFileSync(P+'plan/phrases.json'))){for(const _ of p.text.split(' ')){HW[k].s=Math.max(HW[k].s,p.s);k++}}}
const C=[[67,1.97,'Make two clips look like *one.'],[88,3.90,'No, not like *this!'],[88,0,'Film *clip *1'],[88,0,'until the *mug'],[88,6.56,'covers the *camera.'],[88,0,'Then start *clip *2'],[84,9.42,'behind that *same *mug.'],
[80,11.3,'Now put them *together'],[74,13.74,'and it looks like *one *shot!'],[88,0,'Do it again,'],[72,16.28,"and you're on the *moon!"],[84,17.53,'Even your *hand works.']];
const lines=C.map(([z,end,x])=>({z,end,w:x.split(' ').map(t=>({t:t.replace('*',''),key:t[0]=='*',s:HW[hi++].s-.03}))})),CTA=lines.length;
if(!/comment/i.test(HW[hi].w)||!/car/i.test(HW[hi+1].w))throw Error('captions and voice do not match at '+HW[hi].w);const cs=HW[hi].s-.03,car=HW[hi+1].s-.03;
lines.push({z:84,end:99,w:[{t:'Comment',s:cs},{t:'CAR',key:1,s:car}]});lines.forEach((l,i)=>{const n=lines[i+1]?lines[i+1].w[0].s-.03:99;l.end=Math.min(l.end||n,n)});   // two lines are never up together

// badge: [from, to, text, amber]
const B=[[-1,1.0,'Clip 1',0],[1.0,1.80,'Clip 2',1],[4.02,6.60,'Clip 1',0],[11.107,11.883,'Clip 1',0],[11.883,14.833,'Clip 2',1],[14.833,17.133,'Clip 3',0]];
const th=n=>`background-image:url(${b64('plan/'+n+'.png','image/png')});background-position:50% 50%`,INK='text-shadow:0 3px 6px rgba(30,16,6,.85),0 0 24px rgba(30,16,6,.6),0 0 60px rgba(30,16,6,.75)';
const html=`<style>@font-face{font-family:Inter;font-weight:800;src:url(${b64('assets/fonts/inter-latin-800-normal.woff2','font/woff2')})}*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Inter;font-weight:800}
.cap{position:absolute;left:40px;right:40px;top:1408px;height:112px;display:flex;justify-content:center;align-items:center;gap:.25em;letter-spacing:-.028em;color:#fff;white-space:nowrap;${INK}}.cap span{display:inline-block}.k{color:#FFD15C}#c${CTA}{top:1384px;height:86px}
#sub{position:absolute;left:60px;right:60px;top:1470px;height:46px;line-height:46px;text-align:center;font-size:40px;letter-spacing:-.8px;color:#fff;white-space:nowrap;${INK}}
.pill{position:absolute;height:84px;line-height:82px;border-radius:42px;padding:0 38px;font-size:52px;letter-spacing:-1.6px;white-space:nowrap;box-shadow:0 12px 30px rgba(30,18,8,.35);background:#fff;color:#2A1A10}.pill.y{background:#FFD15C}
#badge{left:0;right:0;margin:auto;width:max-content;top:290px}#badge.rec:before{content:"";display:inline-block;width:26px;height:26px;border-radius:50%;background:#FF4D2E;margin-right:16px;vertical-align:2px;opacity:var(--o,1);scale:var(--s,1)}
#chips{position:absolute;left:0;right:0;top:290px;display:flex;justify-content:center;gap:20px}#chips .pill{position:static;font-size:50px;padding:0 32px}
#strip{position:absolute;left:0;top:264px;width:1080px;height:170px}.seg{position:absolute;top:0;height:170px;border-radius:22px;overflow:hidden;display:flex;box-shadow:0 14px 34px rgba(30,18,8,.42)}.seg i{flex:1;background-size:cover;border-right:3px solid rgba(20,14,10,.5)}.seg i:last-child{border:0}
#ph{position:absolute;top:-16px;width:8px;height:202px;border-radius:4px;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.55)}#ph:before{content:"";position:absolute;left:-11px;top:-6px;width:30px;height:30px;border-radius:50%;background:#fff}
#cl{position:absolute;left:536px;top:-18px;width:8px;height:206px;border-radius:4px;background:#FF4D2E}#tag{position:absolute;left:330px;width:420px;top:196px;height:62px;line-height:60px;border-radius:31px;text-align:center;font-size:42px;letter-spacing:-1.2px;white-space:nowrap;background:#FF4D2E;color:#fff}
.card{position:absolute;width:432px;height:768px;top:470px;border-radius:34px;overflow:hidden;background:#d8d0c8;box-shadow:0 26px 60px rgba(40,24,10,.45)}.card canvas{position:absolute;inset:0;width:100%;height:100%}.card b{position:absolute;inset:0;border-radius:inherit;border:12px solid #fff}
.card u{position:absolute;left:50%;top:50%;width:46%;aspect-ratio:3/4;translate:-50% -50%;border-radius:26px;${th('thumb_m')};background-size:cover;box-shadow:0 12px 30px rgba(40,24,10,.35)}.lab{top:362px;width:max-content;translate:-50% 0}#l1{left:292px}#l2{left:788px}</style>
${LAYER=='text'?`<div id=strip><div class=seg id=s1 style="left:70px;width:466px">${`<i style="${th('thumb_k')}"></i>`.repeat(4)}</div><div class=seg id=s2 style="left:544px;width:466px">${`<i style="${th('thumb_d')}"></i>`.repeat(4)}</div><div id=cl></div><div id=tag>you can see the cut</div><div id=ph></div></div>
<div class=pill id=badge></div><div id=chips>${['Hand','Door','Wall','Tree'].map((x,i)=>`<div class="pill${i?'':' y'}">${x}</div>`).join('')}</div>
${lines.map((l,i)=>`<div class=cap id=c${i} style="font-size:${l.z}px">${l.w.map(w=>`<span class="${w.key?'k':''}">${w.t}</span>`).join('')}</div>`).join('')}<div id=sub>20 things you can use instead of a mug</div>`:
`<div class=card id=k1><canvas width=1080 height=1920></canvas><u></u><b></b></div><div class=card id=k2><canvas width=1080 height=1920></canvas><u></u><b></b></div><div class="pill lab" id=l1>Clip 1</div><div class="pill lab y" id=l2>Clip 2</div>`}`;
const H=`const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),o3=x=>1-(1-x)**3,io=x=>x*x*x*(x*(6*x-15)+10),back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2,$=s=>document.querySelector(s),st=(e,o)=>Object.assign(e.style,o),L=(a,b,q)=>a+(b-a)*q;`;
const text=new Function('{lines,CTA,B,t}',H+`
 lines.forEach((l,i)=>{const w=l.w,s0=i?w[0].s-.03:-1,on=t>=s0&&t<l.end,c=$('#c'+i);st(c,{display:on?'flex':'none'});if(!on)return;[...c.children].forEach((e,j)=>{const x=i==0?1:cl((t-w[j].s+.05)/.14),q=back(x);let k=q;if(i==0&&w[j].key)k=1+.10*Math.exp(-Math.max(0,t-w[j].s)*7)*(t>=w[j].s?1:0);st(e,{opacity:x>0?1:0,transform:'translateY('+(1-q)*34+'px) scale('+(.72+.28*k)+')'})})});
 const u=cl((t-lines[CTA].w[0].s-.18)/.2);st($('#sub'),{opacity:u,transform:'translateY('+(1-o3(u))*18+'px)'});
 const b=B.find(q=>t>=q[0]-1e-4&&t<q[1]-1e-4),bg=$('#badge');st(bg,{display:b?'block':'none'});if(b){bg.textContent=b[2];bg.style.setProperty('--o',.62+.38*Math.cos((t-4.02)*Math.PI*4));bg.style.setProperty('--s',.9+.14*Math.cos((t-4.02)*Math.PI*4));bg.className='pill'+(b[3]?' y':'')+(b[0]==4.02?' rec':'');const x=b[0]<0?1:cl((t-b[0])/.16),z=cl((b[1]-t)/.08);st(bg,{transform:'scale('+(.6+.4*back(x))+')',opacity:b[1]==1.80||b[1]==6.60||b[1]==17.133?z:1})}
 [...$('#chips').children].forEach((e,i)=>{const x=cl((t-17.18-i*.12)/.16),z=cl((18.05-t)/.10);st(e,{opacity:x>0?z:0,transform:'scale('+(.6+.4*back(x))+')'})});
 // n = frame, s = rendered frame on screen (build/timeline.py): the playhead follows the picture, also through the quick rewind
 const n=Math.round(t*30)+1,s=n<92?n-5:n<97?84-3*(n-92):n-26,C=2.7333,C2=3.4333,k2=t>=C2?t-C2:9,a=cl((t-2.1667)/.24),out=cl((t-3.8667)/.2),show=a>0&&out<1;st($('#strip'),{display:show?'block':'none',transform:'translateY('+(1-back(a))*-150+'px) scale('+(1-.2*out)+')',opacity:o3(a)*(1-out)});
 if(show){const px=s<78?78+462*(s-61)/17:540+8.67*(s-78),hit=cl((t-C)/.10),q=Math.min(k2,t-C),sh=t>=C?Math.exp(-q*11)*Math.sin(q*70)*12:0,g=cl((t-C)/.16);st($('#ph'),{left:px-4+'px'});st($('#s1'),{transform:'translateX('+(sh-6*hit)+'px)'});st($('#s2'),{transform:'translateX('+(6*hit-sh)+'px)'});st($('#cl'),{opacity:hit,transform:'scaleY('+(1+.25*Math.exp(-Math.max(0,q)*9))+')'});st($('#tag'),{display:g>0?'block':'none',transform:'scale('+(.6+.4*back(g))*(1+.14*Math.exp(-k2*9))+')',opacity:g})}`);
// cards. clip 1 plays 116 -> 148 and stops on the mug; clip 2 waits on the mug (150), shows the desert, goes back; snap on "together"; the joined clip plays from 113 and grows to full screen at 11.1
const f1=t=>t<10.6666?Math.min(148,116+Math.floor((t-6.62)*30+.01)):113+Math.round((t-10.6667)*30),f2=t=>t<8.85?150:t<9.8?Math.min(178,150+Math.round((t-8.85)*30)):Math.max(150,178-Math.round((t-9.8)*90));
const cards=new Function('{t}',H+`
 const p1=cl((t-6.62)/.24),p2=cl((t-7.30)/.24),j=cl((t-10.227)/.30),q=j*j*(3-2*j)*(j<1?1:1),sn=t>=10.507?Math.exp(-(t-10.507)*9)*Math.cos((t-10.507)*26):0,g=io(cl((t-10.707)/.393)),same=cl((t-8.46)/.12)*(1-cl((t-8.90)/.2))+cl((t-10.087)/.12)*(1-cl((t-10.727)/.15));
 const w=L(432,1080,g),h=w*16/9,x1=L(L(76,324,q),0,g),x2=L(572,324,q),y=L(470,0,g),one=t>=10.547;
 st($('#k1'),{display:p1>0?'block':'none',left:x1+'px',top:y+'px',width:w+'px',height:h+'px',borderRadius:L(34,0,g)+'px',opacity:cl(p1*3),transform:'scale('+((.7+.3*back(p1))*(1+.05*sn))+')'});
 st($('#k2'),{display:p2>0&&!one?'block':'none',left:x2+'px',opacity:cl(p2*3),transform:'scale('+(.7+.3*back(p2))*(1+.05*sn)+')'});
 for(const k of ['#k1','#k2']){const c=same;st($(k+' b'),{borderWidth:L(12+8*c,0,g)+'px',borderColor:'rgb('+[255,L(255,209,c),L(255,92,c)].map(Math.round)+')'})}
 const m1=t<10.657?back(cl((t-7.98)/.18)):0,m2=t<8.92?back(cl((t-7.46)/.18))*(1-cl((t-8.82)/.10)):back(cl((t-10.087)/.14));st($('#k1 u'),{scale:m1,opacity:m1>.02?1:0});st($('#k2 u'),{scale:m2,opacity:m2>.02?1:0});
 const lo=1-cl((t-10.227)/.14);st($('#l1'),{display:p1>0&&lo>0?'block':'none',opacity:cl(p1*3)*lo,transform:'scale('+(.7+.3*back(p1))+')'});st($('#l2'),{display:p2>0&&lo>0?'block':'none',opacity:cl(p2*3)*lo,transform:'scale('+(.7+.3*back(p2))+')'})`);
(async()=>{const b=await chromium.launch(),want=process.argv.slice(3).map(Number),all=LAYER=='text'?Array.from({length:NF},(_,i)=>i+1):Array.from({length:134},(_,i)=>i+200),F=want.length?want:all,OUT=P+'overlay/'+LAYER+'/';fs.mkdirSync(OUT,{recursive:true});
 const src=n=>{for(const e of ['jpg','png']){const f=`${process.env.SRC}/f_${String(n).padStart(4,'0')}.${e}`;if(fs.existsSync(f))return b64(path.resolve(f),e=='jpg'?'image/jpeg':'image/png')}throw Error('no frame '+n)};
 await Promise.all([0,1,2].map(async m=>{const pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.setContent(html);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(200);
  for(let i=m;i<F.length;i+=3){const t=(F[i]-1)/30;if(LAYER=='cards'){const a=t<6.62?null:src(f1(t)),c=t<7.30||t>10.57?null:src(f2(t));await pg.evaluate(async q=>{for(const [s,u] of q)if(u){const im=new Image();im.src=u;await im.decode();const x=document.querySelector(s+' canvas').getContext('2d');x.imageSmoothingQuality='high';x.drawImage(im,0,0,1080,1920)}},[['#k1',a],['#k2',c]]);await pg.evaluate(cards,{t})}else await pg.evaluate(text,{lines,CTA,B,t});
   await pg.screenshot({path:OUT+`o_${String(F[i]).padStart(4,'0')}.png`,omitBackground:true})}}));await b.close()})()
