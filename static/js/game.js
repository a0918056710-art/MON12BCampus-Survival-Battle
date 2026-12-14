let S=null;
const $=x=>document.getElementById(x);
const id=()=>crypto.randomUUID?crypto.randomUUID():String(Date.now()+Math.random());
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function names(){let n=+$("count").value;$("names").innerHTML="";for(let i=0;i<n;i++){let x=document.createElement("input");x.id="n"+i;x.placeholder="玩家"+(i+1);x.value="玩家"+(i+1);$("names").append(x)}}
$("count").onchange=names;names();

async function call(path,data={}){let r=await fetch("/api/"+path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)}),d=await r.json();if(!r.ok)throw Error(d.error);return d}
function toast(t){$("toast").textContent=t;$("toast").classList.add("show");setTimeout(()=>$("toast").classList.remove("show"),2000)}

$("start").onclick=async()=>{try{let ns=Array.from({length:+$("count").value},(_,i)=>$("n"+i).value.trim()||"玩家"+(i+1));S=await call("start",{players:ns});$("setup").hidden=true;$("game").hidden=false;draw()}catch(e){toast(e.message)}};
$("roll").onclick=()=>act("roll");
$("end").onclick=()=>act("end");

// 送出操作；成功回傳 true，失敗回傳 false
async function act(path,extra={}){try{S=await call(path,{player:S.current,id:id(),...extra});draw();return true}catch(e){toast(e.message);return false}}

$("shop").onclick=()=>openShop();
$("bag").onclick=()=>{let p=S.players[S.current];$("bagitems").innerHTML=p.bag.map((n,i)=>`<p>${i+1}. ${esc(n)}</p>`).join("")||"<p>背包目前是空的</p>";bagdlg.showModal()};
$("restart").onclick=async()=>{if(confirm("確定重新開始？")){await call("restart");S=null;$("game").hidden=true;$("setup").hidden=false;names()}};

function openShop(){
  if(S.phase!=="shop"){toast("請先停在便利商店格");return}
  let p=S.players[S.current];
  $("money").textContent=p.name+" 目前有 "+p.money+" 元（每次停留限購 1 件）";
  $("items").innerHTML="";
  let list=Object.entries(S.items);
  if(!list.length){$("items").innerHTML="<p>目前商品已售完！</p>"}
  list.forEach(([n,v])=>{
    let d=document.createElement("div");
    d.innerHTML=`<b>${esc(n)}</b><p>${v} 元</p><button>購買</button>`;
    let b=d.querySelector("button");
    b.disabled=p.money<v;
    b.onclick=async()=>{if(await act("buy",{item:n}))shopdlg.close()};
    $("items").append(d);
  });
  shopdlg.showModal();
}

/* 棋盤版面：7 欄 × 4 列，外圍共 18 個位置
   17 個格子順時針排列，「起點」佔 2 格寬，剛好繞成完整長方形
   每項為 [列, 欄, 跨欄數]

   [ 起點(2格) ] #2  #3  #4  #5  #6
   #17                          #7
   #16                          #8
   #15 #14 #13 #12 #11 #10      #9
*/
const layout=[
  [1,1,2],[1,3,1],[1,4,1],[1,5,1],[1,6,1],[1,7,1],
  [2,7,1],[3,7,1],
  [4,7,1],[4,6,1],[4,5,1],[4,4,1],[4,3,1],[4,2,1],[4,1,1],
  [3,1,1],[2,1,1]
];

function addBtn(parent,text,fn){let b=document.createElement("button");b.textContent=text;b.onclick=fn;parent.append(b)}

function drawCard(){
  let c=S.card,box=$("card");
  if(!c){box.hidden=true;box.innerHTML="";return}
  box.hidden=false;
  if(S.phase==="card"){
    box.innerHTML=`<b>【校園任務】${esc(c.title)}</b><p>${esc(c.text)}</p><p>請玩家完成挑戰後，由大家確認是否完成：</p><div class="actions"></div>`;
    let a=box.querySelector(".actions");
    addBtn(a,"✅ 完成任務（+1 學分）",()=>act("task",{done:true}));
    addBtn(a,"❌ 未完成",()=>act("task",{done:false}));
  }else if(S.phase==="choice"){
    let p=S.players[S.current];
    box.innerHTML=`<b>【隨機事件】${esc(c.title)}</b><p>${esc(c.text)}</p><p>是否使用背包道具抵銷懲罰？</p><div class="actions"></div>`;
    let a=box.querySelector(".actions");
    p.bag.forEach(n=>addBtn(a,"使用「"+n+"」抵銷",()=>act("event",{item:n})));
    addBtn(a,"接受懲罰",()=>act("event",{item:null}));
  }else{
    box.hidden=true;box.innerHTML="";
  }
}

function draw(){
  let p=S.players[S.current];
  $("round").textContent=`第 ${S.round} / 8 回合`;
  $("who").textContent=p.name;
  $("phase").textContent=({roll:"等待擲骰",end:"等待完成回合",shop:"便利商店",card:"任務挑戰",choice:"事件選擇",finished:"遊戲結束"})[S.phase];
  $("roll").disabled=S.phase!=="roll";
  $("shop").disabled=S.phase!=="shop";
  $("end").disabled=!["end","shop"].includes(S.phase);

  $("board").innerHTML="";
  S.board.forEach((t,i)=>{
    let [r,c,span]=layout[i];
    let d=document.createElement("div");
    d.className="tile "+t.type;
    d.style.gridRow=r;
    d.style.gridColumn=span>1?`${c} / span ${span}`:c;
    let ps=S.players.filter(x=>x.pos===i);
    d.innerHTML=`<em>#${i+1}</em><strong>${t.name}</strong><small>${t.desc}</small><div class="pawns">${ps.map(x=>`<span class="pawn" style="background:${x.color}" title="${esc(x.name)}"></span>`).join("")}</div>`;
    $("board").append(d);
  });

  $("players").innerHTML=S.players.map((x,i)=>`<div class="player ${i===S.current&&S.phase!=="finished"?"active":""}"><b><i class="dot" style="background:${x.color}"></i>${esc(x.name)}</b><div class="stats">💰 ${x.money} 元　🎓 ${x.credits} 學分</div><small>位置：${S.board[x.pos].name} · 背包 ${x.bag.length} 件</small></div>`).join("");

  $("result").textContent=S.last||"擲骰後顯示結果";
  drawCard();
  $("logs").innerHTML=S.logs.slice().reverse().map(x=>"<li>"+esc(x)+"</li>").join("");

  if(S.phase==="finished"){
    $("ranking").hidden=false;
    $("ranks").innerHTML=S.ranking.map((x,i)=>`<div class="rank"><b>${i===0?"🏆 ":""}第 ${i+1} 名｜${esc(x.name)}</b><span>${x.credits} 學分 · ${x.money} 元</span></div>`).join("");
  }else $("ranking").hidden=true;
}

fetch("/api/state").then(r=>r.json()).then(s=>{if(s.started){S=s;$("setup").hidden=true;$("game").hidden=false;draw()}});
