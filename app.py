from flask import Flask, jsonify, request, render_template
import random, uuid

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
GAMES = {}

BOARD = [
    {"name":"宿舍", "type":"dorm", "desc":"領取 50 元"},
    {"name":"圖書館", "type":"library", "desc":"獲得 1 學分"},
    {"name":"教室", "type":"classroom", "desc":"獲得 1 學分"},
    {"name":"隨機事件", "type":"event", "desc":"抽取 1 張隨機事件卡"},
    {"name":"教室", "type":"classroom", "desc":"獲得 1 學分"},
    {"name":"餐廳", "type":"restaurant", "desc":"支付 60 元"},
    {"name":"便利商店", "type":"shop", "desc":"購買道具卡"},
    {"name":"隨機事件", "type":"event", "desc":"抽取 1 張隨機事件卡"},
    {"name":"教室", "type":"classroom", "desc":"獲得 1 學分"},
    {"name":"隨機事件", "type":"event", "desc":"抽取 1 張隨機事件卡"},
    {"name":"圖書館", "type":"library", "desc":"獲得 1 學分"},
    {"name":"餐廳", "type":"restaurant", "desc":"支付 60 元"},
    {"name":"任務格", "type":"task", "desc":"抽取 1 張任務卡"},
    {"name":"便利商店", "type":"shop", "desc":"購買道具卡"},
    {"name":"隨機事件", "type":"event", "desc":"抽取 1 張隨機事件卡"},
    {"name":"任務格", "type":"task", "desc":"抽取 1 張任務卡"},
]

TASKS = [
 "自我介紹","壓力調適","傾聽練習","團隊鼓勵","同理心","校園探索",
 "情緒辨識","合作解方","預算規劃","目標設定","問題解決","學習反思",
 "校園求助","課堂提問","讀書策略","校園安全","簡報技巧","衝突溝通",
 "時間管理","記憶挑戰","社交破冰","資訊查證","人際界線","善意行動",
 "友善邀請","優點發現","禮貌拒絕","休息提醒","健康飲食","勇敢發問"
]
EVENTS = [
 "早八奇蹟","圖書館寶藏","臨時小考","搭錯公車","校園市集","運動放鬆",
 "雨天突襲","午餐折扣","二手市集","圖書逾期","分組合作順利","電腦當機",
 "社團招募","作業延期","朋友請飲料","收到獎學金","忘記繳費","校園導覽志工",
 "報告救援","手機沒電","影印資料","同學分享筆記","參加講座","買錯教材",
 "忘記帶學生證","老師加分","社課參與","熬夜補作業","臨時打工","期末順利通過"
]
ITEMS = [
 ("行動電源",60),("學生證套",20),("螢光筆",20),("小點心",30),("電腦保護套",70),
 ("筆記本",40),("便當券",50),("資料夾",30),("折價券",40),("護身小吊飾",30),
 ("便利雨傘",30),("悠遊卡",70),("保溫瓶",40),("讀書計時器",50),("校園紀念品",50),
 ("參考書",80),("耳機",60),("校園地圖",20),("手作材料",40),("幸運餅乾",30)
]
# Card face details are not specified in the report except for the examples noted in README.
# These prototype effects are explicitly labelled as temporary test rules.
EVENT_EFFECTS = {
 "早八奇蹟": ("money",50,"準時抵達教室，獲得 50 元。"),
 "圖書館寶藏": ("credits",1,"找到學習資源，暫定獲得 1 學分。"),
 "臨時小考": ("money",-30,"臨時小考影印與準備支出，暫定支付 30 元。"),
 "搭錯公車": ("money",-50,"交通支出，暫定支付 50 元。"),
 "校園市集": ("money",50,"參與市集，暫定獲得 50 元。"),
 "運動放鬆": ("credits",1,"完成健康活動，暫定獲得 1 學分。"),
 "雨天突襲": ("money",-30,"雨天臨時支出，暫定支付 30 元。"),
 "午餐折扣": ("money",20,"午餐折扣，暫定節省 20 元。"),
 "二手市集": ("money",30,"二手物品交易，暫定獲得 30 元。"),
 "圖書逾期": ("money",-20,"逾期費用，暫定支付 20 元。"),
 "分組合作順利": ("credits",1,"合作順利，暫定獲得 1 學分。"),
 "電腦當機": ("money",-50,"設備處理支出，暫定支付 50 元。"),
 "社團招募": ("credits",1,"參與社團活動，暫定獲得 1 學分。"),
 "作業延期": ("money",20,"暫時減少支出，暫定獲得 20 元。"),
 "朋友請飲料": ("money",30,"省下飲料費，暫定獲得 30 元。"),
 "收到獎學金": ("money",100,"暫定獲得 100 元。"),
 "忘記繳費": ("money",-50,"暫定支付 50 元。"),
 "校園導覽志工": ("credits",1,"完成志工服務，暫定獲得 1 學分。"),
 "報告救援": ("credits",1,"報告順利完成，暫定獲得 1 學分。"),
 "手機沒電": ("money",-30,"暫定支付 30 元處理費；行動電源可抵銷。"),
 "影印資料": ("money",-20,"暫定支付 20 元。"),
 "同學分享筆記": ("credits",1,"獲得學習協助，暫定獲得 1 學分。"),
 "參加講座": ("credits",1,"參與講座，暫定獲得 1 學分。"),
 "買錯教材": ("money",-40,"暫定損失 40 元。"),
 "忘記帶學生證": ("money",-20,"暫定支付 20 元處理費。"),
 "老師加分": ("credits",1,"暫定獲得 1 學分。"),
 "社課參與": ("credits",1,"參與社課，暫定獲得 1 學分。"),
 "熬夜補作業": ("money",-20,"暫定支付 20 元。"),
 "臨時打工": ("money",80,"暫定獲得 80 元。"),
 "期末順利通過": ("credits",2,"暫定獲得 2 學分。"),
}

