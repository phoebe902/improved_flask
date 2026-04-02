from flask import Blueprint, request, session, jsonify
from models.db import mysql
import os
from werkzeug.utils import secure_filename
from flask import current_app

user_bp = Blueprint('user', __name__)

@user_bp.route('/profile', methods=['PUT'])
def update_profile():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"message": "Unauthorized"}), 401

    file = request.files.get('image')
    filename = None

    if file:
        filename = secure_filename(file.filename)
        path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(path)

    username = request.form.get('username')
    if not username:
        return jsonify({"message": "Username is required"}), 400

    cur = mysql.connection.cursor()
    try:
        cur.execute("""
            UPDATE users SET username=%s, profile_image=%s
            WHERE id=%s
        """, (username, filename, user_id))
        mysql.connection.commit()
    finally:
        cur.close()

    return jsonify({"message": "Profile updated"})

@user_bp.route('/profile', methods=['GET'])
def get_profile():
    user_id = session.get('user_id')

    if not user_id:
        return jsonify({"message": "Unauthorized"}), 401

    cur = mysql.connection.cursor()
    cur.execute("SELECT username, profile_image FROM users WHERE id=%s", (user_id,))
    user = cur.fetchone()
    cur.close()

    if not user:
        return jsonify({"message": "User not found"}), 404

    return jsonify({
        "username": user[0],
        "profile_image": user[1] if user[1] else None
    })