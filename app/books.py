from flask import render_template, request, redirect, url_for, flash, Blueprint
from .db import *

bp = Blueprint('books', __name__, url_prefix='/books')


@bp.route('/')
def books():
    conn = get_db()
    books = conn.execute('''
        SELECT b.*, l.name as library_name, t.name as theme_name 
        FROM books b 
        LEFT JOIN libraries l ON b.library_code = l.code
        LEFT JOIN themes t ON b.theme_code = t.code
        ORDER BY b.name
    ''').fetchall()

    libraries = conn.execute('SELECT code, name FROM libraries').fetchall()
    themes = conn.execute('SELECT code, name FROM themes').fetchall()
    conn.close()

    return render_template('books.html', books=books, libraries=libraries, themes=themes)


@bp.route('/add', methods=['GET', 'POST'])
def add_book():
    conn = get_db()

    if request.method == 'POST':
        library_code = request.form['library_code']
        theme_code = request.form['theme_code']
        code = request.form['code']
        author = request.form['author']
        name = request.form['name']
        publisher = request.form['publisher']
        publication_adress = request.form['publication_adress']

        try:
            conn.execute('''
                INSERT INTO books (library_code, theme_code, code, author, name, publisher, publication_adress) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (library_code, theme_code, code, author, name, publisher, publication_adress))
            conn.commit()
            flash('Книга успешно добавлена!', 'success')
            return redirect(url_for('books.books'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')
        except Exception as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    libraries = conn.execute('SELECT code, name FROM libraries').fetchall()
    themes = conn.execute('SELECT code, name FROM themes').fetchall()
    conn.close()

    return render_template('add_book.html', libraries=libraries, themes=themes)


@bp.route('/<int:code>/delete', methods=['POST'])
def delete_book(code):
    conn = get_db()
    conn.execute('DELETE FROM books WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Книга успешно удалена!', 'success')
    return redirect(url_for('books.books'))
