# Student Community Site — Flask (Simple Python)

This document contains a complete, minimal but functional Flask project you can run locally. It implements:

* Entrance page with **"Welcome Fresher"** banner
* Public posts listing (visitors can read)
* Login & registration required to comment or create posts
* Registration collects: college name, student name, email, mobile number, password
* Empty subject slots page where you can add links/handwritten notes
* SQLite database (single file `site.db`) using Python's `sqlite3`
* Simple, clean HTML templates (Jinja)
* Minimal CSS in `static/styles.css`

---

## Project structure (create these files/folders)

```
student_community_site/
├─ app.py
├─ init_db.py
├─ requirements.txt
├─ site.db (created by init_db)
├─ templates/
│  ├─ base.html
│  ├─ index.html
│  ├─ register.html
│  ├─ login.html
│  ├─ create_post.html
│  ├─ post.html
│  ├─ subjects.html
├─ static/
│  └─ styles.css
```

---

## requirements.txt

```
Flask>=2.0
Werkzeug>=2.0
```

(Only Flask is essential; Werkzeug is included with Flask but listed for clarity.)

---

## init_db.py

```python
# init_db.py — creates the SQLite database and required tables
import sqlite3

conn = sqlite3.connect('site.db')
cur = conn.cursor()

cur.executescript('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    college_name TEXT,
    student_name TEXT,
    email TEXT UNIQUE,
    mobile TEXT,
    password_hash TEXT
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id INTEGER,
    title TEXT,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(author_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER,
    author_id INTEGER,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(post_id) REFERENCES posts(id),
    FOREIGN KEY(author_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    link TEXT
);
''')

# Insert default empty subjects
subjects = ['Mathematics', 'Physics', 'Chemistry', 'Computer Science', 'Electronics']
for s in subjects:
    try:
        cur.execute('INSERT INTO subjects (name, link) VALUES (?, ?)', (s, ''))
    except sqlite3.IntegrityError:
        pass

conn.commit()
conn.close()
print('Initialized database site.db')
```

---

## app.py

```python
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

DATABASE = 'site.db'
SECRET_KEY = 'change_this_to_a_strong_secret'

app = Flask(__name__)
app.config.from_object(__name__)
app.secret_key = SECRET_KEY

# Database helpers

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# login required decorator

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('You must be logged in to perform that action.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# helper to get current user

def current_user():
    if 'user_id' in session:
        db = get_db()
        cur = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],))
        return cur.fetchone()
    return None

# Routes

@app.route('/')
def index():
    db = get_db()
    posts = db.execute('SELECT posts.*, users.student_name FROM posts LEFT JOIN users ON posts.author_id = users.id ORDER BY created_at DESC').fetchall()
    return render_template('index.html', posts=posts, user=current_user())

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        college_name = request.form['college_name'].strip()
        student_name = request.form['student_name'].strip()
        email = request.form['email'].strip().lower()
        mobile = request.form['mobile'].strip()
        password = request.form['password']

        if not (email and password and student_name and college_name):
            flash('Please fill required fields.', 'danger')
            return redirect(url_for('register'))

        db = get_db()
        try:
            db.execute('INSERT INTO users (college_name, student_name, email, mobile, password_hash) VALUES (?, ?, ?, ?, ?)',
                       (college_name, student_name, email, mobile, generate_password_hash(password)))
            db.commit()
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        db = get_db()
        cur = db.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cur.fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            flash('Logged in successfully.', 'success')
            next_url = request.args.get('next')
            return redirect(next_url or url_for('index'))
        else:
            flash('Invalid credentials.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out.', 'info')
        return redirect(url_for('index'))

        @app.route('/post/create', methods=['GET', 'POST'])
        @login_required
        def create_post():
            if request.method == 'POST':
                    title = request.form['title'].strip()
                            content = request.form['content'].strip()
                                    if not (title and content):
                                                flash('Title and content required.', 'danger')
                                                            return redirect(url_for('create_post'))
                                                                    db = get_db()
                                                                            db.execute('INSERT INTO posts (author_id, title, content) VALUES (?, ?, ?)', (session['user_id'], title, content))
                                                                                    db.commit()
                                                                                            flash('Post created.', 'success')
                                                                                                    return redirect(url_for('index'))
                                                                                                        return render_t

                                                                                                        ```
                                                                                                        