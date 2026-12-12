const $=s=>document.querySelector(s),panel=$('#panel'),modal=$('#modal'),zone=$('#zone'),msg=$('#message')
const icon=d=>'<svg viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.3" fill="none"><path d="'+d+'"/></svg>'
const pack=icon('M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5M12 12v10M8 4.5l9 5v4')
const cash=n=>'¥'+n.toLocaleString('ja-JP')
let stage,load=[],drag,scrollXGame=0,muted=false,audio,timer,gas=false,brake=false
function tone(f=500,d=.09){
 if(muted||!window.AudioContext)return
 audio??=new AudioContext()
 let o=audio.createOscillator(),g=audio.createGain()
 o.frequency.value=f;o.type='square';o.connect(g);g.connect(audio.destination);g.gain.value=.035;g.gain.exponentialRampToValueAtTime(.0001,audio.currentTime+d);o.start();o.stop(audio.currentTime+d)
}
function sound(){ $('#sound').innerHTML=icon('M3 9h4l5-4v14l-5-4H3z '+(muted?'M16 9l6 6m0-6-6 6':'M16 8q4 4 0 8M19 5q7 7 0 14'));$('#sound').ariaPressed=String(!muted)}
sound();$('#sound').onclick=()=>{muted=!muted;sound();tone()}
function show(html,label,action){
 modal.innerHTML=html+'<button class="primary">'+label+'</button>';modal.querySelector('button').onclick=()=>{modal.close();action?.()};modal.showModal()
}
$('#help').onclick=()=>show('<h2>遊び方</h2><p>① 荷物をタップすると自動で積めます。ドラッグなら好きな位置へ。荷台から外へ出すか、積込済みのカードを押すと戻せます。</p><p>② 重い物は下に、背の高い物は運転席側に。積み残した荷物の報酬はありません。</p><p>③ アクセル（→ / D）とブレーキ（← / A）を長押し。黄色い標識の先は段差です。手前で速度を落としましょう。</p><p>④ 破損で報酬は半額、落下でゼロ。時間制限はありません。</p>','閉じる')
function note(t){msg.textContent=t;clearTimeout(timer);timer=setTimeout(()=>msg.textContent='',1750)}
function phase(s){stage=s;$('#scene').classList.toggle('driving',!!s);note('');document.querySelectorAll('nav b').forEach((e,i)=>e.classList.toggle('active',s===i));zone.hidden=!!s;gas=brake=false}
function start(){
 phase(0);load=[];scrollXGame=0;drag=null
 panel.innerHTML='<div class="heading">荷物一覧<small>ドラッグで荷台に積み込み、タップで自動配置</small><button class="link" id="reset">'+icon('M3 4v6h6M3 10a9 9 0 1 1 2 8')+'リセット</button></div><div class="row"><div id="items"></div><div class="actions"><button id="auto">'+pack+'おまかせ積み</button><button class="primary" id="go">出発する '+icon('M4 12h16m-7-7 7 7-7 7')+'</button></div></div>'
 for(let g of goods){
 let b=document.createElement('button');b.className='item';b.append(g.pic,g.name,document.createElement('small'));$('#items').append(b)
 b.onpointerdown=e=>{moved=false;if(!load.some(a=>a.id===g.id))begin(e,g)}
 b.onclick=e=>{if(!e.detail||!moved)toggle(g);moved=false}
 }
 $('#reset').onclick=()=>{load=[];sync();tone(300)}
 $('#auto').onclick=()=>{load=[];for(let [i,x] of [[0,285],[1,247],[2,187],[5,157],[3,194],[4,251]])put(goods[i],x);tone(700);sync()}
 $('#go').onclick=()=>load.length?drive():note('荷物を1つ以上積んでください')
 sync()
}
function earnings(a){return a.lost?0:a.pay/(a.broken?2:1)}
function hud(){
 $('#weight').innerHTML=pack+(stage?'残りの荷物':'積み込み')+'<span>'+load.filter(a=>!a.lost).length+' / 6</span>個'
 $('#money').innerHTML='<b class="coin">¥</b> 見込報酬 <span>'+cash(load.reduce((s,a)=>s+earnings(a),0))+'</span>'
}
function sync(){
 hud();zone.className=load.length?'empty':'';zone.innerHTML=load.length?'':'＋<small>ここに荷物を積もう</small>'
 document.querySelectorAll('.item').forEach((b,i)=>{let on=load.some(a=>a.id===i);b.classList.toggle('loaded',on);b.lastChild.textContent=on?'✓ 積込済み':goods[i].kg+'kg'})
 draw()
}
function spot(g,x,items=load){
 x=Math.round(Math.max(153,Math.min(319-g.w,x)))
 let y=155
 for(let a of items)if(x<a.x+a.w&&x+g.w>a.x)y=Math.min(y,a.y)
 return {x,y:y-g.h}
}
function put(g,x){
 let p=spot(g,x)
 if(p.y<67)return false
 load.push({...g,...p});return true
}
function remove(g){
 let rest=load.filter(a=>a.id!==g.id).sort((a,b)=>b.y-a.y)
 load=[];for(let a of rest)put(a,a.x)
}
function toggle(g){
 if(load.some(a=>a.id===g.id))remove(g)
 else{
 let best
 for(let x=319-g.w;x>=153;x--){let p=spot(g,x);if(!best||best.y<p.y)best=p}
 if(!put(g,best.x))return note('高さが限界です。積み方を変えてみよう')
 }
 tone();sync()
}
let moved=false
function pos(e){let b=world.getBoundingClientRect();return {x:(e.clientX-b.x)*560/b.width,y:(e.clientY-b.y)*224/b.height}}
function begin(e,g,old=false){
 if(drag||stage||e.button!==0)return
 moved=false;drag={g,old,origin:pos(e),id:e.pointerId,before:load.slice()}
}
world.onpointerdown=e=>{
 if(stage)return
 let {x,y}=pos(e),g=load.find(a=>x>=a.x&&x<a.x+a.w&&y>=a.y&&y<a.y+a.h)
 if(g)begin(e,g,true)
}
window.onpointermove=e=>{
 if(!drag||drag.id!==e.pointerId)return
 let p=pos(e),{g,origin,old}=drag
 if(!moved&&Math.hypot(p.x-origin.x,p.y-origin.y)<3)return
 if(!moved&&old)remove(g)
 moved=true;drag.p=p;drag.target=p.x>=145&&p.x<=328&&p.y>25&&p.y<=178?spot(g,p.x-g.w/2):null
 draw()
}
window.onpointerup=e=>{
 if(!drag||drag.id!==e.pointerId)return
 let {g,target,before}=drag;drag=null
 if(!moved)return
 if(target&&!put(g,target.x)){load=before;note('高さが限界です')}
 tone();sync();setTimeout(()=>moved=false,100)
}
window.onpointercancel=()=>{if(drag){load=drag.before;drag=null;sync()}}
const {Engine,Bodies,Body,Composite,Events}=Matter
let engine,speed,fixed,finish=6600
const bumps=[[850,150,18],[1540,200,30],[2380,135,20],[2690,140,19],[3510,240,36],[4350,155,25],[4700,140,22],[5660,220,38],[6060,146,22]]
function road(x){
 for(let [u,w,h] of bumps)if(x>=u&&x<=u+w)return 202-h*Math.sin(Math.PI*(x-u)/w)**2
 return 202
}
function draw(){
 let s=scrollXGame
 let offset=stage?120:0
 scene(s+offset,road);c.save();c.translate(-offset,0)
 if(!stage){cone(85,201);cone(475,201)}
 if(stage){
 for(let [u] of bumps){
 let x=Math.round(u-s)-170,y=127
 if(x< -15||x>700)continue
 r(x-1,y,3,48,ink)
 for(let j=-14;j<=14;j++){let k=14-Math.abs(j);r(x-k,y+j,k*2+1,1,ink);if(k>1)r(x-k+2,y+j,k*2-3,1,'#ffcf25')}
 r(x-7,y+2,15,2,ink);circle(x,y,3,ink)
 }
 let x=Math.round(finish+363-s)
 if(x<700){r(x,60,4,115,ink);for(let j=0;j<4;j++)for(let i=0;i<6;i++)r(x+i*7,60+j*7,7,7,(i+j)%2?white:ink)}
 }
 let back=road(s+195),front=road(s+363),angle=Math.atan2(front-back,168)
 c.save();c.translate(279,(front+back)/2);c.rotate(angle);c.translate(-279,-202)
 r(156,198,236,5,'#19243f88')
 truck(s/17)
 for(let a of load){
 c.save()
 if(stage){let b=a.body;c.translate(b.position.x,b.position.y);c.rotate(b.angle);c.translate(-a.w/2,-a.h/2)}
 else c.translate(a.x,a.y)
 c.drawImage(a.pic,0,0)
 if(a.broken){r(0,0,a.w,a.h,'#ff33284d');line(7,4,14,11,ink,2);line(14,11,8,12,ink,2);line(8,12,16,21,ink,2)}
 c.restore()
 }
 c.restore();c.restore()
 if(drag?.p){let {p,target,g}=drag
 if(target){c.globalAlpha=.7;r(target.x,target.y,g.w,g.h,target.y<67?'red':'#56ff82');c.globalAlpha=1}
 c.drawImage(g.pic,Math.round(p.x-g.w/2),Math.round(p.y-g.h/2))}
}
function drive(){
 phase(1);tone(330);speed=fixed=0;engine=Engine.create({positionIterations:10,velocityIterations:8})
 engine.gravity.scale=.0013
 const wall={isStatic:true,friction:.7}
 Composite.add(engine.world,[Bodies.rectangle(236,165,166,20,wall),Bodies.rectangle(347,134,56,52,wall)])
 for(let a of load){
 a.body=Bodies.rectangle(a.x+a.w/2,a.y+a.h/2,a.w-.15,a.h-.15,{density:.025*a.kg/a.w/a.h,friction:.55,frictionStatic:1.4,restitution:.06})
 a.body.item=a;Composite.add(engine.world,a.body)
 }
 Events.on(engine,'collisionStart',({pairs})=>{
 for(let {bodyA:A,bodyB:B,collision:{normal:n}} of pairs){
 let v=Math.abs((A.velocity.x-B.velocity.x)*n.x+(A.velocity.y-B.velocity.y)*n.y)
 for(let a of [A.item,B.item])if(a&&!a.broken&&!a.lost&&v>[2.7,2.4,3.6,1.55,3.1,1.95][a.id]){
 a.broken=true;note(a.name+' が破損！  −'+cash(a.pay/2));tone(125,.23);hud()}
 }
 })
 panel.innerHTML='<div class="heading"><span id="meter"></span><small>黄色い標識の先は段差！ 手前で減速しよう</small><button class="link" id="back">最初から</button></div><progress max="'+finish+'" value="0"></progress><div class="controls"><span id="km"></span><small>長押しで操作</small><button id="slow">← ブレーキ</button><button class="primary" id="fast">アクセル →</button></div>'
 $('#back').onclick=start
 for(let id of ['fast','slow']){
 let b=$('#'+id)
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);pedal(id,true)}
 b.onlostpointercapture=b.onpointercancel=b.onpointerup=()=>pedal(id,false)
 }
 hud();meters();draw()
}
function pedal(id,on){if(stage!==1)return;if(id==='fast')gas=on;else brake=on;$('#'+id).classList.toggle('pressed',on)}
function keys(e){if(stage!==1||(modal.open&&e.type==='keydown'))return
 let id=({ArrowRight:'fast',KeyD:'fast',ArrowLeft:'slow',KeyA:'slow'})[e.code]
 if(id){e.preventDefault();pedal(id,e.type==='keydown')}}
