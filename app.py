from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///skillswap.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- DATABASE MODELS ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(50), nullable=False)
    skill = db.Column(db.String(100))
    age = db.Column(db.Integer)
    bio = db.Column(db.String(255), default="Ready to swap skills!")
    rating = db.Column(db.Float, default=5.0)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    content = db.Column(db.String(500), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class SwapRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    status = db.Column(db.String(20), default='pending')

# --- LOGIN SYSTEM ---
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- STYLING ---
CSS = """
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
    :root { --p-yellow: #fffde7; --p-amber: #ffb300; --text: #424242; }
    body { background-color: var(--p-yellow); font-family: 'Segoe UI', sans-serif; color: var(--text); min-height: 100vh; }
    .sidebar { 
        height: 100vh; width: 340px; position: fixed; left: 0; top: 0; 
        background: white; padding: 25px; border-right: 2px solid #fef0c7;
        box-shadow: 10px 0 30px rgba(0,0,0,0.02); overflow-y: auto; z-index: 100;
    }
    .main-content { margin-left: 340px; padding: 40px; }
    .logo-link { text-decoration: none; color: var(--p-amber) !important; transition: 0.2s; }
    .logo-link:hover { opacity: 0.8; transform: scale(1.02); display: inline-block; }
    .glass-card { background: white; border-radius: 20px; box-shadow: 0 5px 15px rgba(0,0,0,0.03); border: none; margin-bottom: 20px; }
    .user-card { transition: 0.3s; border: none; background: white; border-radius: 15px; }
    .user-card:hover { transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.08); }
    .avatar { width: 60px; height: 60px; background: #fffde7; color: var(--p-amber); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; border: 2px solid #ffe082; }
    .chat-bubble { padding: 10px 15px; border-radius: 15px; margin-bottom: 10px; max-width: 80%; }
    .sent { background: var(--p-amber); align-self: flex-end; margin-left: auto; color: white; }
    .received { background: #f1f1f1; align-self: flex-start; }
</style>
"""

# --- ROUTES ---

@app.route('/')
def welcome():
    return render_template_string(CSS + '''
    <div class="container d-flex justify-content-center align-items-center" style="height: 100vh;">
        <div class="glass-card p-5 text-center shadow-lg" style="max-width: 500px;">
            <h1 class="display-4 fw-bold">Skill Swap Hub🧩</h1>
            <p class="lead mb-4">Connect, Teach, and Learn.</p>
            <div class="d-grid gap-2">
                <a href="/login" class="btn btn-warning btn-lg fw-bold">Login</a>
                <a href="/signup" class="btn btn-outline-dark btn-lg">Join Hub</a>
            </div>
        </div>
    </div>''')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        try:
            user = User(username=request.form['username'], email=request.form['email'], 
                        password=request.form['password'], skill=request.form['skill'], 
                        age=int(request.form['age']))
            db.session.add(user)
            db.session.commit()
            return redirect(url_for('login'))
        except: return "Error: Username taken."
    return render_template_string(CSS + '''
    <div class="container py-5 d-flex justify-content-center">
        <div class="glass-card p-4 shadow" style="width: 450px;">
            <h2 class="fw-bold mb-4">Register</h2>
            <form method="POST">
                <input name="username" class="form-control mb-3" placeholder="Username" required>
                <input name="email" type="email" class="form-control mb-3" placeholder="Email" required>
                <input name="password" type="password" class="form-control mb-3" placeholder="Password" required>
                <div class="row g-2 mb-4">
                    <div class="col-8"><input name="skill" class="form-control" placeholder="Skill to teach" required></div>
                    <div class="col-4"><input name="age" type="number" class="form-control" placeholder="Age" required></div>
                </div>
                <button type="submit" class="btn btn-warning w-100 btn-lg fw-bold">Sign Up</button>
            </form>
        </div>
    </div>''')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template_string(CSS + '''
    <div class="container py-5 d-flex justify-content-center">
        <div class="glass-card p-4 shadow" style="width: 400px;">
            <h2 class="fw-bold mb-4 text-center">Login</h2>
            <form method="POST">
                <input name="username" class="form-control mb-3" placeholder="Username" required>
                <input name="password" type="password" class="form-control mb-4" placeholder="Password" required>
                <button type="submit" class="btn btn-warning w-100 btn-lg fw-bold">Enter Hub</button>
            </form>
        </div>
    </div>''')

@app.route('/dashboard')
@login_required
def dashboard():
    search = request.args.get('search', '')
    query = User.query.filter(User.id != current_user.id)
    
    # Logic for search vs suggested
    if search:
        others = query.filter((User.username.contains(search)) | (User.skill.contains(search))).all()
    else:
        others = [u for u in query.all() if abs(u.age - current_user.age) <= 10]

    # Get requests to check status for buttons
    sent_requests = [r.receiver_id for r in SwapRequest.query.filter_by(sender_id=current_user.id).all()]
    incoming_reqs = SwapRequest.query.filter_by(receiver_id=current_user.id, status='pending').all()
    
    cards = ""
    for u in others:
        # Check if already requested
        if u.id in sent_requests:
            btn = '<button class="btn btn-success btn-sm w-100 rounded-pill fw-bold" disabled>✔ Requested</button>'
        else:
            btn = f'''<form action="/send_request/{u.id}" method="POST">
                        <button class="btn btn-warning btn-sm w-100 rounded-pill fw-bold">Request Swap</button>
                      </form>'''
        
        cards += f'''
        <div class="col-md-6 mb-4">
            <div class="glass-card p-4 user-card h-100">
                <div class="d-flex align-items-center mb-3">
                    <div class="avatar me-3">{u.username[0].upper()}</div>
                    <div><h6 class="mb-0 fw-bold">{u.username} ({u.age})</h6><small class="text-primary">⭐ {u.rating}</small></div>
                </div>
                <p class="mb-1"><strong>Skill:</strong> {u.skill}</p>
                <p class="small text-muted mb-3">"{u.bio}"</p>
                {btn}
            </div>
        </div>'''

    req_html = ""
    for r in incoming_reqs:
        s = User.query.get(r.sender_id)
        req_html += f'''
        <div class="p-3 mb-2 bg-light rounded shadow-sm border-start border-warning border-4 small">
            <p class="mb-2"><b>{s.username}</b> wants to connect!</p>
            <div class="d-flex gap-2">
                <a href="/handle_request/{r.id}/accepted" class="btn btn-success btn-sm w-50">Accept</a>
                <a href="/handle_request/{r.id}/declined" class="btn btn-outline-danger btn-sm w-50">No</a>
            </div>
        </div>'''

    return render_template_string(CSS + f'''
    <div class="sidebar">
        <a href="/dashboard" class="logo-link">
            <h4 class="fw-bold mb-4">SKILLSWAP🧩</h4>
        </a>
        
        <form class="mb-4">
            <input name="search" class="form-control rounded-pill border-0 bg-light shadow-sm" placeholder="🔍 Search skills..." value="{search}">
        </form>

        <hr>

        <h5 class="fw-bold mb-3">My Profile</h5>
        <form action="/update_profile" method="POST" class="p-3 border rounded bg-light mb-4">
            <input name="skill" class="form-control form-control-sm mb-2" value="{current_user.skill}">
            <textarea name="bio" class="form-control form-control-sm mb-2" rows="2">{current_user.bio}</textarea>
            <button type="submit" class="btn btn-dark btn-sm w-100 fw-bold">Update</button>
        </form>

        <h5 class="fw-bold mb-3">Incoming Requests</h5>
        {req_html if req_html else '<p class="text-muted small">No requests right now.</p>'}
        
        <div class="mt-5 pt-3 border-top text-center">
            <a href="/logout" class="btn btn-sm text-danger fw-bold text-decoration-none">Sign Out</a>
        </div>
    </div>

    <div class="main-content">
        <h2 class="fw-bold mb-4">{"Search Results" if search else "People Near Your Age"}</h2>
        <div class="row">{cards if cards else '<p class="text-muted">No one found. Try searching for a specific skill!</p>'}</div>
    </div>
    ''')

@app.route('/update_profile', methods=['POST'])
@login_required
def update_profile():
    current_user.skill = request.form['skill']
    current_user.bio = request.form['bio']
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/send_request/<int:user_id>', methods=['POST'])
@login_required
def send_request(user_id):
    if not SwapRequest.query.filter_by(sender_id=current_user.id, receiver_id=user_id).first():
        db.session.add(SwapRequest(sender_id=current_user.id, receiver_id=user_id))
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/handle_request/<int:req_id>/<status>')
@login_required
def handle_request(req_id, status):
    req = SwapRequest.query.get(req_id)
    if req.receiver_id == current_user.id:
        req.status = status
        db.session.commit()
        if status == 'accepted': return redirect(url_for('chat', user_id=req.sender_id))
    return redirect(url_for('dashboard'))

@app.route('/chat/<int:user_id>', methods=['GET', 'POST'])
@login_required
def chat(user_id):
    target = User.query.get(user_id)
    if request.method == 'POST':
        db.session.add(Message(sender_id=current_user.id, receiver_id=user_id, content=request.form['message']))
        db.session.commit()

    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == user_id)) |
        ((Message.sender_id == user_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.timestamp).all()

    msg_html = "".join([f'<div class="chat-bubble {"sent shadow-sm" if m.sender_id == current_user.id else "received" }">{m.content}</div>' for m in messages])

    return render_template_string(CSS + f'''
    <div class="container py-5 d-flex justify-content-center">
        <div class="glass-card overflow-hidden p-0 shadow-lg" style="width: 600px;">
            <div class="bg-warning p-3 d-flex align-items-center">
                <a href="/dashboard" class="text-dark me-3 text-decoration-none fw-bold">← Back</a>
                <h5 class="mb-0 fw-bold">Chat with {target.username}</h5>
            </div>
            <div class="p-4 d-flex flex-column" style="height: 450px; overflow-y: auto; background: #fffef9;">
                {msg_html if msg_html else '<p class="text-center text-muted mt-5">Connection successful! Send a message.</p>'}
            </div>
            <form method="POST" class="p-3 bg-white border-top">
                <div class="input-group">
                    <input name="message" class="form-control border-0 bg-light" placeholder="Type message..." required autocomplete="off">
                    <button type="submit" class="btn btn-warning px-4 fw-bold">Send</button>
                </div>
            </form>
        </div>
    </div>''')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('welcome'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Seed initial data if empty
        if not User.query.filter_by(username='Emma_Python').first():
            db.session.add_all([
                User(username='Emma_Python', email='e@t.com', password='123', skill='Python', age=22, bio="Love clean code!"),
                User(username='Mr_Gibson', email='g@t.com', password='123', skill='Jazz Piano', age=65, bio="Teaching for 40 years."),
                User(username='Sara_Design', email='s@t.com', password='123', skill='UI Design', age=28, bio="Colors make me happy.")
            ])
            db.session.commit()
    app.run(debug=True)