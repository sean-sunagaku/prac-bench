const world=document.querySelector('#world'),ctx=world.getContext('2d'),ink='#192b40',white='#fffcf3',steel='#a7bcca',orange='#ff7024'
let c=ctx
function r(x,y,w,h,f){c.fillStyle=f;c.fillRect(Math.round(x),Math.round(y),w,h)}
function box(x,y,w,h,f,b=2,s=ink){r(x,y,w,h,s);r(x+b,y+b,w-2*b,h-2*b,f)}
function line(x,y,X,Y,f,b=1){let n=Math.max(Math.abs(X-x),Math.abs(Y-y),1);for(let i=0;i<=n;i++)r(x+(X-x)*i/n,y+(Y-y)*i/n,b,b,f)}
function circle(x,y,a,f){for(let i=-a;i<=a;i++){let k=Math.round(Math.sqrt(a*a-i*i));r(x-k,y+i,2*k+1,1,f)}}
let seed=19
function rng(n){seed=seed*16807%2147483647;return Math.floor(seed/2147483647*n)}
function layer(w,h,draw){let z=document.createElement('canvas');z.width=w;z.height=h;c=z.getContext('2d');draw();c=ctx;return z}
const sky=layer(560,224,()=>{
for(let i=0;i<27;i++)r(0,i*5,560,5,'hsl('+(197-i*.25)+' 93% '+(67+i*1.1)+'%)')
for(let [x,y,a] of [[-4,66,29],[118,44,12],[207,72,17],[340,34,9],[432,64,24],[544,48,21],[275,19,5]]){
for(let j=0;j<14;j++){let k=rng(a)+3;circle(x+rng(a*4)-a*2,y-k+1,k,'#fffef3')}
r(x-a*3,y,a*6,3,'#fffef3')
for(let j=0;j<18;j++)r(x+rng(a*6)-a*3,y-rng(a*.45)+4,rng(a*2)+3,2,j%3?'#e1f7f7':'#fffef3')
}
for(let j=0;j<3;j++){
let t=0
for(let x=0;x<560;x++){t=.93*t+rng(3)-1;let y=86+j*13+14*Math.sin(x/51+j*.6-3)+4*Math.sin(x/11)+9*Math.cos(x/28)+t
r(x,y,1,68,['#95d6db','#6abcca','#4d9db6'][j])
if(j===2)r(x,y+5+rng(6),1,21,'#599fb2')
}}
r(0,119,560,60,'#40bad6')
for(let i=0;i<180;i++)r(rng(560),119+rng(30),rng(20)+1,1,i%3?'#83e0e7':'#fff')
for(let [x,y] of [[305,40],[314,35],[421,84],[133,62]]){line(x-4,y,x,y+2,'#387693');line(x,y+2,x+4,y-1,'#387693')}
})
function bush(x,y,a){
for(let i=0;i<8;i++){let X=x+rng(a*2)-a,Y=y-rng(a),k=4+rng(a/2)
circle(X,Y,k+1,'#27685b');circle(X,Y-2,k,'#479955');circle(X-1,Y-4,k-2,'#82bc45')
for(let j=0;j<4;j++)r(X-rng(k),Y-rng(k)-3,3,2,'#badb52')}
}
function house(x,y,w,col,roof){
r(x,y,w,82,'#62687a');r(x+2,y,w-4,80,col);r(x+2,y,w-4,6,'#b5ab99')
for(let j=0;j<2;j++){
for(let i=0;i<2;i++){let X=x+7+i*Math.floor(w/2),Y=y+10+j*31
box(X,Y,19,16,'#56748a',2,'#455265');r(X+2,Y+2,15,5,'#85b8c7');r(X+9,Y,1,16,white);r(X-1,Y+16,21,2,'#ac967f')}
r(x-2,y+27+j*31,w+4,4,'#686375')
}
for(let i=0;i<14;i++){r(x-5+i,y-i,w+10-i*2,1,i%3?roof:'#475772')
for(let j=0;j<w+8-i*2;j+=6)r(x-5+i+j,y-i,1,1,'#ffffff55')}
r(x-6,y,w+12,3,'#34475b')
}
function pole(x){
r(x,23,6,154,'#485667');r(x+1,24,2,143,'#929195')
for(let y of [33,48]){r(x-12,y,30,2,'#39475b');for(let i of [-10,12]){r(x+i,y-5,3,5,'#49556a');r(x+i,y-4,3,2,'#d9dacf')}}
r(x-4,55,7,14,'#506279');r(x-3,56,4,10,'#9aaab5')
for(let i=0;i<6;i++)r(x,124+i*4,6,2,'#ffba26')
}
const town=layer(560,190,()=>{
for(let x=0;x<560;x+=12){let y=126+rng(12);r(x,y,13,25,'#d2e2da');r(x,y,14,2,'#7599ad');r(x+3,y+5,5,3,'#88a9ba')}
for(let x=0;x<560;x+=24)bush(x,158,12)
house(67,111,69,'#f5dfb1','#ca6542');house(-50,78,78,'#f8edcf','#c4593c');house(24,90,60,'#fff4d0','#46779b')
house(445,104,65,'#ffe4b8','#427897');house(510,78,78,'#f8edcf','#c4593c')
for(let x of [6,28,72,114,450,500,540])bush(x,151,21)
for(let x of [-71,118,489]){
pole(x)
let length=x===118?371:189
for(let i=0;i<3;i++)for(let j=0;j<length;j++)r(x+j,29+([0,15,24][i])+(i===0?33:45)*Math.sin(j/length*Math.PI),1,1,'#334762')}
r(0,154,560,31,'#58924a')
for(let i=0;i<150;i++)r(rng(560),151+rng(19),rng(9)+1,2,i%2?'#a8cf47':'#86b847')
for(let x=5;x<560;x+=40){r(x,157,6,19,'#688197');r(x,157,4,17,'#e5ebdf');r(x,153,5,5,'#cc732c');r(x+1,154,3,2,'#ffcd57')}
r(0,158,560,9,'#718798');r(0,158,560,6,'#c4d6d8');r(0,158,560,2,white);r(0,163,560,2,white)
for(let x=6;x<560;x+=40)r(x,161,2,2,'#688197')
})
function scene(scroll,road){
c.drawImage(sky,0,0)
for(let x=-Math.round(scroll*.37)%560;x<560;x+=560)c.drawImage(town,x,0)
for(let x=0;x<560;x++){
let u=Math.floor(scroll)+x,y=Math.round(road(u))
r(x,y-24,1,64,'#515a70');r(x,y-25,1,3,'#afbbc0');r(x,y-25,1,1,'#f5edce')
r(x,y-18,1,2,'#f9f3d9');r(x,y+14,1,4,u%80<47?'#fff5d4':'#515a70')
if(u%7===0)r(x,y-12+Math.abs((u*127)%24),3,1,'#ffffff20')
}}
function cone(x,y){
box(x-11,y-4,23,5,orange,1)
for(let i=0;i<23;i++){let w=2+Math.floor(i*.3);r(x-w,y-26+i,w*2+1,1,ink);if(i)r(x-w+1,y-26+i,w*2-1,1,i>6&&i<11||i>15&&i<20?white:'#ff5b24')}
}
function truck(spin){
r(152,163,248,17,ink);r(167,174,57,10,ink)
box(237,169,47,16,'#536073');r(242,173,35,2,'#adb8bc');r(249,170,3,14,ink);r(270,170,3,14,ink)
box(147,155,182,17,white);r(150,166,174,4,steel);r(151,161,166,2,'#d7e3e6')
for(let x of [155,228,307])box(x,166,9,5,steel,1)
box(146,172,10,10,'#fa4430');r(148,174,6,2,'#ffbd41')
box(317,111,11,60,white)
for(let i=0;i<67;i++){
let x=i<3?329-i:324,w=Math.min(403,376+Math.floor(i*.52))
r(x,108+i,w-x,1,ink);if(i>=3)r(x+3,108+i,w-x-6,1,i>55?steel:white)}
r(330,107,44,3,ink);r(328,113,47,2,'#d6e3e4')
for(let i=0;i<31;i++){
let w=373+Math.floor(i*.52);r(333,117+i,w-333,1,ink)
if(i>2&&i<28)r(336,117+i,w-339,1,i<10?'#407397':'#77c8df')}
line(375,120,388,146,white,3);line(377,119,390,144,ink,2)
r(337,138,7,7,'#41526b');line(374,138,381,145,ink,3)
// Cat driver
box(346,128,21,17,white);r(347,125,5,7,ink);r(349,128,3,5,white);r(365,133,5,9,ink);r(364,134,4,6,white)
r(361,133,2,4,ink);r(356,137,4,2,'#f89672');r(366,136,3,2,ink)
box(349,123,16,7,'#217fc7');r(352,122,10,2,ink);r(352,125,9,3,'#32a2ee');r(354,128,16,2,ink);r(346,142,18,3,'#236aaf')
box(368,141,7,5,white,1)
r(327,155,73,5,orange);r(327,161,73,2,'#ffaf38')
r(331,147,1,24,'#617386');r(382,146,1,20,'#617386');r(336,150,9,3,ink)
box(388,137,8,12,'#445269');r(384,147,9,2,ink)
box(390,152,12,10,'#ffcf34');r(392,154,8,3,white)
box(386,169,20,11,steel);r(389,171,14,3,white);box(397,175,9,6,'#ffc329',1)
for(let x of [195,363]){
circle(x,183,19,ink);circle(x,183,15,'#374052');circle(x,183,12,'#151f32');circle(x,183,9,'#ccdae2');circle(x,183,6,'#77869a');circle(x,183,3,'#eef5ef')
for(let j=0;j<4;j++)r(x+6*Math.cos(spin+j*1.57)-1,182+6*Math.sin(spin+j*1.57),2,2,ink)}
}
const goods=[
['冷蔵庫',34,62,80,5000,()=>{
box(0,0,34,62,'#d6e5e9');r(3,2,24,56,'#f6faf6');r(28,2,4,58,steel)
for(let y of [20,48])r(1,y,32,2,ink)
r(5,9,2,9,'#52667a');r(5,24,2,12,'#52667a');r(13,51,9,2,'#536478');r(21,6,4,5,'#70c2e1')
}],
['洗濯機',38,40,60,4000,()=>{
box(0,0,38,40,white);r(32,2,4,36,steel);r(2,9,34,2,ink);box(4,4,9,4,steel,1);r(22,4,8,3,ink);r(16,4,3,3,orange)
circle(18,24,12,ink);circle(18,24,10,steel);circle(18,24,8,ink);circle(18,24,6,'#477997');line(14,24,18,20,'#a7e5fc',2)
}],
['ソファ',60,32,45,3500,()=>{
box(3,0,54,29,'#216454');for(let x of [5,31]){box(x,1,24,19,'#52ae82',1);r(x+2,3,20,2,'#93d796');r(x+10,10,3,2,'#318063')}
box(8,17,44,11,'#459b74');r(10,19,40,3,'#8cd498')
for(let x of [0,48]){box(x,12,12,17,'#48a57b');r(x+2,14,8,3,'#89da9c');r(x+3,29,6,3,ink)}
}],
['テレビ',44,32,15,4500,()=>{
box(0,0,44,27,'#435169');r(3,3,38,20,'#233850');r(5,4,35,17,'#48698b')
for(let x of [16,17,18,22])line(x,4,x-11,20,'#739aba')
r(19,26,6,4,ink);r(12,29,20,3,ink);r(37,24,3,1,'#a3e59c')
}],
['段ボール',30,27,20,1500,()=>{
box(0,0,30,27,'#d89347');r(2,2,22,21,'#f0b763');r(12,2,6,9,'#ffe2a0');r(2,6,26,1,'#b27643')
r(5,15,10,6,'#fff0c5');r(7,17,6,1,'#a16c46');for(let x of [20,24]){r(x,16,2,6,ink);r(x-1,17,4,1,ink)}
}],
['観葉植物',26,36,10,1500,()=>{
r(12,7,3,18,ink)
for(let [x,y,k] of [[7,15,-1],[19,11,1],[6,6,-1],[15,4,1],[19,18,1]]){
line(13,y+5,x,y,ink,2);circle(x,y,4,ink);circle(x,y,3,'#419554');r(x+k*3-1,y-3,3,4,ink);r(x-2,y-2,4,2,'#93cf48')}
box(5,23,16,13,'#c55835');r(7,25,8,8,'#f08249');box(3,21,20,6,'#ff9955')
}]
].map(([name,w,h,kg,pay,draw],id)=>({name,w,h,kg,pay,id,pic:layer(w,h,draw)}))
