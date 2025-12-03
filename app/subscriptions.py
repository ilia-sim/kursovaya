from flask import render_template, request, redirect, url_for, flash, Blueprint
from .db import *

bp = Blueprint('subscriptions', __name__, url_prefix='/subscriptions')


@bp.route('/')
def subscriptions():
    conn = get_db()
    subscriptions = conn.execute('''
        SELECT s.*, 
               l.name as library_name,
               b.name as book_name,
               r.name as reader_name
        FROM subscriptions s
        LEFT JOIN libraries l ON s.library_code = l.code
        LEFT JOIN books b ON s.book_code = b.code
        LEFT JOIN readers r ON s.reader_code = r.code
        ORDER BY s.give_date DESC
    ''').fetchall()

    libraries = conn.execute('SELECT code, name FROM libraries').fetchall()
    books = conn.execute('SELECT code, name FROM books').fetchall()
    readers = conn.execute('SELECT code, name FROM readers').fetchall()
    conn.close()

    return render_template('subscriptions.html',
                           subscriptions=subscriptions,
                           libraries=libraries,
                           books=books,
                           readers=readers)


@bp.route('/add', methods=['GET', 'POST'])
def add_subscription():
    conn = get_db()

    if request.method == 'POST':
        library_code = request.form['library_code']
        book_code = request.form['book_code']
        reader_code = request.form['reader_code']
        give_date = request.form['give_date']
        return_date = request.form['return_date']
        advance = request.form.get('advance', 0)

        try:
            conn.execute('''
                INSERT INTO subscriptions (library_code, book_code, reader_code, give_date, return_date, advance) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (library_code, book_code, reader_code, give_date, return_date, advance))
            conn.commit()
            flash('Подписка успешно добавлена!', 'success')
            return redirect(url_for('subscriptions.subscriptions'))
        except Exception as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    libraries = conn.execute('SELECT code, name FROM libraries').fetchall()
    books = conn.execute('SELECT code, name FROM books').fetchall()
    readers = conn.execute('SELECT code, name FROM readers').fetchall()
    conn.close()

    return render_template('add_subscription.html',
                           libraries=libraries,
                           books=books,
                           readers=readers)
