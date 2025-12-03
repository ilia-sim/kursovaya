from flask import render_template, request, redirect, url_for, flash, Blueprint
from .db import *

bp = Blueprint('readers', __name__, url_prefix='/readers')


@bp.route('/')
def readers():
    conn = get_db()
    readers = conn.execute('SELECT * FROM readers ORDER BY name').fetchall()
    conn.close()
    return render_template('readers.html', readers=readers)


@bp.route('/add', methods=['GET', 'POST'])
def add_reader():
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        address = request.form['address']
        phone_number = request.form['phone_number']

        try:
            conn = get_db()
            conn.execute('''
                INSERT INTO readers (code, name, address, phone_number) 
                VALUES (?, ?, ?, ?)
            ''', (code, name, address, phone_number))
            conn.commit()
            conn.close()
            flash('Читатель успешно добавлен!', 'success')
            return redirect(url_for('readers.readers'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_reader.html')


@bp.route('/<int:code>/delete', methods=['POST'])
def delete_reader(code):
    conn = get_db()
    conn.execute('DELETE FROM readers WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Читатель успешно удален!', 'success')
    return redirect(url_for('readers.readers'))