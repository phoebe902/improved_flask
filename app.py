import os
from flask import Flask, render_template, send_from_directory, request, redirect
from flask_cors import CORS
from flask_mail import Mail
from config import Config
from models.db import mysql
from config import verify_token
from config import verify_token

from routes.auth import auth_bp
from routes.user import user_bp
from routes.items import movies_bp


app = Flask(__name__)
app.config.from_object(Config)

CORS(app, supports_credentials=True)

mysql.init_app(app)
mail = Mail(app)

app.secret_key = app.config['SECRET_KEY']

# REGISTER ROUTES
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(user_bp, url_prefix='/api/user')
app.register_blueprint(movies_bp, url_prefix='/api/movie')


@app.route('/')
def home():
    # Read token from cookie
    token = request.cookies.get('token')

    # If token exists and is valid, redirect to movies
    if token and verify_token(token):
        return redirect('/movie')

    # Otherwise show register page
    return render_template('register.html')

@app.route('/login')
def login_page():
    token = request.cookies.get('token')

    if token and verify_token(token):
        return redirect('/movie')  # already logged in

    return render_template('login.html')


@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/movie')
def movie_page():
    return render_template('movie.html')
@app.route('/reset')

def reset_page():
    token = request.args.get('token')  # get token from URL if needed
    return render_template('reset.html', token=token)

@app.route('/navbar')
def navbar():
    return render_template('navbar.html')


app.config.from_object(Config)


os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Route to serve uploaded files
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(port=5100, debug=True)