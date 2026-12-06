import os
import sqlite3
from functools import wraps
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "support.db")

STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
CATEGORIES = ["Technical", "Billing", "Account", "General", "Other"]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'customer',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            agent_id INTEGER,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(agent_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS ticket_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL UNIQUE,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            comment TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)
        for category in CATEGORIES:
            db.execute("INSERT OR IGNORE INTO categories(name) VALUES (?)", (category,))
        # Demo accounts are created once. Change passwords after first login.
        demo = [
            ("Administrator", "admin@example.com", "admin123", "admin"),
            ("Support Agent", "agent@example.com", "agent123", "agent"),
        ]
        for name, email, password, role in demo:
            exists = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if not exists:
                db.execute("INSERT INTO users(name,email,password,role,created_at) VALUES(?,?,?,?,?)",
                           (name, email, generate_password_hash(password), role, now()))
        db.commit()

def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def current_user():
    if "user_id" not in session:
        return None
    with get_db() as db:
        return db.execute("SELECT id,name,email,role FROM users WHERE id=?", (session["user_id"],)).fetchone()

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            user = current_user()
            if user["role"] not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator

def ticket_for_user(ticket_id, user):
    with get_db() as db:
        ticket = db.execute("""
            SELECT t.*, u.name AS customer_name, a.name AS agent_name
            FROM tickets t JOIN users u ON u.id=t.user_id
            LEFT JOIN users a ON a.id=t.agent_id WHERE t.id=?
        """, (ticket_id,)).fetchone()
    if not ticket:
        abort(404)
    if user["role"] == "customer" and ticket["user_id"] != user["id"]:
        abort(403)
    if user["role"] == "agent" and ticket["agent_id"] != user["id"]:
        abort(403)
    return ticket

@app.context_processor
def inject_user():
    return {"logged_in_user": current_user(), "statuses": STATUSES, "priorities": PRIORITIES}

@app.route("/")
def index():
    if current_user():
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter your name, a valid email, and a password of at least 6 characters.", "danger")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO users(name,email,password,role,created_at) VALUES(?,?,?,?,?)",
                               (name, email, generate_password_hash(password), "customer", now()))
                    db.commit()
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That email address is already registered.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash("Welcome back, " + user["name"] + "!", "success")
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    with get_db() as db:
        if user["role"] == "admin":
            rows = db.execute("SELECT * FROM tickets ORDER BY created_at DESC").fetchall()
            stats = {
                "total": db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0],
                "open": db.execute("SELECT COUNT(*) FROM tickets WHERE status='Open'").fetchone()[0],
                "progress": db.execute("SELECT COUNT(*) FROM tickets WHERE status='In Progress'").fetchone()[0],
                "resolved": db.execute("SELECT COUNT(*) FROM tickets WHERE status IN ('Resolved','Closed')").fetchone()[0]
            }
            return render_template("admin_dashboard.html", tickets=rows, stats=stats)
        if user["role"] == "agent":
            rows = db.execute("""SELECT t.*,u.name customer_name FROM tickets t
                JOIN users u ON u.id=t.user_id WHERE t.agent_id=? ORDER BY t.updated_at DESC""",
                (user["id"],)).fetchall()
            return render_template("agent_dashboard.html", tickets=rows)
        rows = db.execute("SELECT * FROM tickets WHERE user_id=? ORDER BY created_at DESC", (user["id"],)).fetchall()
        stats = {
            "total": len(rows),
            "open": sum(1 for x in rows if x["status"] == "Open"),
            "progress": sum(1 for x in rows if x["status"] == "In Progress"),
            "resolved": sum(1 for x in rows if x["status"] in ("Resolved", "Closed"))
        }
        return render_template("customer_dashboard.html", tickets=rows, stats=stats)

