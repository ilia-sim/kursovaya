import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
DATABASE = 'library.db'


def get_db_connection():
    """Создание соединения с базой данных"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Инициализация базы данных с исходной схемой"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Чтение SQL файла или выполнение SQL кода
    with open("schema.sql", 'r', encoding='utf-8') as f:
        sql_code = f.read()

    cursor.executescript(sql_code)

    conn.commit()
    conn.close()


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


# === Библиотеки ===
@app.route('/libraries')
def libraries():
    """Список библиотек"""
    conn = get_db_connection()
    libraries = conn.execute('SELECT * FROM libraries ORDER BY name').fetchall()
    conn.close()
    return render_template('libraries.html', libraries=libraries)


@app.route('/library/add', methods=['GET', 'POST'])
def add_library():
    """Добавление библиотеки"""
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        address = request.form['address']

        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO libraries (code, name, address) VALUES (?, ?, ?)',
                         (code, name, address))
            conn.commit()
            conn.close()
            flash('Библиотека успешно добавлена!', 'success')
            return redirect(url_for('libraries'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_library.html')


@app.route('/library/<int:code>/delete', methods=['POST'])
def delete_library(code):
    """Удаление библиотеки"""
    conn = get_db_connection()
    conn.execute('DELETE FROM libraries WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Библиотека успешно удалена!', 'success')
    return redirect(url_for('libraries'))


# === Темы ===
@app.route('/themes')
def themes():
    """Список тем"""
    conn = get_db_connection()
    themes = conn.execute('SELECT * FROM themes ORDER BY name').fetchall()
    conn.close()
    return render_template('themes.html', themes=themes)


@app.route('/theme/add', methods=['GET', 'POST'])
def add_theme():
    """Добавление темы"""
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']

        try:
            conn = get_db_connection()
            conn.execute('INSERT INTO themes (code, name) VALUES (?, ?)',
                         (code, name))
            conn.commit()
            conn.close()
            flash('Тема успешно добавлена!', 'success')
            return redirect(url_for('themes'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_theme.html')


@app.route('/theme/<int:code>/delete', methods=['POST'])
def delete_theme(code):
    """Удаление темы"""
    conn = get_db_connection()
    conn.execute('DELETE FROM themes WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Тема успешно удалена!', 'success')
    return redirect(url_for('themes'))


# === Книги ===
@app.route('/books')
def books():
    """Список книг"""
    conn = get_db_connection()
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


@app.route('/book/add', methods=['GET', 'POST'])
def add_book():
    """Добавление книги"""
    conn = get_db_connection()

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
            return redirect(url_for('books'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')
        except Exception as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    libraries = conn.execute('SELECT code, name FROM libraries').fetchall()
    themes = conn.execute('SELECT code, name FROM themes').fetchall()
    conn.close()

    return render_template('add_book.html', libraries=libraries, themes=themes)


@app.route('/book/<int:code>/delete', methods=['POST'])
def delete_book(code):
    """Удаление книги"""
    conn = get_db_connection()
    conn.execute('DELETE FROM books WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Книга успешно удалена!', 'success')
    return redirect(url_for('books'))


# === Читатели ===
@app.route('/readers')
def readers():
    """Список читателей"""
    conn = get_db_connection()
    readers = conn.execute('SELECT * FROM readers ORDER BY name').fetchall()
    conn.close()
    return render_template('readers.html', readers=readers)


@app.route('/reader/add', methods=['GET', 'POST'])
def add_reader():
    """Добавление читателя"""
    if request.method == 'POST':
        code = request.form['code']
        name = request.form['name']
        address = request.form['address']
        phone_number = request.form['phone_number']

        try:
            conn = get_db_connection()
            conn.execute('''
                INSERT INTO readers (code, name, address, phone_number) 
                VALUES (?, ?, ?, ?)
            ''', (code, name, address, phone_number))
            conn.commit()
            conn.close()
            flash('Читатель успешно добавлен!', 'success')
            return redirect(url_for('readers'))
        except sqlite3.IntegrityError as e:
            flash(f'Ошибка: {str(e)}', 'danger')

    return render_template('add_reader.html')


@app.route('/reader/<int:code>/delete', methods=['POST'])
def delete_reader(code):
    """Удаление читателя"""
    conn = get_db_connection()
    conn.execute('DELETE FROM readers WHERE code = ?', (code,))
    conn.commit()
    conn.close()
    flash('Читатель успешно удален!', 'success')
    return redirect(url_for('readers'))


# === Подписки ===
@app.route('/subscriptions')
def subscriptions():
    """Список подписок"""
    conn = get_db_connection()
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


@app.route('/subscription/add', methods=['GET', 'POST'])
def add_subscription():
    """Добавление подписки"""
    conn = get_db_connection()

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
            return redirect(url_for('subscriptions'))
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


# === Отчеты ===
@app.route('/reports/books_given_today')
def books_given_today():
    """Книги, выданные сегодня"""
    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books_given_today').fetchall()
    conn.close()
    return render_template('books_given_today.html', books=books)


@app.route('/reports/themes_with_no_books')
def themes_with_no_books():
    """Темы без книг"""
    conn = get_db_connection()
    themes = conn.execute('SELECT * FROM themes_with_no_books').fetchall()
    conn.close()
    return render_template('themes_with_no_books.html', themes=themes)


# === API для поиска ===
@app.route('/api/search/books')
def search_books():
    """Поиск книг"""
    query = request.args.get('q', '')
    conn = get_db_connection()

    books = conn.execute('''
        SELECT b.*, l.name as library_name, t.name as theme_name 
        FROM books b 
        LEFT JOIN libraries l ON b.library_code = l.code
        LEFT JOIN themes t ON b.theme_code = t.code
        WHERE b.name LIKE ? OR b.author LIKE ?
        ORDER BY b.name
        LIMIT 20
    ''', (f'%{query}%', f'%{query}%')).fetchall()

    result = []
    for book in books:
        result.append({
            'code': book['code'],
            'name': book['name'],
            'author': book['author'],
            'library': book['library_name'],
            'theme': book['theme_name']
        })

    conn.close()
    return jsonify(result)


if __name__ == '__main__':
    # Инициализация БД при первом запуске
    if not os.path.exists(DATABASE):
        init_db()
        print("База данных создана и инициализирована")

    app.run(debug=True)
