let S=null;const $=x=>document.getElementById(x), colors=["#e76f51","#2a9d8f","#457b9d","#9b5de5"], id=()=>crypto.randomUUID?crypto.randomUUID():String(Date.now()+Math.random());
function names(){let n=+$("count").value;$("names").innerHTML="";for(let i=0;i<n;i++){let x=document.createElement("input");x.id="n"+i;x.placeholder="玩家"+(i+1);x.value="玩家"+(i+1);$("names").append(x)}}$("count").onchange=names;names();
async function call(path,data={}){let r=await fetch("/api/"+path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)}),d=await r.json();if(!r.ok)throw Error(d.error);return d}
function toast(t){$("toast").textContent=t;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2000)}
$("start").onclick=async()=>{try{let ns=Array.from({length:+$("count").value},(_,i)=>$("n"+i).value.trim()||"玩家"+(i+1));S=await call("start",{players:ns});$("setup").hidden=true;$("game").hidden=false;draw()}catch(e){toast(e.message)}};
$("roll").onclick=async()=>act("roll");$("end").onclick=async()=>act("end");
async function act(path,extra={}){try{S=await call(path,{player:S.current,id:id(),...extra});draw()}catch(e){toast(e.message)}}
$("shop").onclick=()=>openShop();$("bag").onclick=()=>{let p=S.players[S.current];$("bagitems").innerHTML=Object.entries(p.bag).map(([n,q])=>`<p>${n}：${q}</p>`).join("")||"<p>背包目前是空的</p>";bagdlg.showModal()};
$("restart").onclick=async()=>{if(confirm("確定重新開始？")){await call("restart");S=null;$("game").hidden=true;$("setup").hidden=false;names()}};
function openShop(){if(S.phase!=="shop"){toast("請先停在便利商店格");return}let p=S.players[S.current];$("money").textContent=p.name+" 目前有 "+p.money+" 元";$("items").innerHTML="";Object.entries(S.items).forEach(([n,v])=>{let d=document.createElement("div");d.innerHTML=`<b>${n}</b><p>${v} 元</p><button>購買</button>`;d.querySelector("button").onclick=()=>act("buy",{item:n}).then(()=>openShop());$("items").append(d)});shopdlg.showModal()}

/* 棋盤：6 欄 × 4 列，外圍剛好 16 格，順時針繞一圈
   座標編號 = 列 * COLS + 欄（從 0 開始）
    0  1  2  3  4  5
   16  .  .  .  .  6      （16 代表第 #16 格，實際座標見下方 coords）
   15  .  .  .  .  7
   14 13 12 11 10  9
*/
const COLS=6;
const coords=[0,1,2,3,4,5,11,17,23,22,21,20,19,18,12,6];

function draw(){let p=S.players[S.current];$("round").textContent=`第 ${S.round} / 8 回合`;$("who").textContent=p.name;$("phase").textContent=({roll:"等待擲骰",end:"等待完成回合",shop:"便利商店",card:"卡片效果待確認",finished:"遊戲結束"})[S.phase];$("roll").disabled=S.phase!=="roll";$("shop").disabled=S.phase!=="shop";$("end").disabled=!["end","shop","card"].includes(S.phase);$("board").innerHTML="";S.board.forEach((t,i)=>{let d=document.createElement("div");d.className="tile "+t.type;d.style.gridColumn=coords[i]%COLS+1;d.style.gridRow=Math.floor(coords[i]/COLS)+1;let ps=S.players.filter(x=>x.pos===i);d.innerHTML=`<em>#${i+1}</em><strong>${t.name}</strong><small>${t.desc}</small><div class="pawns">${ps.map(x=>`<span class="pawn" style="background:${x.color}" title="${x.name}"></span>`).join("")}</div>`;$("board").append(d)});$("players").innerHTML=S.players.map((x,i)=>`<div class="player ${i===S.current&&S.phase!=="finished"?"active":""}"><b><i class="dot" style="background:${x.color}"></i>${x.name}</b><div class="stats">💰 ${x.money} 元　🎓 ${x.credits} 學分</div><small>位置：${S.board[x.pos].name} · 背包 ${Object.values(x.bag).reduce((a,b)=>a+b,0)} 件</small></div>`).join("");$("result").textContent=S.last||"擲骰後顯示結果";$("card").hidden=!S.card;if(S.card)$("card").textContent=`${S.card[0]}「${S.card[1]}」：原始資料沒有完整效果，暫不自行編造數值。請按「完成回合」繼續。`;$("logs").innerHTML=S.logs.slice().reverse().map(x=>"<li>"+x+"</li>").join("");if(S.phase==="finished"){$("ranking").hidden=false;$("ranks").innerHTML=S.ranking.map((x,i)=>`<div class="rank"><b>${i===0?"🏆 ":""}第 ${i+1} 名｜${x.name}</b><span>${x.credits} 學分 · ${x.money} 元</span></div>`).join("")}else $("ranking").hidden=true}
fetch("/api/state").then(r=>r.json()).then(s=>{if(s.started){S=s;$("setup").hidden=true;$("game").hidden=false;draw()}});
