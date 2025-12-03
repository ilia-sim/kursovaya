from flask import render_template, Blueprint
from .db import *

bp = Blueprint('reports', __name__, url_prefix='/reports')


@bp.route('/books_given_today')
def books_given_today():
    conn = get_db()
    books = conn.execute('SELECT * FROM books_given_today').fetchall()
    conn.close()
    return render_template('books_given_today.html', books=books)


@bp.route('/themes_with_no_books')
def themes_with_no_books():
    conn = get_db()
    themes = conn.execute('SELECT * FROM themes_with_no_books').fetchall()
    conn.close()
    return render_template('themes_with_no_books.html', themes=themes)
