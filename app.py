
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Stickville Island Adventure",
    page_icon="😊",
    layout="wide"
)

st.title("😊 Stickville Island Adventure")
st.caption("Explore the island • Help your neighbors • Collect accessories • Make friends")

GAME = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    background: #142d3b;
    color: white;
    font-family: Arial, sans-serif;
    overflow: hidden;
}
#wrap {
    width: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
}
#top {
    width: min(100%, 1000px);
    display: flex;
    justify-content: space-between;
    gap: 8px;
    padding: 8px;
    flex-wrap: wrap;
    background: #203f50;
    border-radius: 10px 10px 0 0;
    font-size: 14px;
}
#game {
    width: min(100%, 1000px);
    height: min(70vh, 650px);
    min-height: 390px;
    display: block;
    background: #70bd75;
    border: 3px solid #31566a;
    outline: none;
    image-rendering: pixelated;
}
#help {
    width: min(100%, 1000px);
    padding: 8px;
    background: #203f50;
    font-size: 13px;
    line-height: 1.7;
    border-radius: 0 0 10px 10px;
}
#message {
    position: absolute;
    left: 50%;
    top: 18%;
    transform: translateX(-50%);
    background: rgba(20,35,48,.94);
    border: 2px solid #ffe38a;
    border-radius: 12px;
    padding: 12px 20px;
    width: min(90%, 500px);
    text-align: center;
    display: none;
    z-index: 5;
    box-shadow: 0 5px 20px #0008;
}
#message button {
    margin: 5px;
    border: 0;
    border-radius: 8px;
    padding: 8px 14px;
    background: #ffdf78;
    color: #283b45;
    font-weight: bold;
    cursor: pointer;
}
</style>
</head>
<body>
<div id="wrap">
  <div id="top">
    <span>😊 <b>STICKVILLE</b></span>
    <span id="coins">🪙 0 coins</span>
    <span id="quests">📜 0 quests completed</span>
    <span id="region">📍 Stickville City</span>
  </div>
  <canvas id="game" tabindex="0" width="1000" height="650"></canvas>
  <div id="help">
    <b>Controls:</b>
    WASD / Arrow keys = Move &nbsp; | &nbsp; E = Talk / Interact
    &nbsp; | &nbsp; M = Map &nbsp; | &nbsp; J = Journal
    &nbsp; | &nbsp; I = Inventory &nbsp; | &nbsp; H = Home
    <br>
    <span id="status">Explore Stickville and find someone who needs help!</span>
  </div>
</div>
<div id="message"></div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const W = 1000, H = 650;
const TILE = 48;
const WORLD_W = 64, WORLD_H = 48;

let player = {x: 12*TILE, y: 15*TILE, speed: 3.1};
let keys = {};
let coins = 0;
let completed = new Set();
let inventory = ["Happy Smile"];
let pets = [];
let collected = new Set();
let decorations = [];
let activeQuest = null;
let overlay = "";
let messageTimer = 0;
let lastTime = 0;
let facing = "down";

const quests = [
 ["Milo","Deliver 3 letters","📬","Red Mail Cap",35],
 ["Rosie","Collect 4 flowers","🌷","Flower Crown",30],
 ["Pip","Find 3 apples","🍎","Chef Hat",35],
 ["Finn","Collect 4 seashells","🐚","Cool Sunglasses",40],
 ["Luna","Find 3 lost books","📚","Purple Glasses",35],
 ["Oliver","Collect 4 pieces of wood","🪵","Builder Hat",40],
 ["Wren","Find 3 feathers","🪶","Feather Clip",35],
 ["Nora","Find 3 butterflies","🦋","Pink Bow",45],
 ["Theo","Deliver a mountain package","🎁","Winter Beanie",50],
 ["Mayor Sunny","Find 5 golden stars","⭐","Golden Crown",100],
 ["Tilly","Find 3 turtle shells","🐢","Leaf Backpack",45],
 ["Benny","Help repair the playground","🛝","Orange Helmet",50],
 ["Chef Coco","Find 3 carrots","🥕","Chef Scarf",35],
 ["Professor Dot","Find 3 crystals","💎","Star Glasses",60],
 ["Bella","Find 3 music notes","🎵","Rainbow Headphones",55],
 ["Captain Blue","Find 4 sea stars","🌟","Sailor Hat",50],
 ["Grandma Maple","Find 3 mushrooms","🍄","Maple Leaf Hat",45],
 ["Leo","Find 4 toy blocks","🧸","Bear Backpack",45],
 ["Ivy","Find 3 green leaves","🍃","Nature Crown",45],
 ["Toby","Find 3 shiny stones","🪨","Explorer Hat",45]
];

