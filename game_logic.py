from uuid import uuid4
from random import randint, choice


class GameError(Exception):
    pass


# 棋盤：17 格，順時針
BOARD = [
    ("起點", "start", "遊戲起點"),
    ("宿舍", "dorm", "領取 50 元"),
    ("圖書館", "study", "獲得 1 學分"),
    ("教室", "study", "獲得 1 學分"),
    ("隨機事件", "event", "抽取事件卡"),
    ("教室", "study", "獲得 1 學分"),
    ("餐廳", "food", "支付 60 元"),
    ("便利商店", "shop", "可以購買道具"),
    ("隨機事件", "event", "抽取事件卡"),
    ("教室", "study", "獲得 1 學分"),
    ("隨機事件", "event", "抽取事件卡"),
    ("圖書館", "study", "獲得 1 學分"),
    ("餐廳", "food", "支付 60 元"),
    ("任務格", "task", "抽取任務卡"),
    ("便利商店", "shop", "可以購買道具"),
    ("隨機事件", "event", "抽取事件卡"),
    ("任務格", "task", "抽取任務卡"),
]

# 商店道具與價格
ITEMS = {
    "行動電源": 60, "便當券": 50, "保溫瓶": 40, "手作材料": 40, "筆記本": 40,
    "悠遊卡": 70, "校園地圖": 20, "電腦保護套": 70, "便利雨傘": 30, "耳機": 60,
    "小點心": 30, "護身小吊飾": 30, "參考書": 80, "螢光筆": 20, "折價券": 40,
    "校園紀念品": 50, "學生證套": 20, "資料夾": 30, "讀書計時器": 50, "幸運餅乾": 30,
}

# 任務卡（格式：名稱-內容）
TASKS = [
    "自我介紹-用15秒介紹自己",
    "情緒辨識-說出一種情緒，並舉出一個可能引發這種情緒的情境",
    "校園求助-說出一個大學裡可以尋求協助的單位",
    "時間管理-說出一個幫助自己準時完成作業或出門的方法",
    "友善邀請-用一句話邀請同學一起吃飯或參加活動",
    "壓力調適-說出一種健康的放鬆方式",
    "合作解方-說出一種讓分組報告更順利的方法",
    "課堂提問-示範提出一個有禮貌、清楚的課堂問題",
    "記憶挑戰-在10秒內說出3種校園中常見的物品",
    "優點發現-說出自己的一項優點或曾經努力完成的一件事",
    "傾聽練習-假設同學因報告而緊張，說一句能表達理解與支持的話",
    "預算規劃-假設午餐預算為100元，說出一種合理的花費安排",
    "讀書策略-說出一種能幫助自己理解或記住課程內容的方法",
    "社交破冰-想出一個適合與新同學聊天的話題",
    "禮貌拒絕-示範一句委婉拒絕邀約、又不傷害對方的說法",
    "團隊鼓勵-對隊友說一句具體、真誠的鼓勵",
    "目標設定-說出一個自己在本週可以完成的小目標",
    "校園安全-說出一項在校園中值得注意的安全事項",
    "資訊查證-說出一種判斷網路資訊是否可信的方法",
    "休息提醒-說出一個在長時間讀書時幫助自己適度休息的方法",
    "同理心-假設同學報告失利，說出他可能有的感受，以及你可以如何回應",
    "問題解決-說出遇到困難時，可以採取的第一個實際行動",
    "簡報技巧-說出一個讓上台報告更清楚或更自然的小技巧",
    "人際界線-說出一個尊重自己與他人界線的做法",
    "健康飲食-說出一項能讓日常飲食更均衡的原則",
    "校園探索-說出圖書館的一項功能或可以提供的服務",
    "學習反思-說出一件你今天可能從課堂或生活中學到的事",
    "衝突溝通-說出一種表達不同意見、同時尊重對方的方式",
    "善意行動-想出一個自己今天就能做到的小小善意行動",
    "勇敢發問-提出一個你對大學生活、學習或校園資源的好奇問題",
]