def clamp_resources(p):
    p['money'] = max(0, int(p['money']))
    p['credits'] = max(0, int(p['credits']))

def public_state(g):
    return {
      'game_id':g['id'],'round':g['round'],'max_rounds':8,'current_player':g['current_player'],
      'players':g['players'],'board':BOARD,'log':g['log'][-12:],'phase':g['phase'],
      'pending':g.get('pending'),'version':g['version'],'winner':g.get('winner'),
      'last_roll':g.get('last_roll')
    }

def get_game():
    gid = request.json.get('game_id') if request.is_json and request.json else request.args.get('game_id')
    g = GAMES.get(gid)
    if not g: return None
    return g

def log(g, msg):
    g['log'].append(msg)

def next_player(g):
    g['current_player'] += 1
    if g['current_player'] >= len(g['players']):
        g['current_player'] = 0
        g['round'] += 1
    if g['round'] > 8:
        g['phase'] = 'finished'
        ranked = sorted(g['players'], key=lambda p:(p['credits'],p['money']), reverse=True)
        g['winner'] = ranked[0]['id']
        log(g, '八回合結束，遊戲結算完成！')
    else:
        g['phase'] = 'ready'
        log(g, f"輪到 {g['players'][g['current_player']]['name']} 行動（第 {g['round']} 回合）。")
    g['version'] += 1

def apply_event(g,p,event):
    kind, amount, desc = EVENT_EFFECTS[event]
    # Action Power is the one item whose sample card describes a specific effect.
    if event == '手機沒電' and p['inventory'].get('行動電源',0) > 0:
        p['inventory']['行動電源'] -= 1
        if p['inventory']['行動電源'] <= 0: del p['inventory']['行動電源']
        desc = '使用行動電源抵銷手機沒電事件，未扣款。'
        log(g, desc)
        return
    if kind == 'money': p['money'] += amount
    else: p['credits'] += amount
    clamp_resources(p)
    log(g, f"事件卡【{event}】：{desc}")

def resolve_tile(g,p):
    tile = BOARD[p['position']]
    typ = tile['type']
    if typ == 'dorm': p['money'] += 50; log(g, f"{p['name']} 抵達宿舍，領取 50 元。")
    elif typ in ('library','classroom'): p['credits'] += 1; log(g, f"{p['name']} 抵達{tile['name']}，獲得 1 學分。")
    elif typ == 'restaurant': p['money'] -= 60; log(g, f"{p['name']} 在餐廳支付 60 元。")
    elif typ == 'task':
        card = random.choice(TASKS)
        # The report's sample task gives +1 credit. Other card effects are unspecified.
        desc = '請用 15 秒介紹自己，可以包含名字、興趣或一個特色。' if card == '自我介紹' else '完成任務後取得卡面獎勵；目前 PDF 未提供此卡完整題目。'
        g['pending'] = {'kind':'task','player_id':p['id'],'card':card,'description':desc, 'provisional': card != '自我介紹'}
        g['phase'] = 'pending'
        log(g, f"抽到任務卡【{card}】。")
    elif typ == 'event':
        card = random.choice(EVENTS)
        apply_event(g,p,card)
    elif typ == 'shop':
        g['pending'] = {'kind':'shop','player_id':p['id'],'items':[{'name':n,'price':v} for n,v in ITEMS]}
        g['phase'] = 'shop'
        log(g, f"{p['name']} 抵達便利商店，可選擇購買道具。")
    clamp_resources(p)

