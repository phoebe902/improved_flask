from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from models.db import mysql
from utils.email import send_email
import uuid

auth_bp = Blueprint('auth', __name__)

# REGISTER
from flask import Blueprint, request, jsonify
from models.db import mysql
from utils.email import send_email
import uuid

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    token = str(uuid.uuid4())

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO users(username,email,password,verification_token)
        VALUES(%s,%s,%s,%s)
    """, (data['username'], data['email'], data['password'], token))
    mysql.connection.commit()

    verify_link = f"http://localhost:5100/api/auth/verify/{token}"

    # HTML email content with hyperlink
    html_content = f"""
    <p>Hi {data['username']},</p>

    <p>Please verify your account by clicking the link below:</p>

    <p>
        <a href="{verify_link}" style="color:#1e90ff; text-decoration:underline;">
            Verify Link
        </a>
    </p>

    <p>If you did not request this, you can ignore this email.</p>
    """

    from app import mail
    send_email(mail, "Verify Account", data['email'], html_content)

    return jsonify({"message": "Check email to verify"})
    


# VERIFY
@auth_bp.route('/verify/<token>', methods=['GET'])
def verify(token):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET is_verified=TRUE WHERE verification_token=%s", (token,))
    mysql.connection.commit()

    return render_template('verified.html')
    

# LOGIN
@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json(force=True)  # force=True ensures JSON parsing
        if not data:
            return jsonify({"success": False, "message": "No data sent"}), 400

        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({"success": False, "message": "Email and password required"}), 400

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()

        if not user:
            return jsonify({"success": False, "message": "Invalid credentials"}), 401

        if not user[4]:  # Assuming user[4] is is_verified
            return jsonify({"success": False, "message": "Verify email first"}), 403

        session['user_id'] = user[0]

        return jsonify({"success": True, "message": "Login successful"})

    except Exception as e:
        # Return the exception as JSON instead of HTML
        return jsonify({"success": False, "message": str(e)}), 500


# LOGOUT
@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


# FORGOT PASSWORD
@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    email = data['email']
    token = str(uuid.uuid4())

    cur = mysql.connection.cursor()
    cur.execute("UPDATE users SET reset_token=%s WHERE email=%s", (token, email))
    mysql.connection.commit()

    reset_link = f"http://localhost:5100/reset?token={token}"

    # HTML email content with hyperlink
    html_content = f"""
    <p>Hi,</p>

    <p>We received a request to reset your password. Click the link below to reset it:</p>

    <p>
        <a href="{reset_link}" style="color:#1e90ff; text-decoration:underline;">
            Reset Password
        </a>
    </p>

    <p>If you did not request a password reset, you can safely ignore this email.</p>
    """

    from app import mail
    send_email(mail, "Reset Your Password", email, html_content)

    return jsonify({"message": "Reset email sent"})


# RESET PASSWORD
@auth_bp.route('/reset/<token>', methods=['POST'])
def reset_password(token):
    new_password = request.json.get('password')

    if not new_password:
        return jsonify({"success": False, "message": "Password is required"}), 400

    cur = mysql.connection.cursor()
    cur.execute("""
        UPDATE users SET password=%s, reset_token=NULL
        WHERE reset_token=%s
    """, (new_password, token))
    mysql.connection.commit()

    return jsonify({"success": True, "message": "Password updated successfully"})

# GET CURRENT USER
@auth_bp.route('/me', methods=['GET'])
def me():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "Not logged in"}), 401

    cur = mysql.connection.cursor()
    cur.execute("SELECT id, username, email FROM users WHERE id=%s", (user_id,))
    user = cur.fetchone()
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404

    return jsonify({
        "success": True,
        "user": {
            "id": user[0],
            "username": user[1],
            "email": user[2]
        }
    })