# 事件卡：名稱 -> (屬性, 數值, 說明)
EVENTS = {
    "早八奇蹟": ("money", 50, "獲得50元！"),
    "雨天突襲": ("money", -30, "忘記帶雨傘，只好買一把，支付30元！"),
    "社團招募": ("credits", 1, "你認識了新朋友，獲得1學分！"),
    "報告救援": ("credits", 2, "組員提供關鍵資料，報告更加完整，獲得2學分！"),
    "忘記帶學生證": ("money", -50, "你需要補辦臨時證件，支付50元！"),
    "圖書館寶藏": ("credits", 1, "找到很有幫助的參考資料，獲得1學分！"),
    "午餐折扣": ("money", 30, "餐廳推出學生優惠，獲得30元！"),
    "作業延期": ("credits", 1, "老師延長作業期限，你更能從容地安排時間，獲得1學分！"),
    "手機沒電": ("money", -40, "你急需充電設備，支付40元！"),
    "老師加分": ("credits", 2, "你在課堂中積極參與，獲得2學分！"),
    "臨時小考": ("credits", -1, "準備不夠充分，扣除1學分！"),
    "二手市集": ("money", 60, "你成功賣出用不到的物品，獲得60元！"),
    "朋友請飲料": ("money", 20, "朋友請你喝飲料，省下開銷，獲得20元！"),
    "影印資料": ("money", -20, "課堂需要影印講義，支付20元！"),
    "社課參與": ("credits", 1, "你積極參與社團活動，獲得1學分！"),
    "搭錯公車": ("money", -40, "不小心搭錯車，多花了交通費，支付40元！"),
    "圖書逾期": ("money", -30, "忘記歸還圖書，支付30元罰款！"),
    "收到獎學金": ("money", 100, "你的努力獲得肯定，領取100獎學金！"),
    "同學分享筆記": ("credits", 1, "同學分享了完整筆記，幫助你理解課程，獲得1學分！"),
    "熬夜補作業": ("credits", -1, "熬夜影響學習狀態，扣除1學分！"),
    "校園市集": ("money", 20, "你買到便宜又實用的文具，獲得20元！"),
    "分組合作順利": ("credits", 2, "組員分工良好、互相配合，獲得2學分！"),
    "忘記繳費": ("money", -50, "因為忘記期限，支付50元手續費！"),
    "參加講座": ("credits", 1, "你參加校園講座並學到新知，獲得1學分！"),
    "臨時打工": ("money", 80, "你完成一份臨時工作，獲得80元！"),
    "運動放鬆": ("credits", 1, "你透過運動調整狀態，恢復活力，獲得1學分！"),
    "電腦當機": ("money", -60, "報告檔案需要修復，支付60元！"),
    "校園導覽志工": ("money", 50, "你協助新生熟悉校園，獲得50元感謝金！"),
    "買錯教材": ("money", -30, "發現買錯教材，只能轉賣處理，損失30元！"),
    "期末順利通過": ("credits", 2, "你的努力獲得成果，獲得2學分！"),
}

# 可以用道具抵銷懲罰的負面事件
NEGATIVE = {
    "雨天突襲", "忘記帶學生證", "手機沒電", "臨時小考", "搭錯公車",
    "圖書逾期", "熬夜補作業", "忘記繳費", "電腦當機", "買錯教材",
}

COLORS = ["#e76f51", "#2a9d8f", "#457b9d", "#9b5de5"]
TOTAL_ROUNDS = 8


