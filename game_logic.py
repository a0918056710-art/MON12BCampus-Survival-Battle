from uuid import uuid4
from random import randint, choice

class GameError(Exception): pass

BOARD=[
("宿舍","dorm","領取 50 元"),("圖書館","study","獲得 1 學分"),
("教室","study","獲得 1 學分"),("隨機事件","event","抽取事件卡"),
("教室","study","獲得 1 學分"),("餐廳","food","支付 60 元"),
("便利商店","shop","可以購買道具"),("隨機事件","event","抽取事件卡"),
("教室","study","獲得 1 學分"),("隨機事件","event","抽取事件卡"),
("圖書館","study","獲得 1 學分"),("餐廳","food","支付 60 元"),
("任務格","task","抽取任務卡"),("便利商店","shop","可以購買道具"),
("隨機事件","event","抽取事件卡"),("任務格","task","抽取任務卡")]
EVENTS="早八奇蹟、圖書館寶藏、臨時小考、搭錯公車、校園市集、運動放鬆、雨天突襲、午餐折扣、二手市集、圖書逾期、分組合作順利、電腦當機、社團招募、作業延期、朋友請飲料、收到獎學金、忘記繳費、校園導覽志工、報告救援、手機沒電、影印資料、同學分享筆記、參加講座、買錯教材、忘記帶學生證、老師加分、社課參與、熬夜補作業、臨時打工、期末順利通過".split("、")
TASKS="自我介紹、壓力調適、傾聽練習、團隊鼓勵、同理心、校園探索、情緒辨識、合作解方、預算規劃、目標設定、問題解決、學習反思、校園求助、課堂提問、讀書策略、校園安全、簡報技巧、衝突溝通、時間管理、記憶挑戰、社交破冰、資訊查證、人際界線、善意行動、友善邀請、優點發現、禮貌拒絕、休息提醒、健康飲食、勇敢發問".split("、")
ITEMS={"行動電源":60,"學生證套":20,"螢光筆":20,"小點心":30,"電腦保護套":70,"筆記本":40,"便當券":50,"資料夾":30,"折價券":40,"護身小吊飾":30,"便利雨傘":30,"悠遊卡":70,"保溫瓶":40,"讀書計時器":50,"校園紀念品":50,"參考書":80,"耳機":60,"校園地圖":20,"手作材料":40,"幸運餅乾":30}
COLORS=["#e76f51","#2a9d8f","#457b9d","#9b5de5"]

class Game:
 def __init__(self,names):
  if not isinstance(names,list) or not 2<=len(names)<=4: raise GameError("玩家人數必須為 2～4 人")
  self.id=str(uuid4()); self.players=[{"name":str(n).strip()[:16] or f"玩家{i+1}","color":COLORS[i],"money":500,"credits":0,"pos":0,"bag":{}} for i,n in enumerate(names)]
  self.turn=0; self.round=1; self.phase="roll"; self.logs=["遊戲開始！每位玩家初始獲得 500 元。"]; self.last=""; self.card=None; self.seen=set()
 def once(self,i):
  if not i: raise GameError("缺少操作識別碼")
  if i in self.seen: raise GameError("此操作已處理，請勿重複送出")
  self.seen.add(i)
 def check(self,p):
  if p!=self.turn: raise GameError("目前不是這位玩家的回合")
  if self.phase=="finished": raise GameError("遊戲已結束")
 def roll(self,p,i):
  self.check(p)
  if self.phase!="roll": raise GameError("目前階段不可擲骰")
  self.once(i); x=self.players[p]; dice=randint(1,6); old=x["pos"]; new=(old+dice)%16; cross=old+dice>=16; x["pos"]=new
  msg=f"{x['name']} 擲出 {dice} 點，抵達 {BOARD[new][0]}。"
  if cross: x["money"]+=100; msg+=" 經過起點，領取 100 元。"
  name,kind,desc=BOARD[new]
  if kind=="dorm": x["money"]+=50; msg+=" 領取 50 元。"
  elif kind=="study": x["credits"]+=1; msg+=" 獲得 1 學分。"
  elif kind=="food":
   x["money"]=max(0,x["money"]-60); msg+=" 支付 60 元（不足時暫以 0 元為下限）。"
  elif kind=="shop": self.phase="shop"; msg+=" 可購買道具。"
  elif kind=="task":
   self.card=("任務卡",choice(TASKS)); self.phase="card"; msg+=f" 抽到「{self.card[1]}」，效果待確認。"
  elif kind=="event":
   self.card=("事件卡",choice(EVENTS)); self.phase="card"; msg+=f" 抽到「{self.card[1]}」，效果待確認。"
  self.last=msg; self.logs.append(msg)
  if self.phase=="roll": self.phase="end"
  return self.state()
 def buy(self,p,item,i):
  self.check(p)
  if self.phase!="shop": raise GameError("只有停在便利商店才能購買")
  self.once(i)
  if item not in ITEMS: raise GameError("找不到此道具")
  x=self.players[p]; price=ITEMS[item]
  if x["money"]<price: raise GameError("金錢不足")
  x["money"]-=price; x["bag"][item]=x["bag"].get(item,0)+1
  self.last=f"購買 {item}，支付 {price} 元。"; self.logs.append(self.last)
  return self.state()
 def end(self,p,i):
  self.check(p)
  if self.phase not in ("end","shop","card"): raise GameError("請先完成目前操作")
  self.once(i)
  if self.card: self.logs.append(f"已確認{self.card[0]}「{self.card[1]}」；因缺少效果資料，本次不套用未確認效果。")
  self.card=None; self.turn+=1
  if self.turn==len(self.players): self.turn=0; self.round+=1
  self.phase="finished" if self.round>8 else "roll"
  if self.phase=="finished": self.logs.append("第 8 回合結束，進入最終結算。")
  else: self.logs.append(f"輪到 {self.players[self.turn]['name']}。")
  return self.state()
 def state(self):
  rank=sorted(self.players,key=lambda x:(x["credits"],x["money"]),reverse=True) if self.phase=="finished" else []
  return {"started":True,"round":min(self.round,8),"current":self.turn,"phase":self.phase,
   "players":self.players,"board":[{"name":a,"type":b,"desc":c} for a,b,c in BOARD],
   "items":ITEMS,"last":self.last,"card":self.card,"logs":self.logs[-30:],
   "ranking":[{"name":p["name"],"credits":p["credits"],"money":p["money"]} for p in rank]}
