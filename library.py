"""Учебная программа «Автоматизация библиотеки»: книги, читатели, выдача книг."""
import sqlite3


class Book:
    """Книга."""

    def __init__(self, book_id, title, author, year):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year = year

    def __repr__(self):
        return f"Book({self.book_id}, {self.title!r}, {self.author!r}, {self.year})"


class Reader:
    """Читатель."""

    def __init__(self, reader_id, name, phone):
        self.reader_id = reader_id
        self.name = name
        self.phone = phone

    def __repr__(self):
        return f"Reader({self.reader_id}, {self.name!r}, {self.phone!r})"


class Library:
    """Библиотека: работа с базой данных (SQLite)."""

    def __init__(self, path=":memory:"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS books ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL, author TEXT NOT NULL, year INTEGER)"
        )
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS readers ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "name TEXT NOT NULL, phone TEXT)"
        )
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS issues ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "book_id INTEGER NOT NULL, reader_id INTEGER NOT NULL, "
            "returned INTEGER NOT NULL DEFAULT 0)"
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

    # ---------- книги ----------
    def add_book(self, title, author, year):
        """Добавить книгу, вернуть её номер."""
        cur = self.conn.execute(
            "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
            (title, author, year),
        )
        self.conn.commit()
        return cur.lastrowid

    def add_books(self, items):
        """Пакетное добавление книг одной транзакцией (список кортежей)."""
        with self.conn:
            self.conn.executemany(
                "INSERT INTO books (title, author, year) VALUES (?, ?, ?)", items
            )

    def get_book(self, book_id):
        row = self.conn.execute(
            "SELECT id, title, author, year FROM books WHERE id = ?", (book_id,)
        ).fetchone()
        return Book(*row) if row else None

    def update_book(self, book_id, title=None, author=None, year=None):
        """Изменить данные книги. Вернуть True, если книга найдена."""
        book = self.get_book(book_id)
        if book is None:
            return False
        self.conn.execute(
            "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
            (
                title if title is not None else book.title,
                author if author is not None else book.author,
                year if year is not None else book.year,
                book_id,
            ),
        )
        self.conn.commit()
        return True

    def delete_book(self, book_id):
        """Удалить книгу. Вернуть True, если она была."""
        cur = self.conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def find_books(self, text):
        """Поиск по названию или автору без учёта регистра."""
        text = text.lower()
        rows = self.conn.execute("SELECT id, title, author, year FROM books").fetchall()
        return [Book(*r) for r in rows if text in r[1].lower() or text in r[2].lower()]

    # ---------- читатели ----------
    def add_reader(self, name, phone=""):
        cur = self.conn.execute(
            "INSERT INTO readers (name, phone) VALUES (?, ?)", (name, phone)
        )
        self.conn.commit()
        return cur.lastrowid

    def find_readers(self, text):
        text = text.lower()
        rows = self.conn.execute("SELECT id, name, phone FROM readers").fetchall()
        return [Reader(*r) for r in rows if text in r[1].lower()]

    def delete_reader(self, reader_id):
        cur = self.conn.execute("DELETE FROM readers WHERE id = ?", (reader_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ---------- выдача книг ----------
    def is_available(self, book_id):
        """Книга свободна, если нет невозвращённых выдач."""
        n = self.conn.execute(
            "SELECT COUNT(*) FROM issues WHERE book_id = ? AND returned = 0",
            (book_id,),
        ).fetchone()[0]
        return n == 0

    def issue_book(self, book_id, reader_id):
        """Выдать книгу читателю, вернуть номер выдачи."""
        if self.get_book(book_id) is None:
            raise ValueError("Книга не найдена")
        if not self.is_available(book_id):
            raise ValueError("Книга уже выдана")
        cur = self.conn.execute(
            "INSERT INTO issues (book_id, reader_id) VALUES (?, ?)",
            (book_id, reader_id),
        )
        self.conn.commit()
        return cur.lastrowid

    def return_book(self, issue_id):
        """Принять книгу. Вернуть True, если выдача была открыта."""
        cur = self.conn.execute(
            "UPDATE issues SET returned = 1 WHERE id = ? AND returned = 0",
            (issue_id,),
        )
        self.conn.commit()
        return cur.rowcount > 0
