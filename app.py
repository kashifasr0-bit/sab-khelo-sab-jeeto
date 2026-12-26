import os
from datetime import datetime, timezone
from flask import Flask, request, redirect, url_for, session, render_template_string, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")
db_url = os.environ.get("DATABASE_URL", "sqlite:///sabkhelo.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Admin(db.Model):
    __tablename__ = "sk_app_admin"
    id = db.Column(db.Integer, primary_key=True)
    password_hash = db.Column(db.String(255), nullable=False)

class Game(db.Model):
    __tablename__ = "sk_app_game"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(90), nullable=False)
    market_time = db.Column(db.String(50), default="Daily")
    status = db.Column(db.String(20), default="LIVE")
    active = db.Column(db.Boolean, default=True)

class Result(db.Model):
    __tablename__ = "sk_app_result"
    id = db.Column(db.Integer, primary_key=True)
    game_id = db.Column(db.Integer, db.ForeignKey("sk_app_game.id"), nullable=False)
    number = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    game = db.relationship("Game")

with app.app_context():
    db.create_all()

BASE = """
<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sab Khelo Sab Jeeto</title><style>
:root{--navy:#102b55;--blue:#1769aa;--teal:#13b8a6;--bg:#f2f7fb;--ink:#14243a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);font-family:Arial,sans-serif;color:var(--ink)}
header{background:linear-gradient(120deg,#102b55,#1769aa);color:white;padding:20px 16px 24px;border-radius:0 0 24px 24px}
.wrap{max-width:850px;margin:auto;padding:0 14px} .brand{font-size:22px;font-weight:800}.sub{opacity:.85;font-size:13px;margin-top:5px}
.wallet{margin-top:18px;background:#ffffff18;border:1px solid #ffffff35;padding:14px;border-radius:15px;display:flex;justify-content:space-between;align-items:center}
.wallet b{font-size:21px}.pill{background:#d7fff7;color:#087c70;padding:6px 10px;border-radius:20px;font-size:11px;font-weight:bold}
main{max-width:850px;margin:18px auto;padding:0 14px}.tabs{display:flex;gap:8px;margin:16px 0;flex-wrap:wrap}
.tab{border:0;border-radius:20px;padding:10px 18px;background:white;color:#31506d;font-weight:bold}.tab.active{background:var(--teal);color:#062e35}
.section{font-size:17px;font-weight:800;margin:20px 0 12px}.games{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.game{background:white;border-radius:16px;padding:15px;box-shadow:0 4px 16px #153a5b0d;border:1px solid #e4edf5}
.game h3{margin:0 0 8px;font-size:15px}.time{font-size:12px;color:#71849a}.status{font-size:10px;font-weight:bold;color:#078c7e;margin-top:10px}
.result{background:#fff;border-radius:14px;padding:13px 15px;margin:9px 0;display:flex;justify-content:space-between;align-items:center}
.num{background:#e3f8f5;color:#087c70;font-size:21px;font-weight:800;border-radius:12px;padding:7px 14px}
footer{text-align:center;color:#8192a5;font-size:12px;padding:25px}
a{color:var(--blue)}.btn{background:var(--teal);color:#052e35;border:0;border-radius:10px;padding:11px 15px;font-weight:bold;cursor:pointer}
input,select{width:100%;padding:12px;border:1px solid #d7e2ec;border-radius:10px;margin:6px 0 12px;font-size:15px}
.panel{background:#fff;border-radius:16px;padding:16px;margin:12px 0}.muted{color:#72849a;font-size:13px}
@media(max-width:420px){.games{grid-template-columns:1fr}.brand{font-size:20px}}
</style></head><body>
<header><div class="wrap"><div class="brand">🔷 SAB KHELO SAB JEETO</div><div class="sub">Khelo samajhdaari se • Demo experience</div>
<div class="wallet"><div><div style="font-size:12px;opacity:.85">DEMO WALLET BALANCE</div><b>₹ 10,000</b></div><span class="pill">DEMO ONLY</span></div></div></header>
<main>{{ content|safe }}</main><footer>Sab Khelo Sab Jeeto • Demo wallet only • No real-money transactions</footer></body></html>
"""