class Game:
    def __init__(self, names):
        if not isinstance(names, list) or not 2 <= len(names) <= 4:
            raise GameError("玩家人數必須為 2～4 人")
        self.id = str(uuid4())
        self.players = [
            {
                "name": str(n).strip()[:16] or f"玩家{i + 1}",
                "color": COLORS[i],
                "money": 500,
                "credits": 0,
                "pos": 0,
                "bag": [],
            }
            for i, n in enumerate(names)
        ]
        self.turn = 0
        self.round = 1
        # roll 擲骰 / shop 商店 / card 任務 / choice 事件選擇 / end 可結束 / finished 結束
        self.phase = "roll"
        self.logs = ["遊戲開始！每位玩家初始獲得 500 元。"]
        self.last = ""
        self.card = None
        self.seen = set()
        self.stock = dict(ITEMS)  # 目前商店庫存

    # ---------- 工具 ----------
    def once(self, i):
        if not i:
            raise GameError("缺少操作識別碼")
        if i in self.seen:
            raise GameError("此操作已處理，請勿重複送出")
        self.seen.add(i)

    def check(self, p):
        if p != self.turn:
            raise GameError("目前不是這位玩家的回合")
        if self.phase == "finished":
            raise GameError("遊戲已結束")

    def add(self, player, kind, amount):
        # 金錢與學分最低為 0
        player[kind] = max(0, player[kind] + amount)

    def say(self, msg):
        self.last = msg
        self.logs.append(msg)

    def return_to_shop(self, item):
        # 道具使用後重新上架，並維持原本的商品順序
        self.stock = {n: v for n, v in ITEMS.items() if n in self.stock or n == item}

    # ---------- 擲骰 ----------
    def roll(self, p, i):
        self.check(p)
        if self.phase != "roll":
            raise GameError("目前階段不可擲骰")
        self.once(i)
        x = self.players[p]
        dice = randint(1, 6)
        x["pos"] = (x["pos"] + dice) % len(BOARD)
        name, kind, _ = BOARD[x["pos"]]
        msg = f"{x['name']} 擲出 {dice} 點，抵達{name}。"
        self.phase = "end"

        if kind == "dorm":
            self.add(x, "money", 50)
            msg += " 領取 50 元。"
        elif kind == "study":
            self.add(x, "credits", 1)
            msg += " 用功讀書！獲得 1 學分。" if name == "圖書館" else " 認真聽講！獲得 1 學分。"
        elif kind == "food":
            self.add(x, "money", -60)
            msg += " 去吃個飯吧，支付 60 元。"
        elif kind == "shop":
            self.phase = "shop"
            msg += " 可以購買 1 件道具。"
        elif kind == "task":
            title, text = choice(TASKS).split("-", 1)
            self.card = {"type": "task", "title": title, "text": text}
            self.phase = "card"
            msg += f" 抽到任務「{title}」，請完成挑戰。"
        elif kind == "event":
            ev = choice(list(EVENTS))
            attr, amount, text = EVENTS[ev]
            if ev in NEGATIVE and x["bag"]:
                self.card = {"type": "event", "title": ev, "text": text}
                self.phase = "choice"
                msg += f" 【隨機事件】{ev}：{text} 可以使用背包道具抵銷。"
            else:
                self.add(x, attr, amount)
                msg += f" 【隨機事件】{ev}：{text}"
        else:  # 起點
            msg += " 回到起點，稍作休息。"

        self.say(msg)
        return self.state()

    # ---------- 任務 ----------
    def task(self, p, done, i):
        self.check(p)
        if self.phase != "card" or not self.card:
            raise GameError("目前沒有任務")
        if not isinstance(done, bool):
            raise GameError("請選擇是否完成任務")
        self.once(i)
        x = self.players[p]
        title = self.card["title"]
        if done:
            self.add(x, "credits", 1)
            msg = f"{x['name']} 完成任務「{title}」，獲得 1 學分！"
        else:
            msg = f"{x['name']} 未完成任務「{title}」，沒有獎勵。"
        self.card = None
        self.phase = "end"
        self.say(msg)
        return self.state()

    # ---------- 事件：使用道具抵銷或接受懲罰 ----------
    def event(self, p, item, i):
        self.check(p)
        if self.phase != "choice" or not self.card:
            raise GameError("目前沒有需要選擇的事件")
        x = self.players[p]
        title = self.card["title"]
        attr, amount, text = EVENTS[title]
        if item:
            if item not in x["bag"]:
                raise GameError("背包沒有這項道具")
            self.once(i)
            x["bag"].remove(item)
            self.return_to_shop(item)
            msg = f"{x['name']} 使用「{item}」抵銷了事件「{title}」的懲罰，{item} 已重新上架。"
        else:
            self.once(i)
            self.add(x, attr, amount)
            msg = f"{x['name']} 接受事件「{title}」：{text}"
        self.card = None
        self.phase = "end"
        self.say(msg)
        return self.state()

    # ---------- 購買 ----------
    def buy(self, p, item, i):
        self.check(p)
        if self.phase != "shop":
            raise GameError("只有停在便利商店才能購買")
        if item not in self.stock:
            raise GameError("此道具已售完或不存在")
        x = self.players[p]
        price = self.stock[item]
        if x["money"] < price:
            raise GameError("金錢不足，無法購買")
        self.once(i)
        x["money"] -= price
        x["bag"].append(item)
        del self.stock[item]
        self.phase = "end"  # 每次停留限購 1 件
        self.say(f"{x['name']} 購買「{item}」，支付 {price} 元，已放入背包。")
        return self.state()

    # ---------- 結束回合 ----------
    def end(self, p, i):
        self.check(p)
        if self.phase not in ("end", "shop"):
            raise GameError("請先完成目前操作")
        self.once(i)
        self.card = None
        self.turn += 1
        if self.turn == len(self.players):
            self.turn = 0
            self.round += 1
        if self.round > TOTAL_ROUNDS:
            self.phase = "finished"
            self.logs.append("第 8 回合結束，進入最終結算。")
        else:
            self.phase = "roll"
            self.logs.append(f"輪到 {self.players[self.turn]['name']}。")
        return self.state()

    # ---------- 狀態 ----------
    def state(self):
        rank = []
        if self.phase == "finished":
            rank = sorted(self.players, key=lambda x: (x["credits"], x["money"]), reverse=True)
        return {
            "started": True,
            "round": min(self.round, TOTAL_ROUNDS),
            "current": self.turn,
            "phase": self.phase,
            "players": self.players,
            "board": [{"name": a, "type": b, "desc": c} for a, b, c in BOARD],
            "items": self.stock,
            "last": self.last,
            "card": self.card,
            "logs": self.logs[-30:],
            "ranking": [
                {"name": q["name"], "credits": q["credits"], "money": q["money"]} for q in rank
            ],
        }