window.onkeydown=window.onkeyup=keys
window.onblur=()=>{pedal('fast',false);pedal('slow',false)}
function meters(){
 $('#km').textContent=Math.round(speed*.14)+' km/h'
 $('#meter').textContent=Math.floor(scrollXGame/25)+' / '+finish/25+' m'
 $('progress').value=scrollXGame
}
function tick(){
 let old=speed,dt=1/120
 speed=Math.max(0,Math.min(380,speed+dt*(brake?-285:gas?112:-62)))
 let prev=scrollXGame
 scrollXGame+=speed*dt
 let slope=(road(scrollXGame+363)-road(scrollXGame+195))/168
 engine.gravity.x=slope-((speed-old)/dt)/1750
 for(let [x,w,h] of bumps){
 let trigger=x+w*.45-195
 if(prev<trigger&&scrollXGame>=trigger){
 let force=(speed/380)**1.75*h*.157
 for(let a of load)if(!a.lost){
 let b=a.body,k=1+(155-b.position.y)/95
 Body.setVelocity(b,{x:b.velocity.x-force*k*.21,y:b.velocity.y-force*k})
 Body.setAngularVelocity(b,b.angularVelocity-force*.003*(b.position.x<230?1:-1))
 }
 if(force>1)tone(85,.16)
 }}
 Engine.update(engine,1000*dt)
 for(let a of load){
 let b=a.body
 if(!a.lost&&(b.position.y>176||b.position.x<100||b.position.x>398)){
 a.lost=true;note(a.name+' が落下！');tone(70,.32);hud()
 }
 if(a.lost&&b.position.y>260&&!a.removed){Composite.remove(engine.world,b);a.removed=true}
 }
 if(scrollXGame>=finish){scrollXGame=finish;meters();settle()}
}
function settle(){
 phase(2);tone(660);setTimeout(()=>tone(880,.25),140)
 const total=load.reduce((s,a)=>s+earnings(a),0)
 panel.innerHTML='<div class="heading">配達完了！ <span>受取報酬 '+cash(total)+'</span></div><div class="controls"><button id="details">明細を見る</button><button class="primary" id="again">もう一度</button></div>'
 $('#again').onclick=start
 $('#details').onclick=()=>show('<h2>引っ越し精算書</h2>'+goods.map(g=>{
 let a=load.find(a=>a.id===g.id)
 return '<div class="bill"><span>'+g.name+'</span><span>'+(!a?'未積載':a.lost?'落下':a.broken?'破損（半額）':'無事')+'</span><span>'+cash(a?earnings(a):0)+'</span></div>'
 }).join('')+'<div class="bill total">受取報酬 <span>'+cash(total)+'</span></div><p>損害による減額　−'+cash(load.reduce((s,a)=>s+a.pay,0)-total)+'</p>','もう一度遊ぶ',start)
 $('#details').click()
}
let last=0
function loop(now){
 if(stage===1&&!modal.open){
 fixed+=Math.min((now-last)/1000,.08)
 while(fixed>=1/120&&stage===1){tick();fixed-=1/120}
 if(stage===1)meters()
 draw()
 }
 last=now;requestAnimationFrame(loop)
}
start();requestAnimationFrame(loop)