@app.get('/')
def index(): return render_template('index.html')

@app.post('/api/new')
def new_game():
    data=request.get_json(force=True); names=data.get('names',[])
    if not isinstance(names,list) or not 2 <= len(names) <= 4:
        return jsonify(error='玩家人數必須為 2～4 人。'),400
    clean=[]
    for i,n in enumerate(names):
        n=str(n).strip()[:16] or f'玩家{i+1}'
        clean.append({'id':uuid.uuid4().hex[:8],'name':n,'money':500,'credits':0,'position':-1,'inventory':{}})
    gid=uuid.uuid4().hex
    g={'id':gid,'players':clean,'round':1,'current_player':0,'phase':'ready','pending':None,'version':1,'log':[f'遊戲開始！{len(clean)} 位玩家加入，每人起始金錢 500 元、學分 0 分。',f'輪到 {clean[0]["name"]}。'],'last_roll':None,'winner':None}
    GAMES[gid]=g
    return jsonify(public_state(g))

@app.get('/api/state')
def state():
    g=get_game()
    if not g:return jsonify(error='找不到遊戲，請重新開局。'),404
    return jsonify(public_state(g))

@app.post('/api/roll')
def roll():
    g=get_game()
    if not g:return jsonify(error='找不到遊戲。'),404
    if g['phase']!='ready':return jsonify(error='目前不能擲骰，請先完成目前操作。'),409
    data=request.get_json(force=True)
    if data.get('version') != g['version']:return jsonify(error='遊戲狀態已更新，請重新整理。'),409
    p=g['players'][g['current_player']]
    dice=random.randint(1,6); old=p['position']; new=old+dice
    if new >= len(BOARD):
        # The start line is immediately before tile #1; crossing it earns 100.
        p['money'] += 100; log(g, f"{p['name']} 經過起點，領取 100 元（本圈一次）。")
        p['passed_start_this_lap']=False
    p['position']=new % len(BOARD)
    g['last_roll']={'player':p['name'],'dice':dice,'from':old,'to':p['position']}
    log(g,f"{p['name']} 擲出 {dice} 點，移動到【{BOARD[p['position']]['name']}】。")
    resolve_tile(g,p)
    if g['phase']=='ready':g['phase']='turn_done'
    g['version']+=1
    return jsonify(public_state(g))

@app.post('/api/task')
def task_answer():
    g=get_game()
    if not g or g['phase']!='pending' or not g.get('pending') or g['pending']['kind']!='task':return jsonify(error='目前沒有待處理任務。'),409
    d=request.get_json(force=True); p=next(x for x in g['players'] if x['id']==g['pending']['player_id'])
    if d.get('complete'):
        p['credits']+=1
        if g['pending']['card']=='自我介紹': log(g,'任務完成：自我介紹，獲得 1 學分（依報告示例）。')
        else: log(g,f"任務完成：{g['pending']['card']}，暫定獲得 1 學分（測試規則，待確認卡面獎勵）。")
    else: log(g,f"任務未完成：{g['pending']['card']}，未取得獎勵。")
    g['pending']=None; g['phase']='turn_done'; g['version']+=1
    return jsonify(public_state(g))

@app.post('/api/buy')
def buy():
    g=get_game()
    if not g or g['phase']!='shop':return jsonify(error='目前不在商店。'),409
    d=request.get_json(force=True); p=g['players'][g['current_player']]
    item=next((x for x in ITEMS if x[0]==d.get('item')),None)
    if not item:return jsonify(error='找不到這項道具。'),400
    name,price=item
    if p['money']<price:return jsonify(error='金錢不足，無法購買。'),400
    p['money']-=price;p['inventory'][name]=p['inventory'].get(name,0)+1
    log(g,f"{p['name']} 購買【{name}】，花費 {price} 元。")
    g['version']+=1
    return jsonify(public_state(g))

@app.post('/api/end-turn')
def end_turn():
    g=get_game()
    if not g:return jsonify(error='找不到遊戲。'),404
    if g['phase'] not in ('turn_done','shop'):return jsonify(error='請先完成本回合行動。'),409
    g['pending']=None; next_player(g)
    return jsonify(public_state(g))

@app.post('/api/restart')
def restart():
    g=get_game()
    if not g:return jsonify(error='找不到遊戲。'),404
    names=[p['name'] for p in g['players']]
    return jsonify({'restart_names':names})

if __name__ == '__main__':
    app.run(host='127.0.0.1',port=5000,debug=False)
