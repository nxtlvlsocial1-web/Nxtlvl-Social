// Captions and the timeline strip, drawn as transparent frames -> overlay/o_0001.png ... Usage: node build/overlay.cjs [frames...]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),P=path.join(__dirname,'..')+'/';
const b64=(f,m)=>`data:${m};base64,${fs.readFileSync(P+f).toString('base64')}`,ph=JSON.parse(fs.readFileSync(P+'plan/phrases.json'));
// words, placed inside each phrase by how long they take to say
const W=[[[0,'This'],[.13,'is'],[.23,'how'],[.38,'you'],[.48,'open'],[.68,'a'],[.76,'*reel.']],[[0,'Not'],[.24,'like'],[.48,'*this.']],[[0,'Cut'],[.40,'the'],[.55,'*wait.']],[[0,'Open'],[.24,'on'],[.40,'the'],[.52,'*action.']]];
const lines=W.map((w,i)=>{const p=ph[i],d=p.e-p.s;return w.map(([k,t])=>({t:t.replace('*',''),key:t[0]=='*',s:p.s+k*d}))});
// closing line, not spoken: says what the toast stands for
lines.push(['*Toast','=','your','clip\u2019s','best','moment'].map((t,j)=>({t:t.replace('*',''),key:t[0]=='*',s:5.72+j*.07})));
const ends=[1.68,3.02,3.98,5.64,7.50];
const html=`<style>@font-face{font-family:Inter;font-weight:800;src:url(${b64('assets/fonts/inter-latin-800-normal.woff2','font/woff2')})}*{margin:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:Inter;font-weight:800}
.cap{position:absolute;left:60px;right:60px;top:1408px;height:112px;display:flex;justify-content:center;align-items:center;gap:22px;font-size:88px;letter-spacing:-2.5px;color:#fff;white-space:nowrap;text-shadow:0 3px 6px rgba(40,18,4,.55),0 0 38px rgba(40,18,4,.60)}.cap span{display:inline-block}.k{color:#FFD15C}#c0{font-size:72px;gap:17px;letter-spacing:-2px}#c4{font-size:62px;gap:15px;letter-spacing:-1.5px}
#strip{position:absolute;left:0;top:262px;width:1080px;height:190px}.seg{position:absolute;top:0;height:176px;border-radius:22px;overflow:hidden;display:flex;box-shadow:0 14px 34px rgba(45,25,10,.38)}.seg i{flex:1;background-size:cover;border-right:3px solid rgba(20,14,10,.55)}.seg i:last-child{border:0}
.lab{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:46px;letter-spacing:-1px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.6)}
#w{left:70px;width:670px}#w i{filter:grayscale(1) brightness(.82)}#t{left:748px;width:262px}#t:after{content:"";position:absolute;inset:0;border:7px solid #FFD15C;border-radius:22px}
#ph{position:absolute;top:-16px;width:8px;height:208px;border-radius:4px;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,.5)}#ph:before{content:"";position:absolute;left:-11px;top:-6px;width:30px;height:30px;border-radius:50%;background:#fff}
#bl{position:absolute;left:740px;top:-26px;width:8px;height:228px;background:#FF4D2E;border-radius:4px}</style>
<div id=strip><div class=seg id=w>${`<i style="background-image:url(${b64('plan/thumb_wait.png','image/png')});background-position:50% 47%"></i>`.repeat(5)}<div class=lab>your slow intro</div></div><div class=seg id=t>${`<i style="background-image:url(${b64('plan/thumb_toast.png','image/png')});background-position:50% 9%"></i>`.repeat(2)}</div><div id=bl></div><div id=ph></div></div>
${lines.map((l,i)=>`<div class=cap id=c${i}>${l.map(w=>`<span class="${w.key?'k':''}">${w.t}</span>`).join('')}</div>`).join('')}`;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),o3=x=>1-(1-x)**3,back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2;
function draw({lines,ends,t}){const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),o3=x=>1-(1-x)**3,back=x=>1+2.2*(x-1)**3+1.2*(x-1)**2,$=s=>document.querySelector(s),st=(e,o)=>Object.assign(e.style,o);
 lines.forEach((l,i)=>{const s0=i?l[0].s-.03:-1,on=t>=s0&&t<ends[i],c=$('#c'+i);st(c,{display:on?'flex':'none'});if(!on)return;[...c.children].forEach((e,j)=>{const x=i==0?1:cl((t-l[j].s+.05)/.14),q=back(x);let k=q;if(i==0&&l[j].key)k=1+.10*Math.exp(-Math.max(0,t-l[j].s)*7)*(t>=l[j].s?1:0);st(e,{opacity:x>0?1:0,transform:`translateY(${(1-q)*34}px) scale(${.72+.28*k})`})});st(c,{opacity:i==4?1-cl((t-(ends[i]-.2))/.2):1})});
 const S=$('#strip'),a=cl((t-1.98)/.26),out=cl((t-3.98)/.24),CUT=3.34;st(S,{display:a>0&&out<1?'block':'none',transform:`translateY(${(1-back(a))*-150}px) scale(${1-.25*out})`,opacity:o3(a)*(1-out)});
 const c=cl((t-CUT)/.36),sl=o3(cl((t-CUT-.05)/.30));st($('#w'),{transform:`translate(${-60*c}px,${520*c*c}px) rotate(${-13*c}deg)`,transformOrigin:'30% 100%',opacity:1-cl((c-.45)/.5)});
 st($('#t'),{transform:`translateX(${-339*sl}px) scale(${1+.28*sl})`});const f=t<CUT-.10?0:1-cl((t-CUT)/.16);st($('#bl'),{opacity:f,transform:`scaleY(${cl((t-CUT+.10)/.08)})`,transformOrigin:'50% 0'});
 const px=t<CUT?78+ (430)*cl((t-2.10)/(CUT-2.10)):0;st($('#ph'),{display:t<CUT+.02?'block':'none',left:px+'px'})}
(async()=>{const b=await chromium.launch(),want=process.argv.slice(2).map(Number),F=want.length?want:Array.from({length:228},(_,i)=>i+1);fs.mkdirSync(P+'overlay',{recursive:true});
 await Promise.all([0,1].map(async m=>{const pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.setContent(html);await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(200);
  for(let i=m;i<F.length;i+=2){await pg.evaluate(draw,{lines,ends,t:(F[i]-1)/30});await pg.screenshot({path:P+`overlay/o_${String(F[i]).padStart(4,'0')}.png`,omitBackground:true})}}));await b.close()})()
