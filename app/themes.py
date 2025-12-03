from flask import render_template, request, redirect, url_for, flash, Blueprint
from .db import *

bp = Blueprint('themes', __name__, url_prefix='/themes')


@bp.route('/')
def themes():
    conn = get_db()
    themes = conn.execute('SELECT * FROM themes ORDER BY name').fetchall()
    conn.close()
    return render_template('themes.html', themes=themes)


@bp.route('/add', methods=['GET', 'POST'])
def add_theme():
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']

        try:
            conn = get_db()
            conn.execute('INSERT INTO themes (code, name) VALUES (?, ?)',
                         (code, name))
            conn.commit()
            conn.close()
            flash('Тема успешно добавлена!', 'success')
            return redirect(url_for('themes.themes'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_theme.html')


@bp.route('/<int:code>/delete', methods=['POST'])
def delete_theme(code):
    conn = get_db()
    conn.execute('DELETE FROM themes WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Тема успешно удалена!', 'success')
    return redirect(url_for('themes.themes'))