HOME = """
<div class="tabs"><button class="tab active" onclick="filterGames('ALL',this)">ALL</button><button class="tab" onclick="filterGames('LIVE',this)">LIVE</button><button class="tab" onclick="filterGames('NEXT',this)">NEXT</button><button class="tab" onclick="filterGames('REST',this)">REST</button></div>
<div class="section">🎮 Games</div><div class="games" id="games">
{% for g in games %}<div class="game" data-status="{{g.status}}"><h3>{{g.name}}</h3><div class="time">{{g.market_time}}</div><div class="status">{{g.status}}</div></div>{% else %}<div class="game">Games abhi add nahi hue hain.</div>{% endfor %}
</div><div class="section">🏆 Latest Results</div>
{% for r in results %}<div class="result"><div><b>{{r.game.name}}</b><div class="muted">{{r.created_at.strftime('%d %b %Y')}}</div></div><div class="num">{{r.number}}</div></div>{% else %}<div class="panel muted">Abhi koi result publish nahi hua hai.</div>{% endfor %}
<p class="muted">Yeh demo interface hai. Ismein paise jama ya withdraw nahi kiye ja sakte.</p><p><a href="/admin">Admin login</a></p>
<script>function filterGames(s,b){document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));b.classList.add('active');document.querySelectorAll('.game[data-status]').forEach(x=>x.style.display=(s==='ALL'||x.dataset.status===s)?'':'none')}</script>
"""

@app.get("/")
def home():
    games = Game.query.filter_by(active=True).order_by(Game.name).all()
    results = Result.query.order_by(Result.created_at.desc()).limit(30).all()
    return render_template_string(BASE, content=render_template_string(HOME, games=games, results=results))

@app.route("/setup", methods=["GET","POST"])
def setup():
    if Admin.query.first():
        return "Admin setup already completed.", 403
    if request.method == "POST":
        if request.form.get("setup_key") != os.environ.get("ADMIN_SETUP_KEY"):
            flash("Setup key galat hai.")
        else:
            pw = request.form.get("password","")
            if len(pw) < 10:
                flash("Password kam se kam 10 characters ka rakhein.")
            else:
                db.session.add(Admin(password_hash=generate_password_hash(pw)))
                db.session.commit()
                return redirect("/admin")
    content = """<div class='panel'><h2>Admin Setup</h2><p class='muted'>One-time secure setup</p><form method='post'><label>Setup key</label><input name='setup_key' required><label>New admin password</label><input name='password' type='password' minlength='10' required><button class='btn'>Create Admin</button></form></div>"""
    return render_template_string(BASE, content=content)

@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST" and request.form.get("action") == "login":
        a = Admin.query.first()
        if a and check_password_hash(a.password_hash, request.form.get("password","")):
            session["admin"] = True
        else:
            flash("Password sahi nahi hai.")
    if not session.get("admin"):
        content = """<div class='panel'><h2>Admin Login</h2><form method='post'><input type='hidden' name='action' value='login'><input name='password' type='password' placeholder='Admin password' required><button class='btn'>Login</button></form><p class='muted'>First time setup? Open /setup using your private setup key.</p></div>"""
        return render_template_string(BASE, content=content)
    games = Game.query.order_by(Game.name).all()
    content = render_template_string("""
    <div class='panel'><h2>Admin Panel</h2><p><a href='/logout'>Logout</a> · <a href='/'>View website</a></p>
    <h3>Add Game</h3><form method='post' action='/add-game'><input name='name' placeholder='Game name' required><input name='market_time' placeholder='Market timing e.g. 10:00 AM'><select name='status'><option>LIVE</option><option>NEXT</option><option>REST</option></select><button class='btn'>Add Game</button></form></div>
    <div class='panel'><h3>Publish Result</h3><form method='post' action='/add-result'><select name='game_id' required>{% for g in games %}<option value='{{g.id}}'>{{g.name}}</option>{% endfor %}</select><input name='number' placeholder='Result number' maxlength='10' required><button class='btn'>Publish Result</button></form></div>
    <div class='panel'><h3>Current Games</h3>{% for g in games %}<p>{{g.name}} — {{g.status}} <form style='display:inline' method='post' action='/delete-game'><input type='hidden' name='id' value='{{g.id}}'><button class='btn' type='submit'>Delete</button></form></p>{% else %}<p class='muted'>No games yet.</p>{% endfor %}</div>
    """, games=games)
    return render_template_string(BASE, content=content)

def admin_required():
    return session.get("admin", False)

@app.post("/add-game")
def add_game():
    if not admin_required(): return "Unauthorized", 401
    name=request.form.get("name","").strip()
    if name: db.session.add(Game(name=name[:90], market_time=request.form.get("market_time","Daily")[:50], status=request.form.get("status","LIVE"))); db.session.commit()
    return redirect("/admin")

@app.post("/add-result")
def add_result():
    if not admin_required(): return "Unauthorized", 401
    try:
        db.session.add(Result(game_id=int(request.form["game_id"]), number=request.form["number"].strip()[:10]))
        db.session.commit()
    except Exception:
        db.session.rollback()
    return redirect("/admin")

@app.post("/delete-game")
def delete_game():
    if not admin_required(): return "Unauthorized", 401
    g=Game.query.get_or_404(request.form.get("id"))
    Result.query.filter_by(game_id=g.id).delete()
    db.session.delete(g); db.session.commit()
    return redirect("/admin")

@app.get("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.get("/health")
def health():
    return {"status":"ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
