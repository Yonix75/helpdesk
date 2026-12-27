import os, sqlite3
from flask import Flask, request, render_template_string, Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
DB = os.getenv("DB_PATH", "tickets.db") 
SOLUTIONS = {
    "password": ("Mot de passe oublié", ["Ouvrez le portail de réinitialisation.", "Validez avec votre téléphone.", "Choisissez un nouveau mot de passe."]),
    "vpn": ("VPN ne se connecte pas", ["Vérifiez votre accès internet.", "Redémarrez le client VPN.", "Reconnectez-vous avec la double authentification."]),
    "printer": ("Imprimante bloquée", ["Vérifiez le papier et le voyant.", "Videz la file d’impression.", "Redémarrez l’imprimante."]),
}
VIEWS = Counter("helpdesk_guides", "Guides consultés", ["topic"])
TICKETS = Counter("helpdesk_tickets", "Tickets ouverts")
SOLVED = Counter("helpdesk_solved", "Problèmes résolus sans ticket")

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Aide informatique</title>
<style>body{font:17px/1.6 system-ui,sans-serif;max-width:36rem;margin:2rem auto;padding:0 1rem;background:#fff;color:#14283c}
a,button{color:#0b5cad}nav a{display:block;padding:.8rem 0;border-bottom:1px solid #ccd8e4}
textarea{width:100%;box-sizing:border-box}button{padding:.5rem 1rem;font:inherit}</style>
<h1>Quel est votre problème ?</h1>
{% if message %}<p role="status"><strong>{{ message }}</strong></p>{% endif %}
<nav>{% for k, v in solutions.items() %}<a href="/?topic={{ k }}">{{ v[0] }}</a>{% endfor %}</nav>
{% if guide %}<h2>{{ guide[0] }}</h2><ol>{% for s in guide[1] %}<li>{{ s }}</li>{% endfor %}</ol>
<form method="post" action="/solved"><button>Problème résolu</button></form>{% endif %}
<h2>Toujours bloqué ?</h2>
<form method="post" action="/ticket"><label for="d">Décrivez le problème (sans mot de passe)</label>
<textarea id="d" name="description" rows="4" maxlength="500" required></textarea><button>Ouvrir un ticket</button></form></html>"""

def db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS tickets(id INTEGER PRIMARY KEY, description TEXT)")
    return c

def page(message=None, guide=None):
    return render_template_string(PAGE, solutions=SOLUTIONS, message=message, guide=guide)

@app.get("/")
def home():
    topic = request.args.get("topic")
    if topic in SOLUTIONS:
        VIEWS.labels(topic).inc()
    return page(guide=SOLUTIONS.get(topic))

@app.post("/solved")
def solved():
    SOLVED.inc()
    return page("Parfait, aucun ticket nécessaire.")

@app.post("/ticket")
def ticket():
    text = request.form.get("description", "").strip()[:500]
    if not text:
        return page("Décrivez le problème avant d’envoyer."), 400
    c = db()
    with c:
        n = c.execute("INSERT INTO tickets(description) VALUES (?)", (text,)).lastrowid
    c.close()
    TICKETS.inc()
    return page(f"Ticket n° {n} ouvert.")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)
