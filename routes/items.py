from flask import Blueprint, request, jsonify, session
from models.db import mysql
import os
from werkzeug.utils import secure_filename
from flask import current_app

movies_bp = Blueprint('movie', __name__)

# CREATE
@movies_bp.route('/', methods=['POST'])
def create_movie():
    user_id = session.get('user_id')

    file = request.files['image']
    filename = secure_filename(file.filename)
    file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))

    title = request.form['title']
    genre = request.form['genre']

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO movie(title,genre,image,user_id)
        VALUES(%s,%s,%s,%s)
    """, (title, genre, filename, user_id))
    mysql.connection.commit()

    return jsonify({"message": "Movie created"})


# READ
@movies_bp.route('/', methods=['GET'])
def get_movie():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM movie")
    movies = cur.fetchall()

    return jsonify(movies)


# DELETE
@movies_bp.route('/<int:id>', methods=['DELETE'])
def delete_movie(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM movie WHERE id=%s", (id,))
    mysql.connection.commit()

    return jsonify({"message": "Deleted"})

@movies_bp.route('/<int:id>', methods=['PUT'])
def update_movie(id):
    user_id = session.get('user_id')
    title = request.form['title']
    genre = request.form['genre']

    cur = mysql.connection.cursor()

    # Check if a new image was uploaded
    if 'image' in request.files:
        file = request.files['image']
        filename = secure_filename(file.filename)
        file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        cur.execute("""
            UPDATE movie
            SET title=%s, genre=%s, image=%s
            WHERE id=%s AND user_id=%s
        """, (title, genre, filename, id, user_id))
    else:
        cur.execute("""
            UPDATE movie
            SET title=%s, genre=%s
            WHERE id=%s AND user_id=%s
        """, (title, genre, id, user_id))

    mysql.connection.commit()
    return jsonify({"message": "Movie updated"})