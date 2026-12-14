from flask import Flask, jsonify, render_template, request, session
from game_logic import Game, GameError
app = Flask(__name__)
app.secret_key = "change-this-secret-before-deploy"
games = {}

def current():
    gid=session.get("gid")
    return games.get(gid)

@app.get("/")
def home(): return render_template("index.html")

@app.post("/api/start")
def start():
    data=request.get_json(silent=True) or {}
    try: g=Game(data.get("players", []))
    except GameError as e: return jsonify(error=str(e)),400
    games[g.id]=g; session["gid"]=g.id
    return jsonify(g.state())

@app.get("/api/state")
def state():
    g=current()
    return jsonify(g.state() if g else {"started":False})

@app.post("/api/<action>")
def action(action):
    g=current()
    if not g: return jsonify(error="請先開始遊戲"),400
    d=request.get_json(silent=True) or {}
    try:
        if action=="roll": result=g.roll(d.get("player"),d.get("id"))
        elif action=="buy": result=g.buy(d.get("player"),d.get("item"),d.get("id"))
        elif action=="task": result=g.task(d.get("player"),d.get("done"),d.get("id"))
        elif action=="event": result=g.event(d.get("player"),d.get("item"),d.get("id"))
        elif action=="end": result=g.end(d.get("player"),d.get("id"))
        elif action=="restart":
            session.pop("gid",None); return jsonify(started=False)
        else: return jsonify(error="未知操作"),404
        return jsonify(result)
    except GameError as e: return jsonify(error=str(e)),400

if __name__=="__main__": app.run(host="127.0.0.1",port=5000,debug=True)
