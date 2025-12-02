DROP VIEW IF EXISTS books_given_today;
DROP VIEW IF EXISTS themes_with_no_books;
DROP TABLE IF EXISTS subscriptions;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS themes;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS libraries;
DROP TABLE IF EXISTS readers;

CREATE TABLE libraries(
	code integer PRIMARY KEY NOT NULL,
	name text NOT NULL,
	address text UNIQUE NOT NULL,
	UNIQUE (name, address)
);
CREATE TABLE themes(
	code integer PRIMARY KEY NOT NULL,
	name text UNIQUE NOT NULL
);
CREATE TABLE books(
	library_code integer NOT NULL,
	theme_code integer NOT NULL,
	code integer PRIMARY KEY NOT NULL,
	author text NOT NULL,
	name text NOT NULL,
	publisher text NOT NULL,
	publication_adress text NOT NULL,
	FOREIGN KEY (library_code)
		REFERENCES libraries (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE,
	FOREIGN KEY (theme_code)
		REFERENCES themes (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE
);
CREATE TABLE employees(
	library_code integer,
	position text,
	name text,
	passport_series varchar(4)
		CHECK (passport_series GLOB '[0-9][0-9][0-9][0-9]'),
	passport_number varchar(6)
		CHECK (passport_number GLOB '[0-9][0-9][0-9][0-9][0-9][0-9]'),
	PRIMARY KEY (passport_series, passport_number),
	FOREIGN KEY (library_code)
		REFERENCES libraries (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE
);
CREATE TABLE readers(
	code integer PRIMARY KEY NOT NULL,
	name text NOT NULL,
	address text NOT NULL,
	phone_number text NOT NULL
);
CREATE TABLE subscriptions(
	library_code integer NOT NULL,
	book_code integer NOT NULL,
	reader_code integer NOT NULL,
	give_date timestamp NOT NULL,
	return_date timestamp NOT NULL,
	advance integer DEFAULT 0,
	FOREIGN KEY (library_code)
		REFERENCES libraries (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE,
	FOREIGN KEY (book_code)
		REFERENCES books (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE,
	FOREIGN KEY (reader_code)
		REFERENCES readers (code)
		ON DELETE CASCADE
		ON UPDATE CASCADE,
	CONSTRAINT date_check CHECK (
		return_date > give_date
	)
);

CREATE INDEX IF NOT EXISTS idx_books_library_code ON books(library_code);
CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
CREATE INDEX IF NOT EXISTS idx_books_name ON books(name);
CREATE INDEX IF NOT EXISTS idx_books_publisher ON books(publisher);

CREATE INDEX IF NOT EXISTS idx_subscriptions_library_code ON subscriptions(library_code);
CREATE INDEX IF NOT EXISTS idx_subscriptions_book_code ON subscriptions(book_code);
CREATE INDEX IF NOT EXISTS idx_subscriptions_reader_code ON subscriptions(reader_code);
CREATE INDEX IF NOT EXISTS idx_subscriptions_dates ON subscriptions(give_date, return_date);
CREATE INDEX IF NOT EXISTS idx_subscriptions_give_date ON subscriptions(give_date);
CREATE INDEX IF NOT EXISTS idx_subscriptions_return_date ON subscriptions(return_date);

CREATE INDEX IF NOT EXISTS idx_employees_library_code ON employees(library_code);
CREATE INDEX IF NOT EXISTS idx_employees_position ON employees(position);
CREATE INDEX IF NOT EXISTS idx_employees_name ON employees(name);

CREATE INDEX IF NOT EXISTS idx_readers_name ON readers(name);
CREATE INDEX IF NOT EXISTS idx_readers_phone ON readers(phone_number);
CREATE INDEX IF NOT EXISTS idx_readers_address ON readers(address);

CREATE INDEX IF NOT EXISTS idx_books_library_author ON books(library_code, author);
CREATE INDEX IF NOT EXISTS idx_subscriptions_library_reader_date ON subscriptions(library_code, reader_code, give_date);

CREATE VIEW IF NOT EXISTS books_given_today AS
    SELECT
        b.*,
        s.give_date,
        count(*) as count
    FROM books b JOIN subscriptions s on b.code = s.book_code
    GROUP BY b.code, s.give_date
    HAVING strftime('%d', s.give_date) = strftime('%d', 'now');

CREATE VIEW IF NOT EXISTS themes_with_no_books AS
    SELECT * FROM themes WHERE code IN (
        SELECT code from themes
        EXCEPT
        SELECT theme_code from books
    );

CREATE TRIGGER IF NOT EXISTS cascade_library_delete
    BEFORE DELETE ON libraries
    FOR EACH ROW
    BEGIN
        DELETE FROM books WHERE library_code = OLD.code;
END;

CREATE TRIGGER IF NOT EXISTS validate_return_date
    BEFORE INSERT ON subscriptions
    FOR EACH ROW
    WHEN NEW.return_date <= NEW.give_date
    BEGIN
        UPDATE subscriptions
        SET return_date = datetime(NEW.give_date, '+30 days')
        WHERE rowid = NEW.rowid;
END;