# 校園生存大作戰 V1.0

## 啟動（Windows）
1. 安裝 Python 3.10+
2. 在此資料夾開啟 PowerShell
3. 執行：
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
4. Chrome 開啟 http://127.0.0.1:5000

## 專案結構

- `app.py` 是 Flask 啟動入口，`game_logic.py` 存放遊戲規則。
- `templates/` 存放網頁模板，`static/css/` 和 `static/js/` 分別存放樣式和前端程式。
- `tests/` 存放測試，在專案根目錄執行 `python -m unittest discover -v`。
- 開發進度記錄在 [docs/PROGRESS.md](docs/PROGRESS.md)。

## 已實作
- 2～4 人、每人 500 元及 0 學分
- 依原始棋盤圖的 16 格環狀路線
- 8 回合輪流行動
- 擲骰、移動、宿舍、圖書館、教室、餐廳效果
- 經過起點領 100 元
- 便利商店 20 種道具購買及背包
- 任務/事件卡抽取、最終排名及重新開始
- Flask 後端管理規則與狀態

## 尚未確認的正式規則
期中報告列出 30 張任務卡及 30 張事件卡名稱，未列完整效果、獎勵與完成條件；20 種道具只有名稱與價格，沒有完整功能。因此卡片抽取時會顯示「效果待確認」，不自行改變數值；道具可購買但暫不啟用效果。
餐廳費用不足時，暫沿用舊 Python 程式「金錢最低為 0」處理，此為待確認設定。
起點依棋盤圖解讀為 #16 與 #1 之間，經過 #16→#1 時發放 100 元。

## Render
Build: `pip install -r requirements.txt`
Start: `gunicorn app:app`
目前遊戲資料存於程序記憶體，Render 多 worker 或重啟時不保證持久；正式部署應加入資料庫或 Redis。
