from flask import render_template, request, redirect, url_for, flash, Blueprint
from .db import *

bp = Blueprint('libraries', __name__, url_prefix='/libraries')


@bp.route('/')
def libraries():
    conn = get_db()
    libraries = conn.execute('SELECT * FROM libraries ORDER BY name').fetchall()
    conn.close()
    return render_template('libraries.html', libraries=libraries)


@bp.route('/add', methods=['GET', 'POST'])
def add_library():
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        address = request.form['address']

        try:
            conn = get_db()
            conn.execute('INSERT INTO libraries (code, name, address) VALUES (?, ?, ?)',
                         (code, name, address))
            conn.commit()
            conn.close()
            flash('Библиотека успешно добавлена!', 'success')
            return redirect(url_for('libraries.libraries'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_library.html')


@bp.route('/<int:code>/delete', methods=['POST'])
def delete_library(code):
    conn = get_db()
    conn.execute('DELETE FROM libraries WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Библиотека успешно удалена!', 'success')
    return redirect(url_for('libraries.libraries'))