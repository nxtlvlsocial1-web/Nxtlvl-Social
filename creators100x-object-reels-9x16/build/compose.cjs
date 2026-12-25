const {chromium}=require('playwright'),fs=require('fs'),S=__dirname+'/';
const f=__dirname+'/../../brands/creators-100x/fonts/inter-latin-700-normal.woff2',d=p=>`data:image/png;base64,${fs.readFileSync(S+'out/'+p+'.png').toString('base64')}`;
const B={ '1_toast':[['toast_a','Don’t start with the toaster.'],['toast_b','Start with the toast.']],
 '2_hidden_cut':[['car_a','There’s a cut in this video.'],['SPLIT','It’s behind the mug.']],
 '3_toy_or_movie':[['truck_a','From up here, it’s a toy.'],['truck_b','From down here, it’s a movie.']],
 '4_move_the_light':[['cake_a','Light behind it.'],['cake_b','Light beside it.']],
 '5_whats_in_the_box':[['box_a','Same box.'],['box_b','Now it’s full of bricks.']],
 '6_creedom_toast':[['phone','']]};
fs.mkdirSync(S+'final',{recursive:true});(async()=>{const b=await chromium.launch(),want=process.argv.slice(2);
for(const [k,v] of Object.entries(B)){ if(want.length&&!want.includes(k))continue;
 const W=1080*v.length+(v.length-1)*24,pg=await b.newPage({viewport:{width:W,height:1920}});
 await pg.setContent(`<style>@font-face{font-family:Inter;src:url(data:font/woff2;base64,${fs.readFileSync(f).toString('base64')})}*{margin:0}body{display:flex;gap:24px;background:#fff}.f{position:relative;width:1080px;height:1920px;overflow:hidden}.f img{position:absolute;inset:0;width:1080px;height:1920px}.c{position:absolute;left:60px;right:60px;top:1400px;text-align:center;font:700 60px/1.15 Inter;color:#fff;letter-spacing:-1px;text-shadow:0 2px 5px rgba(0,0,0,.55),0 0 34px rgba(0,0,0,.55)}</style>`+v.map(([p,t])=>`<div class=f>${p=='SPLIT'?`<img src="${d('car_a2')}"><img src="${d('car_b')}" style="clip-path:inset(0 0 0 540px)">`:`<img src="${d(p)}">`}<div class=c ${/toast_|box_b/.test(p)?"style=top:285px":""}>${t}</div></div>`).join(''));
 await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(300);await pg.screenshot({path:S+`final/${k}.jpg`,type:'jpeg',quality:93});await pg.close()}
await b.close()})()
