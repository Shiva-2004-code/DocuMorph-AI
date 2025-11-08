


from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
import MySQLdb.cursors
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"  # change this later!

# MySQL configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'          # your MySQL username
app.config['MYSQL_PASSWORD'] = 'shiva'          # your MySQL password
app.config['MYSQL_DB'] = 'documorph_db'

mysql = MySQL(app)
bcrypt = Bcrypt(app)

# File upload directory
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- ROUTES ---------- #

import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/features')
def features_page():
    return render_template('features.html')

@app.route('/templates')
def templates_page():
    return render_template('templates.html')

@app.route('/pricing')
def pricing_page():
    return render_template('pricing.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if 'loggedin' not in session:
        flash("Please log in to upload documents.", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        if 'file' not in request.files:
            flash("No file uploaded.", "danger")
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash("No file selected.", "warning")
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)

            flash("File uploaded successfully!", "success")
            return redirect(url_for('my_documents'))

        else:
            flash("Invalid file type. Only PDF, DOCX, TXT are allowed.", "danger")
            return redirect(request.url)

    return render_template('upload.html')


# ---------- Authentication Routes ---------- #

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute("SELECT * FROM users WHERE email=%s", [email])
        user = cursor.fetchone()

        if user and bcrypt.check_password_hash(user['password'], password):
            session['loggedin'] = True
            session['name'] = user['name']
            session['email'] = user['email']
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password", "danger")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        mysql.connection.commit()
        cursor.close()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

# @app.route('/dashboard')
# def dashboard():
#     if 'loggedin' in session:
#         return render_template('dashboard.html', name=session['name'])
#     return redirect(url_for('login'))

# @app.route('/logout')
# def logout():
#     session.clear()
#     flash("Logged out successfully.", "info")
#     return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        return render_template('dashboard.html', name=session['name'])
    return redirect(url_for('login'))

# @app.route('/my-documents')
# def my_documents():
#     if 'loggedin' in session:
#         return render_template('my_documents.html')
#     return redirect(url_for('login'))

@app.route('/my-documents')
def my_documents():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    return render_template('my_documents.html')



@app.route('/logout')
def logout():
    # ✅ Clears all session data
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('login'))





# ---------- MAIN ---------- #
if __name__ == '__main__':
    app.run(debug=True)