@app.route("/ticket/new", methods=["GET", "POST"])
@roles_required("customer")
def create_ticket():
    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "")
        priority = request.form.get("priority", "Medium")
        if not subject or not description or category not in CATEGORIES or priority not in PRIORITIES:
            flash("Please complete all fields with valid values.", "danger")
        else:
            user = current_user()
            stamp = now()
            with get_db() as db:
                cur = db.execute("""INSERT INTO tickets(user_id,subject,description,category,priority,status,created_at,updated_at)
                    VALUES(?,?,?,?,?,'Open',?,?)""",
                    (user["id"], subject, description, category, priority, stamp, stamp))
                ticket_id = cur.lastrowid
                db.execute("INSERT INTO ticket_messages(ticket_id,user_id,message,created_at) VALUES(?,?,?,?)",
                           (ticket_id, user["id"], description, stamp))
                db.commit()
            flash(f"Ticket #{ticket_id} created successfully.", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))
    return render_template("create_ticket.html", categories=CATEGORIES)

@app.route("/ticket/<int:ticket_id>", methods=["GET", "POST"])
@login_required
def ticket_detail(ticket_id):
    user = current_user()
    ticket = ticket_for_user(ticket_id, user)
    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            with get_db() as db:
                db.execute("INSERT INTO ticket_messages(ticket_id,user_id,message,created_at) VALUES(?,?,?,?)",
                           (ticket_id, user["id"], message, now()))
                db.execute("UPDATE tickets SET updated_at=? WHERE id=?", (now(), ticket_id))
                db.commit()
            flash("Your reply has been added.", "success")
            return redirect(url_for("ticket_detail", ticket_id=ticket_id))
        flash("Message cannot be empty.", "danger")
    with get_db() as db:
        messages = db.execute("""SELECT m.*,u.name,u.role FROM ticket_messages m
            JOIN users u ON u.id=m.user_id WHERE m.ticket_id=? ORDER BY m.id""", (ticket_id,)).fetchall()
        feedback = db.execute("SELECT * FROM feedback WHERE ticket_id=?", (ticket_id,)).fetchone()
    agents = []
    if user["role"] == "admin":
        with get_db() as db:
            agents = db.execute("SELECT id,name FROM users WHERE role='agent' ORDER BY name").fetchall()
    return render_template("ticket_details.html", ticket=ticket, messages=messages, feedback=feedback, agents=agents)

@app.route("/ticket/<int:ticket_id>/feedback", methods=["POST"])
@roles_required("customer")
def submit_feedback(ticket_id):
    user = current_user()
    ticket = ticket_for_user(ticket_id, user)
    if ticket["status"] not in ("Resolved", "Closed"):
        flash("Feedback is available after the ticket is resolved.", "warning")
    else:
        rating = request.form.get("rating", type=int)
        comment = request.form.get("comment", "").strip()
        if rating not in range(1, 6):
            flash("Please choose a rating from 1 to 5.", "danger")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO feedback(ticket_id,user_id,rating,comment,created_at) VALUES(?,?,?,?,?)",
                               (ticket_id, user["id"], rating, comment, now()))
                    db.commit()
                flash("Thank you for your feedback!", "success")
            except sqlite3.IntegrityError:
                flash("Feedback has already been submitted for this ticket.", "warning")
    return redirect(url_for("ticket_detail", ticket_id=ticket_id))

