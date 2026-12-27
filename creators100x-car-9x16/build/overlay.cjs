// Captions and the timeline strip (the visible cut, then the hidden one), drawn as transparent frames -> overlay/o_0001.png ... Usage: node build/overlay.cjs [frames...]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),P=path.join(__dirname,'..')+'/';
const b64=(f,m)=>`data:${m};base64,${fs.readFileSync(P+f).toString('base64')}`,ph=JSON.parse(fs.readFileSync(P+'plan/phrases.json'));
// words, placed inside each phrase by how long they take to say; * = key word
const W=[[[0,'This'],[.13,'is'],[.23,'how'],[.36,'you'],[.46,'hide'],[.66,'a'],[.74,'*cut.']],[[0,'Not'],[.24,'like'],[.48,'*this.']],[[0,'Wait'],[.30,'for'],[.44,'the'],[.56,'*mug.']],[[0,'Then'],[.20,'cut'],[.42,'*behind'],[.82,'it.']],
[[0,'Now'],[.17,'you’re'],[.30,'in'],[.40,'the'],[.50,'*desert.']],[[0,'Or'],[.18,'on'],[.34,'the'],[.48,'*moon.']],[[0,'Then'],[.24,'back'],[.50,'*home.']]];
const lines=W.map((w,i)=>{const p=ph[i],d=p.e-p.s;return w.map(([k,t])=>({t:t.replace('*',''),key:t[0]=='*',s:p.s+k*d}))}),CTA=lines.length;
lines.push([{t:'Comment',s:ph[7].s},{t:'CAR',key:1,s:ph[7].s+.42}]);
const ends=[1.66,3.06,4.42,5.92,7.62,9.55,11.5,99];
const th=(n,p)=>`background-image:url(${b64('plan/'+n+'.png','image/png')});background-position:${p}`;
const html=`<style>@font-face{font-family:Inter;font-weight:800;src:url(${b64('assets/fonts/inter-latin-800-normal.woff2','font/woff2')})}*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Inter;font-weight:800}
.cap{position:absolute;left:60px;right:60px;top:1408px;height:112px;display:flex;justify-content:center;align-items:center;gap:22px;font-size:88px;letter-spacing:-2.5px;color:#fff;white-space:nowrap;text-shadow:0 3px 6px rgba(30,16,6,.85),0 0 24px rgba(30,16,6,.6),0 0 60px rgba(30,16,6,.75)}.cap span{display:inline-block}.k{color:#FFD15C}#c0{font-size:76px;gap:17px;letter-spacing:-2px}#c4{font-size:76px;gap:17px;letter-spacing:-2px}#c${CTA}{top:1384px;height:86px;font-size:84px}
#sub{position:absolute;left:60px;right:60px;top:1470px;height:46px;line-height:46px;text-align:center;font-size:40px;letter-spacing:-.8px;color:#fff;white-space:nowrap;text-shadow:0 2px 5px rgba(30,16,6,.85),0 0 18px rgba(30,16,6,.6),0 0 44px rgba(30,16,6,.75)}
#strip{position:absolute;left:0;top:264px;width:1080px;height:170px}.seg{position:absolute;top:0;height:170px;border-radius:22px;overflow:hidden;display:flex;box-shadow:0 14px 34px rgba(30,18,8,.42)}.seg i{flex:1;background-size:cover;border-right:3px solid rgba(20,14,10,.5)}.seg i:last-child{border:0}
#ph{position:absolute;top:-16px;width:8px;height:202px;border-radius:4px;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.55)}#ph:before{content:"";position:absolute;left:-11px;top:-6px;width:30px;height:30px;border-radius:50%;background:#fff}
#cl{position:absolute;left:536px;top:-18px;width:8px;height:206px;border-radius:4px}#tag{position:absolute;left:390px;width:300px;top:196px;height:58px;line-height:56px;border-radius:29px;text-align:center;font-size:38px;letter-spacing:-1.1px;white-space:nowrap}
#mug{position:absolute;left:470px;top:-10px;width:140px;height:190px;border-radius:20px;background-size:cover;border:7px solid #FFD15C;box-shadow:0 14px 34px rgba(30,18,8,.5)}</style>
<div id=strip><div class=seg id=s1 style="left:70px;width:466px">${`<i style="${th('thumb_k','50% 53%')}"></i>`.repeat(4)}</div><div class=seg id=s2 style="left:544px;width:466px">${`<i style="${th('thumb_d','50% 53%')}"></i>`.repeat(4)}</div><div id=mug style="${th('thumb_m','50% 50%')}"></div><div id=cl></div><div id=tag></div><div id=ph></div></div>
${lines.map((l,i)=>`<div class=cap id=c${i}>${l.map(w=>`<span class="${w.key?'k':''}">${w.t}</span>`).join('')}</div>`).join('')}<div id=sub>20 things to hide a cut behind</div>`;
function draw({lines,ends,t,CTA}){const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),o3=x=>1-(1-x)**3,back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2,$=s=>document.querySelector(s),st=(e,o)=>Object.assign(e.style,o);
 lines.forEach((l,i)=>{const s0=i?l[0].s-.03:-1,on=t>=s0&&t<ends[i],c=$('#c'+i);st(c,{display:on?'flex':'none'});if(!on)return;[...c.children].forEach((e,j)=>{const x=i==0?1:cl((t-l[j].s+.05)/.14),q=back(x);let k=q;if(i==0&&l[j].key)k=1+.10*Math.exp(-Math.max(0,t-l[j].s)*7)*(t>=l[j].s?1:0);st(e,{opacity:x>0?1:0,transform:`translateY(${(1-q)*34}px) scale(${.72+.28*k})`})})});
 const u=cl((t-lines[CTA][0].s-.18)/.2);st($('#sub'),{opacity:u,transform:`translateY(${(1-o3(u))*18}px)`});
 // timeline, twice: the cut in the open (red), then the cut under the mug (amber)
 const H=2.5667,C=4.95,bad=t<3.15,a=cl((t-(bad?2.0:3.62))/.24),out=cl((t-(bad?3.0:5.72))/.2),show=a>0&&out<1,cut=bad?H:C;
 st($('#strip'),{display:show?'block':'none',transform:`translateY(${(1-back(a))*-150}px) scale(${1-.2*out})`,opacity:o3(a)*(1-out)});if(!show)return;
 const px=bad?78+(462)*((t-2.0)/(H-2.0)):180+(360)*cl((t-3.62)/(C-3.62)),after=bad?540+260*(t-H):540+230*(t-C);st($('#ph'),{left:Math.min(1000,(t<cut?px:after)-4)+'px'});
 const hit=cl((t-cut)/.10),sh=bad?Math.exp(-Math.max(0,t-cut)*11)*Math.sin((t-cut)*70)*12*(t>=cut?1:0):0;st($('#s1'),{transform:`translateX(${sh-(bad?6*hit:0)}px)`});st($('#s2'),{transform:`translateX(${-sh+(bad?6*hit:0)}px)`});
 st($('#cl'),{background:bad?'#FF4D2E':'#FFD15C',opacity:bad?hit:0,transform:`scaleY(${bad?1+.25*Math.exp(-Math.max(0,t-cut)*9):1})`});
 const m=bad?0:cl((t-3.80)/.22);st($('#mug'),{display:m>0?'block':'none',transform:`scale(${back(m)*(1+.16*Math.exp(-Math.max(0,t-cut)*7)*(t>=cut?1:0))})`});
 const g=cl((t-cut-(bad?.0:-.0))/.16);const T=$('#tag');T.textContent=bad?'you can see it':'hidden cut';st(T,{display:g>0?'block':'none',background:bad?'#FF4D2E':'#FFD15C',color:bad?'#fff':'#2A1A10',transform:`scale(${.6+.4*back(g)})`,opacity:g})}
(async()=>{const b=await chromium.launch(),want=process.argv.slice(2).map(Number),F=want.length?want:Array.from({length:402},(_,i)=>i+1);fs.mkdirSync(P+'overlay',{recursive:true});
 await Promise.all([0,1].map(async m=>{const pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.setContent(html);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(200);
  for(let i=m;i<F.length;i+=2){await pg.evaluate(draw,{lines,ends,CTA,t:(F[i]-1)/30});await pg.screenshot({path:P+`overlay/o_${String(F[i]).padStart(4,'0')}.png`,omitBackground:true})}}));await b.close()})()