const npcData = [
 ["Milo","📬","red",8,14,"mail"],
 ["Rosie","🌷","pink",13,10,"flower"],
 ["Pip","👨‍🍳","orange",18,17,"chef"],
 ["Finn","😎","blue",24,9,"sunglasses"],
 ["Luna","🤓","purple",29,16,"glasses"],
 ["Oliver","🤠","brown",35,11,"cowboy"],
 ["Wren","🐦","teal",43,10,"feather"],
 ["Nora","🎀","pink",48,16,"bow"],
 ["Theo","🥶","cyan",55,8,"beanie"],
 ["Mayor Sunny","👑","gold",17,23,"crown"],
 ["Tilly","🐢","green",23,29,"leaf"],
 ["Benny","👷","orange",30,24,"helmet"],
 ["Chef Coco","🍳","orange",10,27,"chef"],
 ["Professor Dot","🧪","purple",38,28,"glasses"],
 ["Bella","🎧","pink",45,25,"headphones"],
 ["Captain Blue","⚓","blue",53,30,"sailor"],
 ["Grandma Maple","🍁","brown",8,36,"leaf"],
 ["Leo","🧸","yellow",19,38,"bear"],
 ["Ivy","🌿","green",34,39,"flower"],
 ["Toby","🧭","teal",48,39,"explorer"]
];

const npcs = npcData.map((n,i)=>({
 name:n[0], emoji:n[1], color:n[2], x:n[3]*TILE,
 y:n[4]*TILE, accessory:n[5], quest:i
}));

const regions = [
 {name:"Stickville City",x:5,y:5,w:23,h:17,color:"#9edb91"},
 {name:"Whispering Forest",x:3,y:25,w:19,h:18,color:"#67b879"},
 {name:"Sunny Beach",x:39,y:5,w:21,h:15,color:"#e9d58a"},
 {name:"Snowcap Mountain",x:43,y:23,w:18,h:19,color:"#d4e7ef"},
 {name:"Flower Gardens",x:24,y:31,w:16,h:12,color:"#a5dc91"}
];

const buildings = [
 {x:6,y:6,w:4,h:3,name:"Town Hall",color:"#e5ad66",roof:"#c65e50",emoji:"🏛️"},
 {x:12,y:6,w:3,h:3,name:"Bakery",color:"#f4c28b",roof:"#df805e",emoji:"🥐"},
 {x:17,y:6,w:3,h:3,name:"Clothing Shop",color:"#e8a6bd",roof:"#a65e9d",emoji:"👕"},
 {x:22,y:6,w:4,h:3,name:"Library",color:"#d7b58c",roof:"#7b6ca6",emoji:"📚"},
 {x:6,y:12,w:3,h:3,name:"Café",color:"#eac9a1",roof:"#9c6654",emoji:"☕"},
 {x:12,y:12,w:4,h:3,name:"Apartment",color:"#b9c9ed",roof:"#6c83bd",emoji:"🏢"},
 {x:19,y:12,w:3,h:3,name:"Pet Shop",color:"#d7b5e7",roof:"#9a74bd",emoji:"🐾"},
 {x:23,y:12,w:4,h:3,name:"School",color:"#f2d78d",roof:"#c38d47",emoji:"🏫"},
 {x:42,y:6,w:4,h:3,name:"Beach Restaurant",color:"#f4bd80",roof:"#dc765e",emoji:"🍕"},
 {x:49,y:7,w:4,h:3,name:"Beach House",color:"#f1d2a4",roof:"#b56f5e",emoji:"🏠"},
 {x:52,y:29,w:4,h:3,name:"Mountain Lodge",color:"#c8dce5",roof:"#718da4",emoji:"🏔️"},
 {x:6,y:31,w:4,h:3,name:"Forest Cabin",color:"#c7a57b",roof:"#806047",emoji:"🏡"},
 {x:29,y:34,w:4,h:3,name:"Greenhouse",color:"#b9e2c7",roof:"#68a98b",emoji:"🌱"}
];

