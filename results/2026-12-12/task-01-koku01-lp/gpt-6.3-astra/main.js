const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const pad = n => String(n).padStart(2,'0');
$('#about > div').append($('.actions').cloneNode(true));
let slide = 0;
all('.controls button').forEach((button,i) => button.onclick = () => {
  slide = (slide + (i ? 1 : 2)) % 3;
  all('.gallery img').forEach((img,n) => img.classList.toggle('show',n===slide));
  $('#page').textContent = pad(slide+1);
});

const dial = $('#dial'), face = $('#clock'), start = $('#start');
const presets = [10,300,900,1500,3000];
const lights = Array.from({length:24},(_,i)=>{
  const led = document.createElement('i');
  const angle = (i+.5)*Math.PI/12;
  led.style.left = (49.4 + 31*Math.sin(angle))+'%';
  led.style.top = (43 - 27.5*Math.cos(angle))+'%';
  $('#lights').append(led);
  return led;
});

let mode = 0, audio, source;
function updateAudio(){
  source?.stop();
  source = null;
  if(!mode || state!=='running' || !window.AudioContext) return;
  audio ??= new AudioContext();
  audio.resume();
  const rate = audio.sampleRate;
  const noise = audio.createBuffer(1,rate*8,rate);
  const samples = noise.getChannelData(0);
  let drop=0,frequency=0,low=0;
  for(let i=0;i<samples.length;i++){
    const white = Math.random()*2-1;
    low += .17*(white-low);
    if(Math.random()<65/rate){
      drop=Math.random()*.16;
      frequency=(600+Math.random()*1900)*2*Math.PI/rate;
    }
    samples[i] = mode===1 ? low*.24+drop*Math.sin(i*frequency) : white*.07;
    drop *= .997;
  }
  source=audio.createBufferSource();
  source.buffer=noise;
  source.loop=true;
  source.connect(audio.destination);
  source.start();
}
all('#sound button').forEach((b,i)=>b.onclick=()=>{
  mode=i;
  all('#sound button').forEach((item,n)=>item.setAttribute('aria-pressed',n===i));
  updateAudio();
});

let duration=1500, remaining=duration*1000, state='idle', deadline, interval;
function renderTime(){
  const seconds=Math.ceil(remaining/1000);
  face.textContent=pad(Math.floor(seconds/60))+':'+pad(seconds%60);
  lights.forEach((led,i)=>led.classList.toggle('lit',i<24*remaining/(duration*1000)));
}
function transition(next){
  clearInterval(interval);
  state=next;
  const active=state==='running'||state==='paused';
  const labels={idle:'スタート',running:'一時停止',paused:'再開',done:'もう一度'};
  $('#status').textContent={idle:'回して、押して、集中する。',running:'集中中',paused:'一時停止中',done:'集中時間が終了しました。'}[state];
  $('#start span').textContent=labels[state];
  $('#start svg').style.display=state==='running'?'none':'';
  face.setAttribute('aria-label','天面を押して'+labels[state]);
  all('#presets button').forEach((b,i)=>{
    b.disabled=active;
    b.setAttribute('aria-pressed',presets[i]===duration);
  });
  all('.adjust button').forEach((b,i)=>b.disabled=active||(i?duration>=3600:duration<=10));
  if(state==='running'){
    deadline=Date.now()+remaining;
    interval=setInterval(tick,100);
  }
  renderTime();
  updateAudio();
}
function tick(){
  remaining=Math.max(0,deadline-Date.now());
  if(!remaining) transition('done');
  else renderTime();
}
function setTime(seconds){
  duration=Math.min(3600,Math.max(10,seconds));
  remaining=duration*1000;
  transition('idle');
}
start.onclick=face.onclick=()=>{
  if(state==='running'){
    tick();
    if(remaining) transition('paused');
  }else{
    if(!remaining) remaining=duration*1000;
    transition('running');
  }
};
$('#reset').onclick=()=>setTime(duration);
all('#presets button').forEach((b,i)=>b.onclick=()=>setTime(presets[i]));
all('.adjust button').forEach((b,i)=>b.onclick=()=>setTime(i?Math.max(60,duration+60-duration%60):duration-60));
let lastAngle, moved;
function angle(e){
  const r=dial.getBoundingClientRect();
  return Math.atan2(e.clientY-r.top-r.height*.43,e.clientX-r.left-r.width*.494);
}
dial.onpointerdown=e=>{
  if(e.target.closest('button')||!e.isPrimary)return;
  dial.setPointerCapture(e.pointerId);
  lastAngle=angle(e);
  moved=false;
};
dial.onpointermove=e=>{
  if(!dial.hasPointerCapture(e.pointerId)||state==='running'||state==='paused')return;
  const delta=angle(e)-lastAngle;
  const steps=Math.trunc(Math.atan2(Math.sin(delta),Math.cos(delta))*18/Math.PI);
  if(steps){
    lastAngle+=steps*Math.PI/18;
    moved=true;
    setTime((Math.floor(duration/60)+steps)*60);
  }
};
dial.onpointerup=e=>{
  if(dial.hasPointerCapture(e.pointerId)&&!moved)start.click();
};
transition('idle');

const form=$('form'), modal=$('dialog');
const yen=n=>'¥'+n.toLocaleString('ja-JP');
function calculate(){
  const {finish,plan,mat}=form.elements;
  const color=['アルマイトシルバー','マットブラック','真鍮リミテッド'][finish.value];
  const extra=finish.value==='2'?3000:0;
  const total=yen(Number(plan.value)+extra+(mat.checked?2400:0));
  $('#preview').src='assets/'+finish.value+'.jpg';
  $('#preview').alt=color;
  $('output').value=total;
  $('#summary').textContent=[
    'KOKU-01　'+color+(extra?'　+'+yen(extra):''),
    (plan.value==='14800'?'先行予約早割':'通常（一般予定価格）')+'　'+yen(Number(plan.value)),
    mat.checked?'専用フェルトデスクマット　+¥2,400':'',
    '合計（税込）　'+total
  ].filter(Boolean).join('\n');
}
form.onchange=calculate;
calculate();
form.onsubmit=e=>{
  e.preventDefault();
  calculate();
  $('#title').textContent='予約内容を確認';
  $('#confirm').hidden=false;
  $('#back').textContent='戻る';
  modal.showModal();
};
$('#back').onclick=()=>modal.close();
$('#confirm').onclick=()=>{
  $('#title').textContent='予約シミュレーション完了';
  $('#confirm').hidden=true;
  $('#back').textContent='閉じる';
  $('#back').focus();
};
