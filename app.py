from flask import Flask, render_template, request, redirect, session
import json
import os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__, static_folder='static')
app.secret_key = os.environ.get('SECRET_KEY', 'fallback-key')

# -------- HOME --------
@app.route('/')
def home():
    return render_template("home.html")


# -------- REGISTER --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            return render_template("register.html", error="All fields required")

        try:
            with open("users.json", "r") as f:
                users = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            users = []

        for user in users:
            if user["username"] == username:
                return render_template("register.html", error="Username already exists")

        users.append({"username": username, "password": generate_password_hash(password)})

        with open("users.json", "w") as f:
            json.dump(users, f, indent=4)

        return redirect('/login')

    return render_template("register.html")


# -------- LOGIN --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        try:
            with open("users.json", "r") as f:
                users = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            users = []

        for user in users:
            if user["username"] == username and check_password_hash(user["password"], password):
                session["user"] = username
                return redirect('/add')

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


# -------- ADD MOOD --------
@app.route('/add', methods=['GET', 'POST'])
def add():
    if "user" not in session:
        return redirect('/login')

    if request.method == 'POST':
        date = request.form['date']
        mood = request.form['mood']
        notes = request.form['notes']

        if not date or not mood or not notes:
            return render_template("add.html", error="All fields required")

        try:
            datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            return render_template("add.html", error="Invalid date format")

        try:
            mood = int(mood)
            if not (1 <= mood <= 5):
                return render_template("add.html", error="Mood must be 1-5")
        except ValueError:
            return render_template("add.html", error="Invalid mood value")

        try:
            with open("moods.json", "r") as f:
                moods = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            moods = []

        moods.append({
            "username": session["user"],
            "date": date,
            "mood": mood,
            "notes": notes
        })

        with open("moods.json", "w") as f:
            json.dump(moods, f, indent=4)

        return redirect('/dashboard')

    return render_template("add.html")


# -------- SEARCH --------
@app.route('/search', methods=['GET', 'POST'])
def search():
    if "user" not in session:
        return redirect('/login')

    results = []

    if request.method == 'POST':
        search_date = request.form['date']
        search_mood = request.form['mood']

        try:
            with open("moods.json", "r") as f:
                moods = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            moods = []

        search_mood_int = None
        if search_mood:
            try:
                search_mood_int = int(search_mood)
                if not (1 <= search_mood_int <= 5):
                    search_mood_int = None
            except ValueError:
                search_mood_int = None

        for entry in moods:
            if entry["username"] == session["user"]:

                if search_date and entry["date"] != search_date:
                    continue

                if search_mood_int is not None and entry["mood"] != search_mood_int:
                    continue

                results.append(entry)

    return render_template("search.html", results=results)


# -------- LOGOUT --------
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


@app.route("/dashboard")
def index():
    if "user" not in session:
        return redirect('/login')
    try:
        with open("moods.json", "r") as f:
            moods = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        moods = []
    user_moods = [m for m in moods if m["username"] == session["user"]]
    return render_template("index.html", moods=user_moods)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=False)