const items = [];
function addItems(type, count, region, emoji) {
  for(let i=0;i<count;i++){
    let x,y;
    if(region==="city"){x=7+Math.random()*20;y=17+Math.random()*5;}
    if(region==="forest"){x=4+Math.random()*16;y=26+Math.random()*15;}
    if(region==="beach"){x=40+Math.random()*19;y=9+Math.random()*10;}
    if(region==="snow"){x=44+Math.random()*16;y=24+Math.random()*16;}
    if(region==="garden"){x=25+Math.random()*14;y=32+Math.random()*10;}
    items.push({id:type+"-"+i,type,x:x*TILE,y:y*TILE,emoji,found:false});
  }
}
addItems("letter",8,"city","✉️");
addItems("flower",12,"garden","🌷");
addItems("apple",10,"forest","🍎");
addItems("shell",12,"beach","🐚");
addItems("book",8,"city","📕");
addItems("wood",10,"forest","🪵");
addItems("feather",8,"forest","🪶");
addItems("butterfly",8,"garden","🦋");
addItems("star",8,"snow","⭐");
addItems("carrot",8,"garden","🥕");
addItems("crystal",8,"snow","💎");
addItems("music",8,"city","🎵");
addItems("seastar",8,"beach","🌟");
addItems("mushroom",8,"forest","🍄");
addItems("toy",8,"city","🧸");
addItems("leaf",8,"forest","🍃");
addItems("stone",8,"snow","🪨");
addItems("turtle",5,"beach","🐢");

const chests = [
 [10,20,"Rainbow Cape"],[25,21,"Star Backpack"],
 [5,42,"Golden Shoes"],[58,18,"Ocean Crown"],
 [58,40,"Snowflake Wings"],[28,29,"Pet Bunny"],
 [38,43,"Pet Fox"],[47,34,"Pet Turtle"],
 [15,30,"Rainbow Umbrella"],[32,19,"Sparkle Glasses"]
].map((c,i)=>({id:i,x:c[0]*TILE,y:c[1]*TILE,reward:c[2],open:false}));

const trees=[];
for(let i=0;i<125;i++){
 let x,y;
 do{x=2+Math.random()*60;y=2+Math.random()*44;}
 while(buildings.some(b=>x>b.x-1&&x<b.x+b.w+1&&y>b.y-1&&y<b.y+b.h+1)
 || (x>5&&x<28&&y>5&&y<23));
 trees.push({x:x*TILE,y:y*TILE,size:0.8+Math.random()*0.5});
}

