
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Stickville - Island Adventure",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GAME = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* { box-sizing:border-box; }
body {
    margin:0;
    background:#172c36;
    color:white;
    font-family:Verdana,Arial,sans-serif;
    overflow:hidden;
}
#game-wrap {
    max-width:1200px;
    margin:auto;
    padding:10px;
}
#topbar {
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:10px;
    flex-wrap:wrap;
    background:#254957;
    border:3px solid #4e8790;
    border-radius:12px;
    padding:10px 15px;
    margin-bottom:8px;
}
#brand { font-size:22px;font-weight:bold;color:#ffe58a; }
.stat { font-size:13px;color:#e5f5e9; }
#layout {
    display:grid;
    grid-template-columns:minmax(0,1fr) 245px;
    gap:10px;
}
#canvas-wrap {
    position:relative;
    border:4px solid #e6c77a;
    border-radius:9px;
    overflow:hidden;
    background:#75bd70;
}
canvas {
    display:block;
    width:100%;
    height:auto;
    image-rendering:pixelated;
    outline:none;
}
#side {
    background:#254957;
    border:3px solid #4e8790;
    border-radius:10px;
    padding:12px;
    max-height:640px;
    overflow:auto;
}
.panel-title {
    color:#ffe58a;
    font-weight:bold;
    font-size:15px;
    margin:5px 0 8px;
}
#quest-list { font-size:12px;line-height:1.6; }
.quest { padding:7px;background:#345e69;border-radius:7px;margin-bottom:6px; }
.quest.done { opacity:.65;border-left:4px solid #9be5a2; }
#inventory { font-size:12px;line-height:1.7; }
#message {
    min-height:65px;
    background:#254957;
    border:2px solid #4e8790;
    border-radius:9px;
    margin-top:8px;
    padding:10px;
    font-size:13px;
    line-height:1.5;
}
#message strong { color:#ffe58a; }
#controls {
    color:#d5e8e8;
    font-size:11px;
    margin-top:7px;
    text-align:center;
}
#overlay {
    display:none;
    position:fixed;
    inset:0;
    background:#071923dd;
    z-index:10;
    align-items:center;
    justify-content:center;
    padding:15px;
}
#modal {
    width:min(520px,95vw);
    max-height:85vh;
    overflow:auto;
    background:#254957;
    border:4px solid #e6c77a;
    border-radius:14px;
    padding:20px;
}
#modal h2 { color:#ffe58a;margin-top:0; }
#modal button {
    background:#e9c76f;
    border:0;
    border-radius:7px;
    padding:9px 12px;
    margin:5px;
    font-weight:bold;
    cursor:pointer;
    color:#243a40;
}
#modal button:hover { background:#fff0a8; }
#close { float:right; }
.small { color:#c4dddd;font-size:12px;line-height:1.5; }
@media(max-width:760px) {
    #layout { grid-template-columns:1fr; }
    #side { max-height:230px; }
    #brand { font-size:17px; }
}
</style>
</head>
<body>
<div id="game-wrap">
    <div id="topbar">
        <div id="brand">🌴 STICKVILLE ISLAND</div>
        <div class="stat">⭐ <span id="coins">0</span> Star Coins</div>
        <div class="stat">🎁 <span id="reward-count">0</span> Rewards</div>
        <div class="stat">📍 <span id="location">Sunny Village</span></div>
    </div>
    <div id="layout">
        <div>
            <div id="canvas-wrap">
                <canvas id="game" width="960" height="640" tabindex="0"></canvas>
            </div>
            <div id="message">
                <strong>Welcome to Stickville!</strong><br>
                You are the smiley explorer. Walk around, meet people, and help everyone!
                Click the game and use WASD or arrow keys to move. Press E to interact.
            </div>
            <div id="controls">
                MOVE: WASD / ARROW KEYS &nbsp; • &nbsp;
                TALK / PICK UP: E &nbsp; • &nbsp;
                JOURNAL: J &nbsp; • &nbsp;
                INVENTORY: I &nbsp; • &nbsp;
                YOUR HOUSE: H
            </div>
        </div>
        <div id="side">
            <div class="panel-title">📜 YOUR MISSIONS</div>
            <div id="quest-list"></div>
            <hr style="border-color:#527985">
            <div class="panel-title">🎒 YOUR COLLECTION</div>
            <div id="inventory"></div>
            <hr style="border-color:#527985">
            <div class="panel-title">💡 ISLAND TIP</div>
            <div class="small">
                Look for people with a <b>!</b> above their heads.
                Talk to them to discover tasks. Explore behind buildings and trees
                to find secret treasures!
            </div>
        </div>
    </div>
</div>

<div id="overlay">
    <div id="modal">
        <button id="close" onclick="closeModal()">✕ Close</button>
        <div id="modal-content"></div>
    </div>
</div>

<script>
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
ctx.imageSmoothingEnabled = false;

const TILE = 32;
const MAP_W = 76;
const MAP_H = 58;
const VIEW_W = 30;
const VIEW_H = 20;

let player = {x:37,y:29};
let coins = 0;
let keys = {};
let lastTime = 0;
let messageTimer = 0;
let currentMessage = "";
let currentTitle = "";
let modalOpen = false;
let inventory = {
    flowers:0, apples:0, shells:0, wood:0, books:0, feathers:0
};
let accessories = [];
let pets = [];
let decorations = [];
let selectedAccessory = "None";
let petFollowing = false;
let houseOpen = false;
let totalChests = 0;
let openedChests = new Set();
let discovered = new Set();

const quests = [
    {
        id:"mail",
        name:"A Special Delivery",
        giver:"Milo the Mail Carrier",
        objective:"Deliver the letter to Rosie the Gardener.",
        type:"deliver",
        target:"Rosie",
        reward:"Blue Backpack",
        coins:20,
        status:"available"
    },
    {
        id:"flowers",
        name:"Flowers for the Festival",
        giver:"Rosie the Gardener",
        objective:"Collect 5 flowers around Blossom Gardens.",
        type:"gather",
        item:"flowers",
        count:5,
        reward:"Flower Crown",
        coins:30,
        status:"available"
    },
    {
        id:"apples",
        name:"Apple Basket",
        giver:"Pip the Baker",
        objective:"Find 4 apples and bring them to Pip.",
        type:"gather",
        item:"apples",
        count:4,
        reward:"Apple Hat",
        coins:25,
        status:"available"
    },
    {
        id:"shells",
        name:"The Shiny Shell Collection",
        giver:"Finn the Fisher",
        objective:"Collect 6 seashells along Coconut Coast.",
        type:"gather",
        item:"shells",
        count:6,
        reward:"Shell Necklace",
        coins:35,
        status:"available"
    },
    {
        id:"books",
        name:"The Missing Library Books",
        giver:"Luna the Librarian",
        objective:"Find 3 lost books around the island.",
        type:"gather",
        item:"books",
        count:3,
        reward:"Bookworm Glasses",
        coins:40,
        status:"available"
    },
    {
        id:"wood",
        name:"A Cozy New Bench",
        giver:"Oliver the Carpenter",
        objective:"Collect 8 pieces of wood from the forest.",
        type:"gather",
        item:"wood",
        count:8,
        reward:"Tiny Fox Pet",
        coins:45,
        status:"available"
    },
    {
        id:"feathers",
        name:"A Bird's Nest",
        giver:"Wren the Birdwatcher",
        objective:"Find 5 colorful feathers.",
        type:"gather",
        item:"feathers",
        count:5,
        reward:"Rainbow Feather Hat",
        coins:50,
        status:"available"
    },
    {
        id:"delivery2",
        name:"A Mountain Care Package",
        giver:"Nora the Hiker",
        objective:"Bring the care package to Theo at Frosty Mountain.",
        type:"deliver",
        target:"Theo",
        reward:"Cloud Scarf",
        coins:60,
        status:"available"
    }
];

const NPCS = [
    {id:"Milo",name:"Milo the Mail Carrier",x:34,y:28,color:"#e6a14a",quest:"mail",zone:"Sunny Village",line:"Hello! Could you deliver a letter to Rosie? She lives near the flower garden."},
    {id:"Rosie",name:"Rosie the Gardener",x:50,y:13,color:"#e77eaa",quest:"flowers",zone:"Blossom Gardens",line:"I love flowers! Would you help me collect some for our festival?"},
    {id:"Pip",name:"Pip the Baker",x:26,y:32,color:"#c98b54",quest:"apples",zone:"Sunny Village",line:"I'm baking apple pies. Could you find me some apples?"},
    {id:"Finn",name:"Finn the Fisher",x:11,y:43,color:"#6da9e4",quest:"shells",zone:"Coconut Coast",line:"The beach is full of beautiful shells. Can you help me collect some?"},
    {id:"Luna",name:"Luna the Librarian",x:57,y:31,color:"#aa91d9",quest:"books",zone:"Sunny Village",line:"Oh dear! Some library books have wandered off. Can you find them?"},
    {id:"Oliver",name:"Oliver the Carpenter",x:25,y:13,color:"#bd8a58",quest:"wood",zone:"Whispering Woods",line:"I need wood to build a new bench for the village. Can you help?"},
    {id:"Wren",name:"Wren the Birdwatcher",x:64,y:13,color:"#72b7a2",quest:"feathers",zone:"Whispering Woods",line:"The birds have left some lovely feathers behind. Would you collect a few?"},
    {id:"Nora",name:"Nora the Hiker",x:65,y:44,color:"#d58b65",quest:"delivery2",zone:"Frosty Mountain",line:"I packed a care package for Theo. Could you bring it to him?"},
    {id:"Theo",name:"Theo the Mountain Guide",x:68,y:50,color:"#8db6df",quest:null,zone:"Frosty Mountain",line:"Welcome to the mountain! It's beautiful up here."},
    {id:"Mayor",name:"Mayor Sunny",x:39,y:27,color:"#e4bd55",quest:null,zone:"Sunny Village",line:"Welcome to Stickville! Helping people is what makes this island special."},
    {id:"Tilly",name:"Tilly the Turtle",x:8,y:47,color:"#70b97b",quest:null,zone:"Coconut Coast",line:"Take your time exploring. There are secrets everywhere!"},
    {id:"Benny",name:"Benny the Builder",x:45,y:45,color:"#d5a76d",quest:null,zone:"Sunny Village",line:"Your house is waiting for you. Collect decorations and make it yours!"}
];

const items = [];
let itemId = 0;
function addItem(type,x,y,amount=1) {
    items.push({id:"item"+(itemId++),type,x,y,amount,taken:false});
}

// Flower patches
[[47,10],[49,11],[52,12],[54,15],[46,17],[51,19],[56,17],[43,15],
 [39,9],[60,11],[62,16],[44,21],[53,22]].forEach(p=>addItem("flowers",p[0],p[1]));
// Apples
[[22,29],[28,25],[31,34],[19,35],[25,38],[32,22]].forEach(p=>addItem("apples",p[0],p[1]));
// Shells
[[6,43],[9,45],[12,48],[15,44],[18,47],[4,49],[20,43],[14,50]].forEach(p=>addItem("shells",p[0],p[1]));
// Books
[[43,25],[59,35],[32,17],[55,27],[20,30]].forEach(p=>addItem("books",p[0],p[1]));
// Wood
[[20,10],[22,7],[27,8],[30,12],[34,8],[17,15],[29,17],[37,12],[40,8],[33,5]].forEach(p=>addItem("wood",p[0],p[1]));
// Feathers
[[63,9],[66,12],[69,16],[60,7],[71,12],[58,8],[67,19]].forEach(p=>addItem("feathers",p[0],p[1]));

const chests = [
    {id:"chest1",x:7,y:8,reward:"Golden Sunglasses",coins:30},
    {id:"chest2",x:71,y:7,reward:"Star Hair Clip",coins:35},
    {id:"chest3",x:5,y:34,reward:"Rainbow Cape",coins:45},
    {id:"chest4",x:72,y:38,reward:"Tiny Bunny Pet",coins:50},
    {id:"chest5",x:42,y:53,reward:"Golden Crown",coins:75},
    {id:"chest6",x:61,y:23,reward:"Cloud Wings",coins:60},
    {id:"chest7",x:17,y:20,reward:"Flower Wand Decoration",coins:40},
    {id:"chest8",x:72,y:51,reward:"Snowflake Hat",coins:55}
];

const buildings = [
    {x:30,y:24,w:5,h:4,color:"#d58c57",roof:"#a64e49",name:"Post Office"},
    {x:21,y:29,w:4,h:4,color:"#e2bd75",roof:"#ad6851",name:"Bakery"},
    {x:54,y:28,w:5,h:4,color:"#b99bd2",roof:"#795e9c",name:"Library"},
    {x:46,y:8,w:5,h:4,color:"#a9cf85",roof:"#5c965e",name:"Garden House"},
    {x:23,y:9,w:5,h:4,color:"#d8a16d",roof:"#956342",name:"Carpenter Shop"},
    {x:7,y:40,w:4,h:3,color:"#e3c78b",roof:"#8d9ca2",name:"Beach Hut"},
    {x:64,y:47,w:5,h:4,color:"#b7d5e6",roof:"#7199ba",name:"Mountain Lodge"},
    {x:36,y:24,w:5,h:4,color:"#f0d27d",roof:"#b68c48",name:"Town Hall"}
];

function hash(x,y) {
    let n = Math.sin(x*127.1+y*311.7)*43758.5453;
    return n-Math.floor(n);
}
function zoneAt(x,y) {
    if(y>39 && x<25) return "Coconut Coast";
    if(y>43 && x>57) return "Frosty Mountain";
    if(y<22 && x>42) return "Blossom Gardens";
    if(y<19 && x<42) return "Whispering Woods";
    if(x>60 && y<28) return "Whispering Woods";
    return "Sunny Village";
}
function terrain(x,y) {
    if(x<0||y<0||x>=MAP_W||y>=MAP_H) return "water";
    // Water at outer edge
    if(x<2||y<2||x>MAP_W-3||y>MAP_H-3) return "water";
    // Beach and snowy region
    if(y>41 && x<25) return "sand";
    if(y>43 && x>57) return "snow";
    if(y<22 && x>42) return "garden";
    if(y<19 && x<42) return "forest";
    if(x>60 && y<28) return "forest";
    return "grass";
}
function isRoad(x,y) {
    return (y>=26&&y<=29&&x>18&&x<61) ||
           (x>=36&&x<=39&&y>14&&y<43) ||
           (y>=39&&y<=41&&x>5&&x<24) ||
           (x>=62&&x<=64&&y>28&&y<48) ||
           (x>41&&x<58&&y>=20&&y<=22);
}
function inBuilding(x,y) {
    return buildings.some(b=>x>=b.x-.3&&x<b.x+b.w+.3&&y>=b.y-.3&&y<b.y+b.h+.3);
}
function blocked(x,y) {
    const t=terrain(Math.floor(x),Math.floor(y));
    if(t==="water") return true;
    if(inBuilding(x,y)) return true;
    // Tree clusters
    if(t==="forest" && hash(Math.floor(x),Math.floor(y))>.77) return true;
    if(t==="grass" && hash(Math.floor(x),Math.floor(y))>.986) return true;
    return false;
}
function setMessage(title,text) {
    currentTitle=title;
    currentMessage=text;
    document.getElementById("message").innerHTML="<strong>"+title+"</strong><br>"+text;
    messageTimer=5;
}
function activeQuest(id) { return quests.find(q=>q.id===id); }
function progressFor(q) {
    if(q.type==="deliver") return q.delivered?1:0;
    return inventory[q.item]||0;
}
function questDone(q) {
    if(q.type==="deliver") return !!q.delivered;
    return (inventory[q.item]||0)>=q.count;
}
function reward(q) {
    if(q.status==="completed") return;
    q.status="completed";
    coins+=q.coins;
    if(!accessories.includes(q.reward) && q.reward.includes("Pet")) {
        pets.push(q.reward.replace(" Pet",""));
    } else if(!accessories.includes(q.reward)) {
        accessories.push(q.reward);
    }
    updateUI();
    setMessage("🎉 Mission completed!", "Thank you for helping! You received <b>"+q.reward+"</b> and "+q.coins+" Star Coins!");
}
function npcInteract(npc) {
    if(npc.id==="Theo") {
        const q=activeQuest("delivery2");
        if(q.status==="active" && !q.delivered) {
            q.delivered=true;
            setMessage("Care package delivered!", "Theo is delighted! Return to Nora to receive your thank-you gift.");
        } else {
            setMessage(npc.name,npc.line);
        }
        return;
    }
    if(npc.id==="Rosie") {
        const q=activeQuest("mail");
        if(q.status==="active" && !q.delivered) {
            q.delivered=true;
            setMessage("Letter delivered!", "Rosie says: Thank you! Please visit Milo for your reward.");
            return;
        }
    }
    if(npc.id==="Milo") {
        const q=activeQuest("mail");
        if(q.status==="active" && q.delivered) { reward(q);return; }
    }
    if(npc.id==="Nora") {
        const q=activeQuest("delivery2");
        if(q.status==="active" && q.delivered) { reward(q);return; }
    }
    if(!npc.quest) {
        setMessage(npc.name,npc.line);
        return;
    }
    const q=activeQuest(npc.quest);
    if(q.status==="completed") {
        setMessage(npc.name,"Thank you again for your help! You're the best island explorer.");
        return;
    }
    if(q.status==="active") {
        if(questDone(q)) {
            reward(q);
        } else {
            let p=progressFor(q);
            let hint=q.type==="gather" ? "You have collected "+p+" of "+q.count+" so far." : "The delivery is not finished yet.";
            setMessage(npc.name,hint+" "+q.objective);
        }
        return;
    }
    q.status="active";
    setMessage("New mission: "+q.name, npc.line+" <br><b>Task:</b> "+q.objective);
    updateUI();
}
function collectItem(item) {
    if(item.taken) return;
    item.taken=true;
    inventory[item.type]=(inventory[item.type]||0)+item.amount;
    const labels={flowers:"Flower",apples:"Apple",shells:"Seashell",wood:"Wood",books:"Book",feathers:"Feather"};
    setMessage("Collected "+labels[item.type]+"!", "You found a "+labels[item.type].toLowerCase()+". Keep exploring!");
    updateUI();
}
function openChest(chest) {
    if(openedChests.has(chest.id)) {
        setMessage("Treasure Chest","You already found this treasure!");
        return;
    }
    openedChests.add(chest.id);
    coins+=chest.coins;
    if(chest.reward.includes("Pet")) pets.push(chest.reward.replace(" Pet",""));
    else accessories.push(chest.reward);
    setMessage("✨ Secret treasure!", "You found "+chest.reward+" and "+chest.coins+" Star Coins!");
    updateUI();
}
function nearestThing() {
    let best=null,dist=2;
    for(const n of NPCS) {
        const d=Math.hypot(player.x-n.x,player.y-n.y);
        if(d<dist) {best={kind:"npc",obj:n};dist=d;}
    }
    for(const c of chests) {
        if(openedChests.has(c.id)) continue;
        const d=Math.hypot(player.x-c.x,player.y-c.y);
        if(d<dist) {best={kind:"chest",obj:c};dist=d;}
    }
    return best;
}
function interact() {
    const thing=nearestThing();
    if(!thing) {
        setMessage("Nothing nearby","Walk closer to a person or treasure chest to interact.");
        return;
    }
    if(thing.kind==="npc") npcInteract(thing.obj);
    if(thing.kind==="chest") openChest(thing.obj);
}
function updateUI() {
    document.getElementById("coins").textContent=coins;
    document.getElementById("reward-count").textContent=accessories.length+pets.length+decorations.length;
    document.getElementById("location").textContent=zoneAt(Math.floor(player.x),Math.floor(player.y));
    let html="";
    quests.forEach(q=>{
        let status=q.status==="completed"?"✅ Completed":q.status==="active"?"🟡 In progress":"🔒 Not started";
        let prog=q.status==="active"&&q.type==="gather"?" ("+Math.min(inventory[q.item]||0,q.count)+"/"+q.count+")":"";
        html+='<div class="quest '+(q.status==="completed"?"done":"")+'"><b>'+q.name+'</b><br>'+status+prog+'<br><span style="color:#c6e0dc">'+q.objective+'</span></div>';
    });
    document.getElementById("quest-list").innerHTML=html;
    let inv="";
    const names={flowers:"🌸 Flowers",apples:"🍎 Apples",shells:"🐚 Shells",wood:"🪵 Wood",books:"📚 Books",feathers:"🪶 Feathers"};
    Object.keys(inventory).forEach(k=>inv+=names[k]+": "+inventory[k]+"<br>");
    inv+="<br><b>Accessories:</b><br>"+(accessories.length?accessories.join(", "):"None yet");
    inv+="<br><br><b>Pets:</b><br>"+(pets.length?pets.join(", "):"No pets yet");
    inv+="<br><br><b>House decorations:</b><br>"+(decorations.length?decorations.join(", "):"None yet");
    document.getElementById("inventory").innerHTML=inv;
}

function openModal(title,html) {
    modalOpen=true;
    document.getElementById("modal-content").innerHTML="<h2>"+title+"</h2>"+html;
    document.getElementById("overlay").style.display="flex";
}
function closeModal() {
    modalOpen=false;
    document.getElementById("overlay").style.display="none";
    canvas.focus();
}
function journal() {
    let html="<p>Welcome to your island journal! Here are all your missions.</p>";
    quests.forEach(q=>{
        html+="<div class='quest'><b>"+q.name+"</b><br>"+q.objective+"<br>"+(q.status==="completed"?"✅ Completed":q.status==="active"?"🟡 In progress":"Not started")+"</div>";
    });
    html+="<p>Completed missions: "+quests.filter(q=>q.status==="completed").length+" / "+quests.length+"</p>";
    openModal("📜 Island Journal",html);
}
function inventoryModal() {
    let html="<h3>🎩 Accessories</h3><p>"+(accessories.join(" • ")||"You haven't earned any accessories yet.")+"</p>";
    html+="<h3>🐾 Pets</h3><p>"+(pets.join(" • ")||"No pets yet.")+"</p>";
    html+="<h3>🎒 Items</h3><p>"+Object.entries(inventory).map(([k,v])=>k+": "+v).join("<br>")+"</p>";
    html+="<h3>⭐ Star Coins</h3><p>"+coins+"</p>";
    if(accessories.length) {
        html+="<h3>Wear an accessory</h3>";
        html+=accessories.map((a,i)=>'<button onclick="wearAccessory('+i+')">'+a+'</button>').join("");
    }
    if(pets.length) {
        html+="<h3>Pet companion</h3>";
        html+='<button onclick="togglePet()"> '+(petFollowing?"Put pet away":"Bring pet along")+' </button>';
    }
    openModal("🎒 Collection",html);
}
function wearAccessory(i) {
    selectedAccessory=accessories[i];
    closeModal();
    setMessage("New look!","You are now wearing your "+selectedAccessory+"!");
}
function togglePet() {
    petFollowing=!petFollowing;
    closeModal();
    setMessage("Pet companion",petFollowing?"Your pet is following you!":"Your pet is resting at home.");
}
function house() {
    const decorOptions=["Cozy Bed","Blue Sofa","Flower Vase","Bookshelf","Star Lamp","Potted Plant","Rainbow Rug","Shell Picture","Toy Chest","Garden Fountain"];
    let html="<p>Welcome home! Use your Star Coins to decorate your house.</p>";
    html+="<p><b>Your Star Coins:</b> "+coins+"</p>";
    decorOptions.forEach((d,i)=>{
        let price=15+(i*5);
        let owned=decorations.includes(d);
        html+='<div class="quest"><b>'+d+'</b> — '+price+' coins<br>';
        html+=owned?"<span>✅ Already owned</span>":'<button onclick="buyDecor('+i+')">Buy decoration</button>';
        html+="</div>";
    });
    openModal("🏡 Your Cozy Island Home",html);
}
function buyDecor(i) {
    const decorOptions=["Cozy Bed","Blue Sofa","Flower Vase","Bookshelf","Star Lamp","Potted Plant","Rainbow Rug","Shell Picture","Toy Chest","Garden Fountain"];
    const d=decorOptions[i],price=15+(i*5);
    if(decorations.includes(d)) return;
    if(coins<price) {
        alert("You need "+price+" Star Coins. Keep helping islanders!");
        return;
    }
    coins-=price;
    decorations.push(d);
    updateUI();
    house();
}
function drawText(text,x,y,color="#fff",size=12) {
    ctx.font="bold "+size+"px monospace";
    ctx.textAlign="center";
    ctx.lineWidth=3;
    ctx.strokeStyle="#263b37";
    ctx.strokeText(text,x,y);
    ctx.fillStyle=color;
    ctx.fillText(text,x,y);
}
function drawTile(x,y,sx,sy,type) {
    let colors={
        grass:"#76bd70",forest:"#548e59",garden:"#83c879",
        sand:"#e5cf83",snow:"#d9edf0",water:"#4a9cbb"
    };
    ctx.fillStyle=colors[type]||"#76bd70";
    ctx.fillRect(sx,sy,TILE,TILE);
    const h=hash(x,y);
    if(type==="water") {
        ctx.fillStyle="#78c4d4";
        if(h>.5) ctx.fillRect(sx+6,sy+10,12,3);
        if(h>.7) ctx.fillRect(sx+19,sy+23,8,2);
        return;
    }
    if(type==="sand") {
        ctx.fillStyle="#f5e4a3";
        ctx.fillRect(sx+5,sy+7,3,3);
        ctx.fillRect(sx+23,sy+22,2,2);
    } else if(type==="snow") {
        ctx.fillStyle="#f8ffff";
        ctx.fillRect(sx+5,sy+5,3,3);
        ctx.fillRect(sx+22,sy+20,4,2);
    } else {
        ctx.fillStyle=type==="forest"?"#6ca96b":"#93d080";
        if(h>.3) ctx.fillRect(sx+5,sy+7,3,3);
        if(h>.6) ctx.fillRect(sx+23,sy+24,3,3);
    }
    if(isRoad(x,y)) {
        ctx.fillStyle="#d9bc7e";
        ctx.fillRect(sx,sy,TILE,TILE);
        ctx.fillStyle="#e7d29a";
        ctx.fillRect(sx+6,sy+8,3,2);
    }
}
function drawTree(x,y,sx,sy) {
    ctx.fillStyle="#72543b";
    ctx.fillRect(sx+13,sy+17,7,13);
    ctx.fillStyle="#2e7047";
    ctx.fillRect(sx+5,sy+6,23,17);
    ctx.fillStyle="#438c50";
    ctx.fillRect(sx+2,sy+10,27,12);
    ctx.fillStyle="#69a95d";
    ctx.fillRect(sx+8,sy+5,11,7);
}
function drawBuilding(b,cx,cy) {
    const sx=(b.x-cx)*TILE+canvas.width/2;
    const sy=(b.y-cy)*TILE+canvas.height/2;
    ctx.fillStyle="#8b694e";
    ctx.fillRect(sx-2,sy+10,b.w*TILE+4,b.h*TILE-5);
    ctx.fillStyle=b.color;
    ctx.fillRect(sx,sy+7,b.w*TILE,b.h*TILE-7);
    ctx.fillStyle=b.roof;
    ctx.beginPath();
    ctx.moveTo(sx-5,sy+10);
    ctx.lineTo(sx+b.w*TILE/2,sy-14);
    ctx.lineTo(sx+b.w*TILE+5,sy+10);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle="#573c35";
    ctx.fillRect(sx+b.w*TILE/2-8,sy+b.h*TILE-25,16,25);
    ctx.fillStyle="#bce5e6";
    ctx.fillRect(sx+7,sy+18,10,10);
    ctx.fillRect(sx+b.w*TILE-18,sy+18,10,10);
    drawText(b.name,sx+b.w*TILE/2,sy-18,"#fff4c4",10);
}
function drawNPC(n,cx,cy) {
    const sx=(n.x-cx)*TILE+canvas.width/2;
    const sy=(n.y-cy)*TILE+canvas.height/2;
    ctx.fillStyle="#473a37";
    ctx.fillRect(sx-8,sy-3,16,19);
    ctx.fillStyle=n.color;
    ctx.fillRect(sx-8,sy-12,16,14);
    ctx.fillStyle="#f5c99b";
    ctx.fillRect(sx-7,sy-23,14,12);
    ctx.fillStyle="#332b2a";
    ctx.fillRect(sx-4,sy-19,3,3);
    ctx.fillRect(sx+3,sy-19,3,3);
    ctx.fillStyle="#9b594c";
    ctx.fillRect(sx-2,sy-14,5,2);
    drawText(n.name.split(" ")[0],sx,sy-30,"#fff",10);
    if(n.quest) {
        const q=activeQuest(n.quest);
        if(q.status!=="completed") drawText(q.status==="active"?"?":"!",sx,sy-43,"#ffe66d",18);
    }
}
function drawPlayer(cx,cy) {
    const sx=canvas.width/2,sy=canvas.height/2;
    // Tiny shadow
    ctx.fillStyle="#476e48";
    ctx.fillRect(sx-10,sy+9,20,5);
    // Body
    ctx.fillStyle="#f7d95c";
    ctx.beginPath();
    ctx.arc(sx,sy-5,12,0,Math.PI*2);
    ctx.fill();
    ctx.strokeStyle="#9b7b34";
    ctx.lineWidth=2;
    ctx.stroke();
    // Face
    ctx.fillStyle="#302e26";
    ctx.fillRect(sx-5,sy-9,3,3);
    ctx.fillRect(sx+3,sy-9,3,3);
    ctx.strokeStyle="#754a30";
    ctx.lineWidth=1.5;
    ctx.beginPath();
    ctx.arc(sx,sy-4,5,.2,Math.PI-.2);
    ctx.stroke();
    if(selectedAccessory!=="None") {
        ctx.fillStyle="#e76e83";
        ctx.fillRect(sx-11,sy-19,22,5);
        ctx.fillRect(sx-7,sy-25,14,7);
    }
    if(petFollowing) {
        ctx.fillStyle="#d68b55";
        ctx.fillRect(sx-24,sy+1,9,9);
        ctx.fillStyle="#fff";
        ctx.fillRect(sx-22,sy+3,2,2);
    }
}
function drawItem(item,cx,cy) {
    if(item.taken) return;
    const sx=(item.x-cx)*TILE+canvas.width/2;
    const sy=(item.y-cy)*TILE+canvas.height/2;
    const styles={
        flowers:["#ef85c0","🌸"],apples:["#e64e4e","🍎"],
        shells:["#f1d6a1","🐚"],wood:["#a87847","🪵"],
        books:["#b58cdb","📚"],feathers:["#8dd6e0","🪶"]
    };
    ctx.fillStyle=styles[item.type][0];
    ctx.fillRect(sx-6,sy-6,12,12);
    ctx.font="15px serif";
    ctx.textAlign="center";
    ctx.fillText(styles[item.type][1],sx,sy+5);
}
function drawChest(c,cx,cy) {
    if(openedChests.has(c.id)) return;
    const sx=(c.x-cx)*TILE+canvas.width/2;
    const sy=(c.y-cy)*TILE+canvas.height/2;
    ctx.fillStyle="#9a5d31";
    ctx.fillRect(sx-11,sy-7,22,14);
    ctx.fillStyle="#e8b94f";
    ctx.fillRect(sx-11,sy-7,22,4);
    ctx.fillRect(sx-2,sy-4,4,9);
    drawText("✦",sx,sy-14,"#fff17c",12);
}
function render() {
    const cx=Math.max(VIEW_W/2,Math.min(MAP_W-VIEW_W/2,player.x));
    const cy=Math.max(VIEW_H/2,Math.min(MAP_H-VIEW_H/2,player.y));
    const startX=Math.floor(cx-VIEW_W/2)-1;
    const startY=Math.floor(cy-VIEW_H/2)-1;
    for(let y=startY;y<startY+VIEW_H+3;y++) {
        for(let x=startX;x<startX+VIEW_W+3;x++) {
            const sx=(x-cx)*TILE+canvas.width/2;
            const sy=(y-cy)*TILE+canvas.height/2;
            drawTile(x,y,sx,sy,terrain(x,y));
            const t=terrain(x,y);
            if(t==="forest" && hash(x,y)>.77) drawTree(x,y,sx,sy);
            if(t==="grass" && hash(x,y)>.986) drawTree(x,y,sx,sy);
        }
    }
    buildings.forEach(b=>drawBuilding(b,cx,cy));
    items.forEach(i=>drawItem(i,cx,cy));
    chests.forEach(c=>drawChest(c,cx,cy));
    NPCS.forEach(n=>drawNPC(n,cx,cy));
    drawPlayer(cx,cy);
    // Interaction prompt
    const thing=nearestThing();
    if(thing) {
        ctx.fillStyle="#1c3437dd";
        ctx.fillRect(350,canvas.height-47,260,34);
        drawText("Press E to "+(thing.kind==="npc"?"talk":"open treasure"),480,canvas.height-25,"#fff3a0",13);
    }
    // Zone label
    ctx.fillStyle="#1b353dcc";
    ctx.fillRect(12,12,205,31);
    drawText(zoneAt(Math.floor(player.x),Math.floor(player.y)),114,33,"#fff2c2",13);
    // Mini map
    const mx=canvas.width-140,my=12,ms=125;
    ctx.fillStyle="#19383d";
    ctx.fillRect(mx-4,my-4,ms+8,ms+8);
    for(let y=0;y<MAP_H;y++) for(let x=0;x<MAP_W;x++) {
        let t=terrain(x,y);
        let c=t==="water"?"#398da8":t==="sand"?"#d9c27b":t==="snow"?"#e8f2f2":t==="forest"?"#39784d":t==="garden"?"#76b66b":"#72ae69";
        ctx.fillStyle=c;
        ctx.fillRect(mx+x/MAP_W*ms,my+y/MAP_H*ms,2,2);
    }
    ctx.fillStyle="#ffef70";
    ctx.fillRect(mx+player.x/MAP_W*ms-2,my+player.y/MAP_H*ms-2,5,5);
}
function update(dt) {
    if(modalOpen) return;
    let dx=0,dy=0;
    if(keys["ArrowLeft"]||keys["a"]||keys["A"]) dx--;
    if(keys["ArrowRight"]||keys["d"]||keys["D"]) dx++;
    if(keys["ArrowUp"]||keys["w"]||keys["W"]) dy--;
    if(keys["ArrowDown"]||keys["s"]||keys["S"]) dy++;
    if(dx||dy) {
        const len=Math.hypot(dx,dy);
        dx=dx/len*4.1*dt;
        dy=dy/len*4.1*dt;
        if(!blocked(player.x+dx,player.y)) player.x+=dx;
        if(!blocked(player.x,player.y+dy)) player.y+=dy;
    }
    // Automatic pickup when close
    items.forEach(item=>{
        if(!item.taken && Math.hypot(player.x-item.x,player.y-item.y)<.65) collectItem(item);
    });
    if(messageTimer>0) messageTimer-=dt;
}
function loop(time) {
    let dt=Math.min((time-lastTime)/1000,.05)||0;
    lastTime=time;
    update(dt);
    render();
    requestAnimationFrame(loop);
}
window.addEventListener("keydown",e=>{
    const k=e.key;
    if(["ArrowUp","ArrowDown","ArrowLeft","ArrowRight"," "].includes(k)) e.preventDefault();
    keys[k]=true;
    if(e.repeat) return;
    if(k==="e"||k==="E") { if(!modalOpen) interact(); }
    if(k==="j"||k==="J") journal();
    if(k==="i"||k==="I") inventoryModal();
    if(k==="h"||k==="H") house();
    if(k==="Escape"&&modalOpen) closeModal();
});
window.addEventListener("keyup",e=>{keys[e.key]=false;});
window.addEventListener("blur",()=>{keys={};});
canvas.addEventListener("click",()=>canvas.focus());

// Starting hints
updateUI();
setMessage("Welcome, Island Explorer!","Your adventure begins in Sunny Village. Find Milo the Mail Carrier and press E to talk. There are 8 missions and 8 hidden treasure chests to discover!");
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(GAME, height=850, scrolling=False)