@app.route("/ticket/<int:ticket_id>/update", methods=["POST"])
@roles_required("admin", "agent")
def update_ticket(ticket_id):
    user = current_user()
    with get_db() as db:
        ticket = db.execute("SELECT * FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not ticket:
            abort(404)
        if user["role"] == "agent" and ticket["agent_id"] != user["id"]:
            abort(403)
        status = request.form.get("status")
        if status not in STATUSES:
            flash("Invalid status.", "danger")
        else:
            db.execute("UPDATE tickets SET status=?,updated_at=? WHERE id=?", (status, now(), ticket_id))
            db.commit()
            flash("Ticket status updated.", "success")
    return redirect(url_for("ticket_detail", ticket_id=ticket_id))

@app.route("/ticket/<int:ticket_id>/assign", methods=["POST"])
@roles_required("admin")
def assign_ticket(ticket_id):
    agent_id = request.form.get("agent_id", type=int)
    with get_db() as db:
        agent = db.execute("SELECT id FROM users WHERE id=? AND role='agent'", (agent_id,)).fetchone()
        ticket = db.execute("SELECT id FROM tickets WHERE id=?", (ticket_id,)).fetchone()
        if not ticket:
            abort(404)
        if not agent:
            flash("Please select a valid support agent.", "danger")
        else:
            db.execute("UPDATE tickets SET agent_id=?,updated_at=? WHERE id=?", (agent_id, now(), ticket_id))
            db.commit()
            flash("Ticket assigned to support agent.", "success")
    return redirect(url_for("ticket_detail", ticket_id=ticket_id))

@app.route("/admin/users")
@roles_required("admin")
def manage_users():
    with get_db() as db:
        users = db.execute("SELECT id,name,email,role,created_at FROM users ORDER BY id DESC").fetchall()
    return render_template("users.html", users=users)

@app.route("/admin/users/<int:user_id>/role", methods=["POST"])
@roles_required("admin")
def change_role(user_id):
    role = request.form.get("role")
    if role not in ("customer", "agent", "admin"):
        flash("Invalid role.", "danger")
    elif user_id == current_user()["id"]:
        flash("You cannot change your own role.", "warning")
    else:
        with get_db() as db:
            db.execute("UPDATE users SET role=? WHERE id=?", (role, user_id))
            db.commit()
        flash("User role updated.", "success")
    return redirect(url_for("manage_users"))

@app.route("/admin/ticket/<int:ticket_id>/delete", methods=["POST"])
@roles_required("admin")
def delete_ticket(ticket_id):
    with get_db() as db:
        db.execute("DELETE FROM tickets WHERE id=?", (ticket_id,))
        db.commit()
    flash("Ticket deleted.", "info")
    return redirect(url_for("dashboard"))

@app.route("/admin/reports")
@roles_required("admin")
def reports():
    with get_db() as db:
        by_status = db.execute("SELECT status,COUNT(*) count FROM tickets GROUP BY status").fetchall()
        by_priority = db.execute("SELECT priority,COUNT(*) count FROM tickets GROUP BY priority").fetchall()
        feedback = db.execute("SELECT COUNT(*) count, ROUND(AVG(rating),1) average FROM feedback").fetchone()
    return render_template("reports.html", by_status=by_status, by_priority=by_priority, feedback=feedback)

@app.route("/tickets")
@login_required
def search_tickets():
    user = current_user()
    query = request.args.get("q", "").strip()
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    category = request.args.get("category", "")
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    sql = """SELECT t.*,u.name customer_name FROM tickets t JOIN users u ON u.id=t.user_id WHERE 1=1"""
    params = []
    if user["role"] == "customer":
        sql += " AND t.user_id=?"; params.append(user["id"])
    elif user["role"] == "agent":
        sql += " AND t.agent_id=?"; params.append(user["id"])
    if query:
        if query.startswith("#"):
            query = query[1:]
        if query.isdigit():
            sql += " AND t.id=?"; params.append(int(query))
        else:
            sql += " AND (t.subject LIKE ? OR t.description LIKE ?)"; params.extend([f"%{query}%", f"%{query}%"])
    if status in STATUSES:
        sql += " AND t.status=?"; params.append(status)
    if priority in PRIORITIES:
        sql += " AND t.priority=?"; params.append(priority)
    if category in CATEGORIES:
        sql += " AND t.category=?"; params.append(category)
    if date_from and len(date_from) == 10:
        sql += " AND date(t.created_at) >= date(?)"; params.append(date_from)
    if date_to and len(date_to) == 10:
        sql += " AND date(t.created_at) <= date(?)"; params.append(date_to)
    sql += " ORDER BY t.created_at DESC"
    with get_db() as db:
        tickets = db.execute(sql, params).fetchall()
    return render_template("search.html", tickets=tickets, categories=CATEGORIES,
                           selected_status=status, selected_priority=priority, selected_category=category,
                           date_from=date_from, date_to=date_to, q=request.args.get("q",""))

@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have permission to view this page."), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="The requested page or ticket was not found."), 404

# Initialize the database when the app starts (works with both local Python and Gunicorn hosts).
init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