function showMessage(html) {
 const el=document.getElementById("message");
 el.innerHTML=html;
 el.style.display="block";
 messageTimer=500;
}
function closeMessage(){document.getElementById("message").style.display="none";messageTimer=0;}
function updateHUD(){
 document.getElementById("coins").textContent="🪙 "+coins+" coins";
 document.getElementById("quests").textContent="📜 "+completed.size+" quests completed";
}
function regionName(){
 let x=player.x/TILE,y=player.y/TILE;
 for(const r of regions) if(x>=r.x&&x<r.x+r.w&&y>=r.y&&y<r.y+r.h)return r.name;
 return "Island Wilderness";
}
function dist(a,b){return Math.hypot(a.x-b.x,a.y-b.y);}
function collides(x,y){
 if(x<20||y<20||x>WORLD_W*TILE-20||y>WORLD_H*TILE-20)return true;
 for(const b of buildings){
   if(x>b.x*TILE-18&&x<(b.x+b.w)*TILE+18&&
      y>b.y*TILE-8&&y<(b.y+b.h)*TILE+15)return true;
 }
 for(const t of trees){
   if(Math.hypot(x-t.x,y-t.y)<24*t.size)return true;
 }
 return false;
}
function drawGround(camX,camY){
 for(let y=Math.floor(camY/TILE)-1;y<(camY+H)/TILE+2;y++){
  for(let x=Math.floor(camX/TILE)-1;x<(camX+W)/TILE+2;x++){
   if(x<0||y<0||x>=WORLD_W||y>=WORLD_H)continue;
   let color="#88c97c";
   if(x>38&&y<21)color="#e8d38b";
   if(x>42&&y>22)color="#d6e8ee";
   if(x<22&&y>24)color="#70bd78";
   if(x>23&&x<41&&y>30)color="#a1d78c";
   if((x*13+y*7)%11===0)color=shade(color,-6);
   ctx.fillStyle=color;
   ctx.fillRect(x*TILE-camX,y*TILE-camY,TILE,TILE);
   ctx.fillStyle="rgba(255,255,255,.10)";
   ctx.fillRect(x*TILE-camX+3,y*TILE-camY+3,TILE-6,2);
   ctx.fillStyle="rgba(45,90,65,.10)";
   ctx.fillRect(x*TILE-camX,y*TILE-camY+TILE-3,TILE,3);
  }
 }
}
function shade(hex,amt){
 let n=parseInt(hex.slice(1),16),r=Math.max(0,Math.min(255,(n>>16)+amt));
 let g=Math.max(0,Math.min(255,((n>>8)&255)+amt));
 let b=Math.max(0,Math.min(255,(n&255)+amt));
 return "#"+(1<<24|r<<16|g<<8|b).toString(16).slice(1);
}
function drawPath(x1,y1,x2,y2,camX,camY){
 ctx.strokeStyle="#e5c99b";ctx.lineWidth=24;ctx.lineCap="round";
 ctx.beginPath();ctx.moveTo(x1*TILE-camX,y1*TILE-camY);
 ctx.lineTo(x2*TILE-camX,y2*TILE-camY);ctx.stroke();
 ctx.strokeStyle="#f4dfb7";ctx.lineWidth=17;ctx.stroke();
}
function drawBuilding(b,camX,camY){
 let x=b.x*TILE-camX,y=b.y*TILE-camY,w=b.w*TILE,h=b.h*TILE;
 ctx.fillStyle="rgba(25,45,40,.22)";
 ctx.fillRect(x+10,y+h+9,w,h*.18);
 ctx.fillStyle="#8b7664";
 ctx.fillRect(x+5,y+14,w,h);
 ctx.fillStyle=b.color;
 ctx.fillRect(x,y,w,h);
 ctx.fillStyle=shade(b.color,-18);
 ctx.fillRect(x+w-12,y+10,12,h);
 ctx.fillStyle=b.roof;
 ctx.beginPath();ctx.moveTo(x-10,y+13);ctx.lineTo(x+w/2,y-30);
 ctx.lineTo(x+w+10,y+13);ctx.closePath();ctx.fill();
 ctx.fillStyle=shade(b.roof,-20);
 ctx.beginPath();ctx.moveTo(x+w/2,y-30);ctx.lineTo(x+w+10,y+13);
 ctx.lineTo(x+w,y+13);ctx.lineTo(x+w/2,y-17);ctx.closePath();ctx.fill();
 ctx.fillStyle="#f8e5ae";
 ctx.fillRect(x+w*.18,y+30,18,23);
 ctx.fillRect(x+w*.67,y+30,18,23);
 ctx.fillStyle="#745343";
 ctx.fillRect(x+w*.43,y+h-34,30,34);
 ctx.font="24px Arial";ctx.textAlign="center";
 ctx.fillText(b.emoji,x+w/2,y+5);
 ctx.font="bold 12px Arial";ctx.fillStyle="#253b3d";
 ctx.fillText(b.name,x+w/2,y+h+19);
}
function drawTree(t,camX,camY){
 let x=t.x-camX,y=t.y-camY,s=t.size;
 ctx.fillStyle="rgba(30,60,40,.22)";
 ctx.beginPath();ctx.ellipse(x+4,y+13,22*s,9*s,0,0,Math.PI*2);ctx.fill();
 ctx.fillStyle="#815b3d";ctx.fillRect(x-6*s,y-5*s,12*s,30*s);
 ctx.fillStyle="#3e925b";
 ctx.beginPath();ctx.arc(x,y-17*s,25*s,0,Math.PI*2);ctx.fill();
 ctx.fillStyle="#58ae68";
 ctx.beginPath();ctx.arc(x-9*s,y-25*s,16*s,0,Math.PI*2);ctx.fill();
 ctx.fillStyle="#77c879";
 ctx.beginPath();ctx.arc(x+7*s,y-31*s,12*s,0,Math.PI*2);ctx.fill();
}
function drawFace(x,y,scale,color,accessory,name,playerFace=false){
 let r=17*scale;
 ctx.fillStyle="rgba(20,40,40,.25)";
 ctx.beginPath();ctx.ellipse(x+2,y+r+5,r*1.1,r*.43,0,0,Math.PI*2);ctx.fill();
 ctx.fillStyle=color;
 ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle="#7b684e";ctx.lineWidth=2;ctx.stroke();
 ctx.fillStyle="#fff";
 ctx.beginPath();ctx.arc(x-r*.35,y-r*.16,4*scale,0,Math.PI*2);ctx.fill();
 ctx.beginPath();ctx.arc(x+r*.35,y-r*.16,4*scale,0,Math.PI*2);ctx.fill();
 ctx.fillStyle="#263640";
 ctx.beginPath();ctx.arc(x-r*.32,y-r*.13,2*scale,0,Math.PI*2);ctx.fill();
 ctx.beginPath();ctx.arc(x+r*.32,y-r*.13,2*scale,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle="#573c32";ctx.lineWidth=2*scale;
 ctx.beginPath();ctx.arc(x,y+1*scale,7*scale,.15,Math.PI-.15);ctx.stroke();
 ctx.fillStyle="#ef9c94";
 ctx.beginPath();ctx.arc(x-r*.62,y+4*scale,3*scale,0,Math.PI*2);ctx.fill();
 ctx.beginPath();ctx.arc(x+r*.62,y+4*scale,3*scale,0,Math.PI*2);ctx.fill();
 // accessories
 if(accessory==="mail"||accessory==="beanie"||accessory==="crown"||
 accessory==="cowboy"||accessory==="helmet"||accessory==="sailor"||
 accessory==="explorer"||accessory==="chef"){
   ctx.fillStyle=accessory==="mail"?"#e34e4e":
   accessory==="beanie"?"#398fc2":
   accessory==="crown"?"#f4c642":
   accessory==="cowboy"?"#9a653b":
   accessory==="helmet"?"#ef9a32":
   accessory==="sailor"?"#4276b8":
   accessory==="explorer"?"#9b794b":"#fff";
   ctx.beginPath();
   ctx.ellipse(x,y-r*.76,r*.92,r*.35,0,Math.PI,Math.PI*2);ctx.fill();
   ctx.fillRect(x-r*.75,y-r*.78,r*1.5,r*.23);
   if(accessory==="crown"){
     ctx.fillStyle="#ffef9a";
     for(let i=-1;i<=1;i++){
       ctx.beginPath();ctx.moveTo(x+i*8,y-r*1.05);
       ctx.lineTo(x+i*8-4,y-r*1.45);ctx.lineTo(x+i*8+4,y-r*1.45);ctx.fill();
     }
   }
 }
 if(accessory==="flower"||accessory==="bow"||accessory==="leaf"){
   for(let i=0;i<3;i++){
     let a=-2.6+i*.55;
     ctx.fillStyle=accessory==="flower"?"#ff8ab7":accessory==="bow"?"#f35c9a":"#55a96b";
     ctx.beginPath();ctx.arc(x+Math.cos(a)*r*.8,y+Math.sin(a)*r*.8,5*scale,0,Math.PI*2);ctx.fill();
   }
 }
 if(accessory==="sunglasses"||accessory==="glasses"){
   ctx.strokeStyle=accessory==="sunglasses"?"#172a34":"#8156bb";
   ctx.lineWidth=3*scale;
   ctx.fillStyle=accessory==="sunglasses"?"#243c4a":"rgba(255,255,255,.15)";
   ctx.fillRect(x-r*.72,y-r*.28,r*.62,r*.42);
   ctx.fillRect(x+r*.1,y-r*.28,r*.62,r*.42);
   ctx.beginPath();ctx.moveTo(x-r*.1,y-r*.08);ctx.lineTo(x+r*.1,y-r*.08);ctx.stroke();
 }
 if(accessory==="headphones"){
   ctx.strokeStyle="#8c4cbb";ctx.lineWidth=4*scale;
   ctx.beginPath();ctx.arc(x,y-r*.1,r*1.08,Math.PI,Math.PI*2);ctx.stroke();
   ctx.fillStyle="#d78df1";ctx.fillRect(x-r*1.08,y-2,r*.3,r*.7);
   ctx.fillRect(x+r*.78,y-2,r*.3,r*.7);
 }
 if(accessory==="feather"){
   ctx.strokeStyle="#4b9b80";ctx.lineWidth=4;
   ctx.beginPath();ctx.moveTo(x+9,y-r);ctx.lineTo(x+19,y-r*1.7);ctx.stroke();
 }
 if(accessory==="bear"){
   ctx.fillStyle="#9b694a";
   ctx.beginPath();ctx.arc(x-r*.7,y-r*.8,6*scale,0,Math.PI*2);ctx.fill();
   ctx.beginPath();ctx.arc(x+r*.7,y-r*.8,6*scale,0,Math.PI*2);ctx.fill();
 }
 if(name){
   ctx.font="bold 12px Arial";ctx.textAlign="center";
   ctx.fillStyle="#243c38";ctx.fillText(name,x,y+r+17);
 }
}
function drawNPC(n,camX,camY){
 drawFace(n.x-camX,n.y-camY,1,"#ffd85d",n.accessory,n.name);
}
function drawPlayer(camX,camY){
 let accessory="none";
 const mapping={
 "Red Mail Cap":"mail","Flower Crown":"flower","Chef Hat":"chef",
 "Cool Sunglasses":"sunglasses","Purple Glasses":"glasses",
 "Builder Hat":"cowboy","Feather Clip":"feather","Pink Bow":"bow",
 "Winter Beanie":"beanie","Golden Crown":"crown","Orange Helmet":"helmet",
 "Leaf Backpack":"leaf","Rainbow Headphones":"headphones",
 "Sailor Hat":"sailor","Explorer Hat":"explorer"
 };
 for(let item of inventory.slice(1)){
  if(mapping[item]){accessory=mapping[item];break;}
 }
 drawFace(player.x-camX,player.y-camY,1.15,"#ffe05b",accessory,"YOU");
}
function drawItem(it,camX,camY){
 if(it.found)return;
 ctx.font="25px Arial";ctx.textAlign="center";
 ctx.fillText(it.emoji,it.x-camX,it.y-camY+7);
}
function drawChest(c,camX,camY){
 if(c.open)return;
 let x=c.x-camX,y=c.y-camY;
 ctx.fillStyle="#8c4b25";ctx.fillRect(x-13,y-5,26,18);
 ctx.fillStyle="#d99739";ctx.fillRect(x-13,y-12,26,10);
 ctx.fillStyle="#ffdf7b";ctx.fillRect(x-2,y-6,4,12);
 ctx.font="14px Arial";ctx.fillText("✨",x,y-20);
}
function drawMap(){
 ctx.fillStyle="rgba(13,28,40,.91)";ctx.fillRect(0,0,W,H);
 ctx.fillStyle="#fff";ctx.font="bold 30px Arial";ctx.textAlign="center";
 ctx.fillText("🗺️ STICKVILLE ISLAND MAP",W/2,45);
 let sx=12,sy=85,scale=14;
 for(let r of regions){
  ctx.fillStyle=r.color;
  ctx.fillRect(sx+r.x*scale,sy+r.y*scale,r.w*scale,r.h*scale);
  ctx.strokeStyle="#fff";ctx.lineWidth=2;
  ctx.strokeRect(sx+r.x*scale,sy+r.y*scale,r.w*scale,r.h*scale);
  ctx.fillStyle="#233c48";ctx.font="bold 12px Arial";
  ctx.fillText(r.name,sx+(r.x+r.w/2)*scale,sy+(r.y+r.h/2)*scale);
 }
 for(let b of buildings){
  ctx.fillStyle="#a85d52";
  ctx.fillRect(sx+b.x*scale,sy+b.y*scale,b.w*scale,b.h*scale);
 }
 ctx.fillStyle="#ffed64";
 ctx.beginPath();ctx.arc(sx+player.x/TILE*scale,sy+player.y/TILE*scale,7,0,Math.PI*2);ctx.fill();
 ctx.fillStyle="white";ctx.font="16px Arial";
 ctx.fillText("⭐ YOU ARE HERE",W/2,575);
 ctx.fillText("Press M to close the map",W/2,610);
}
function drawJournal(){
 ctx.fillStyle="rgba(13,28,40,.94)";ctx.fillRect(0,0,W,H);
 ctx.fillStyle="#fff";ctx.textAlign="center";ctx.font="bold 28px Arial";
 ctx.fillText("📜 ADVENTURE JOURNAL",W/2,45);
 ctx.textAlign="left";ctx.font="17px Arial";
 let y=95;
 quests.forEach((q,i)=>{
  let done=completed.has(i);
  ctx.fillStyle=done?"#a6e7a2":"#fff";
  ctx.fillText((done?"✅ ":"⬜ ")+q[0]+": "+q[1]+(done?" — Completed":" — Reward: "+q[3]),70,y);
  y+=25;
  if(y>590)return;
 });
 ctx.textAlign="center";ctx.fillStyle="#fff";
 ctx.fillText("Press J to close",W/2,625);
}
function drawInventory(){
 ctx.fillStyle="rgba(13,28,40,.94)";ctx.fillRect(0,0,W,H);
 ctx.fillStyle="#fff";ctx.textAlign="center";ctx.font="bold 28px Arial";
 ctx.fillText("🎒 YOUR INVENTORY",W/2,45);
 ctx.font="18px Arial";ctx.textAlign="left";
 let y=100;
 ctx.fillText("Accessories:",100,y);y+=30;
 inventory.forEach((item,i)=>{
  ctx.fillText("✨ "+item+(i===0?" (Your smile!)":"  — collected"),120,y);y+=27;
 });
 y+=20;ctx.fillText("Pets:",100,y);y+=30;
 ctx.fillText(pets.length?pets.join("  "):"No pets yet — find a secret treasure chest!",120,y);
 ctx.textAlign="center";ctx.fillText("Press I to close",W/2,625);
}
function drawHome(){
 ctx.fillStyle="rgba(13,28,40,.94)";ctx.fillRect(0,0,W,H);
 ctx.fillStyle="#fff";ctx.textAlign="center";ctx.font="bold 28px Arial";
 ctx.fillText("🏡 YOUR STICKVILLE HOME",W/2,50);
 ctx.font="20px Arial";
 ctx.fillText("A cozy place to decorate and show off your treasures!",W/2,105);
 ctx.font="55px Arial";ctx.fillText("🏠",W/2,210);
 ctx.font="20px Arial";ctx.fillText("Furniture and decorations",W/2,280);
 ctx.font="18px Arial";
 ctx.fillText("Coins: "+coins,W/2,325);
 ctx.fillText("Press H to leave your home",W/2,590);
 ctx.fillText("Press E near a decoration to buy one for 20 coins",W/2,550);
 decorations.forEach((d,i)=>ctx.fillText(d,350+(i%3)*110,390+Math.floor(i/3)*45));
}
function draw(){
 let camX=Math.max(0,Math.min(WORLD_W*TILE-W,player.x-W/2));
 let camY=Math.max(0,Math.min(WORLD_H*TILE-H,player.y-H/2));
 ctx.clearRect(0,0,W,H);
 drawGround(camX,camY);
 drawPath(9,17,24,17,camX,camY);
 drawPath(20,17,20,27,camX,camY);
 drawPath(20,27,35,27,camX,camY);
 drawPath(35,27,48,17,camX,camY);
 drawPath(35,27,34,38,camX,camY);
 drawPath(48,17,52,30,camX,camY);
 for(const t of trees)drawTree(t,camX,camY);
 for(const b of buildings)drawBuilding(b,camX,camY);
 for(const it of items)drawItem(it,camX,camY);
 for(const c of chests)drawChest(c,camX,camY);
 for(const n of npcs)drawNPC(n,camX,camY);
 drawPlayer(camX,camY);
 if(overlay==="map")drawMap();
 if(overlay==="journal")drawJournal();
 if(overlay==="inventory")drawInventory();
 if(overlay==="home")drawHome();
}
function nearbyNPC(){
 let best=null,bd=65;
 for(const n of npcs){let d=dist(player,n);if(d<bd){best=n;bd=d;}}
 return best;
}
function nearbyChest(){
 return chests.find(c=>!c.open&&dist(player,c)<55);
}
function nearbyItem(){
 return items.find(it=>!it.found&&dist(player,it)<32);
}
function interact(){
 if(overlay==="home"){
  if(coins>=20){
   coins-=20;
   const choices=["🛋️ Cozy Sofa","🌵 Little Cactus","🖼️ Wall Art","🪴 Flower Pot","🛏️ Comfy Bed","⭐ Star Lamp"];
   decorations.push(choices[decorations.length%choices.length]);
   showMessage("🏡 You decorated your home!<br>"+decorations[decorations.length-1]);
   updateHUD();
  }else showMessage("You need 20 coins to buy a decoration.");
  return;
 }
 const chest=nearbyChest();
 if(chest){
  chest.open=true;
  inventory.push(chest.reward);
  if(chest.reward.startsWith("Pet")){
   pets.push(chest.reward==="Pet Bunny"?"🐰 Bunny":chest.reward==="Pet Fox"?"🦊 Fox":"🐢 Turtle");
  }
  coins+=25;updateHUD();
  showMessage("🎁 You found a secret treasure!<br><b>"+chest.reward+"</b><br>+25 coins!");
  return;
 }
 const n=nearbyNPC();
 if(n){
  const q=quests[n.quest];
  if(completed.has(n.quest)){
   showMessage("😊 "+n.name+": Thank you again for helping me! You're a great friend!");
   return;
  }
  activeQuest=n.quest;
  const count=q[1].match(/\d+/);
  let needed=count?Number(count[0]):1;
  const found=items.filter(it=>it.type===q[2] && it.found).length;
  const itemType={
   "📬":"letter","🌷":"flower","🍎":"apple","🐚":"shell","📚":"book",
   "🪵":"wood","🪶":"feather","🦋":"butterfly","⭐":"star","🥕":"carrot",
   "💎":"crystal","🎵":"music","🌟":"seastar","🍄":"mushroom","🧸":"toy",
   "🍃":"leaf","🪨":"stone","🐢":"turtle"
  }[q[2]];
  let current=items.filter(it=>it.type===itemType&&it.found).length;
  if(n.quest===8) {
   let done=completed.has(0);
   if(!done){showMessage("Theo: Please help Milo deliver the mail first!");return;}
   completed.add(8);inventory.push(q[3]);coins+=q[4];updateHUD();
   showMessage("Theo: You made it! Here's a winter gift!<br>🎁 "+q[3]+"<br>+"+q[4]+" coins!");
   return;
  }
  if(current>=needed){
   completed.add(n.quest);
   inventory.push(q[3]);
   coins+=q[4];
   updateHUD();
   showMessage("🎉 "+n.name+": You did it! Thank you so much!<br>🎁 You received <b>"+q[3]+"</b>!<br>🪙 +"+q[4]+" coins!");
  }else{
   showMessage("<b>"+n.name+"</b>: "+q[1]+"!<br>Find "+needed+" "+q[2]+" items.<br>You've found "+current+" / "+needed+".<br><br>Come back when you have them!");
  }
  return;
 }
 const it=nearbyItem();
 if(it){
  it.found=true;coins+=2;updateHUD();
  showMessage("✨ You collected "+it.emoji+"!<br>+2 coins");
  return;
 }
 showMessage("😊 Nothing nearby to interact with. Explore and find someone who needs help!");
}
function toggleOverlay(which){
 overlay=overlay===which?"":which;
}
function keyDown(e){
 const k=e.key.toLowerCase();
 if(["arrowup","arrowdown","arrowleft","arrowright"," "].includes(k))e.preventDefault();
 if(k==="m"){toggleOverlay("map");return;}
 if(k==="j"){toggleOverlay("journal");return;}
 if(k==="i"){toggleOverlay("inventory");return;}
 if(k==="h"){toggleOverlay("home");return;}
 if(k==="escape"){overlay="";closeMessage();return;}
 if(k==="e"){if(messageTimer>0){closeMessage();return;}interact();return;}
 keys[k]=true;
}
function keyUp(e){keys[e.key.toLowerCase()]=false;}
document.addEventListener("keydown", keyDown, true);
document.addEventListener("keyup", keyUp, true);

canvas.addEventListener("pointerdown", () => {
    canvas.focus();
});

canvas.setAttribute("tabindex", "0");
canvas.style.outline = "none";

window.addEventListener("blur", () => {
    keys = {};
});

function update(dt){
 if(messageTimer>0){messageTimer-=dt;if(messageTimer<=0)closeMessage();}
 if(overlay)return;
 let dx=0,dy=0;
 if(keys["arrowleft"]||keys["a"])dx--;
 if(keys["arrowright"]||keys["d"])dx++;
 if(keys["arrowup"]||keys["w"])dy--;
 if(keys["arrowdown"]||keys["s"])dy++;
 if(dx||dy){
  let mag=Math.hypot(dx,dy);dx/=mag;dy/=mag;
  if(dx)facing=dx>0?"right":"left";
  else facing=dy>0?"down":"up";
  let nx=player.x+dx*player.speed*dt/16;
  let ny=player.y+dy*player.speed*dt/16;
  if(!collides(nx,player.y))player.x=nx;
  if(!collides(player.x,ny))player.y=ny;
 }
 document.getElementById("region").textContent="📍 "+regionName();
 let item=nearbyItem(),npc=nearbyNPC(),chest=nearbyChest();
 let status="Explore Stickville and find someone who needs help!";
 if(chest)status="✨ Press E to open a treasure chest!";
 else if(npc)status="😊 Press E to talk to "+npc.name+"!";
 else if(item)status="✨ Press E to collect "+item.emoji+"!";
 document.getElementById("status").textContent=status;
}
function loop(t){
 let dt=Math.min(40,t-lastTime||16);lastTime=t;
 update(dt);draw();requestAnimationFrame(loop);
}
updateHUD();
canvas.focus();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(GAME, height=790, scrolling=False)
