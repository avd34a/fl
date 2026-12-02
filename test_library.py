"""Автоматические тесты для программы «Автоматизация библиотеки»."""
import unittest

from library import Library


class TestBooks(unittest.TestCase):
    def setUp(self):
        self.lib = Library()  # чистая база в памяти для каждого теста

    def tearDown(self):
        self.lib.close()

    def test_add_book(self):
        """Вставка: добавленная книга сохраняется в базе"""
        book_id = self.lib.add_book("Война и мир", "Л. Н. Толстой", 1869)
        book = self.lib.get_book(book_id)
        self.assertIsNotNone(book)
        self.assertEqual(book.title, "Война и мир")
        self.assertEqual(book.year, 1869)

    def test_update_book(self):
        """Обновление: изменение года и названия книги"""
        book_id = self.lib.add_book("Идиот", "Ф. М. Достоевский", 1800)
        self.assertTrue(self.lib.update_book(book_id, year=1869))
        book = self.lib.get_book(book_id)
        self.assertEqual(book.year, 1869)
        self.assertEqual(book.title, "Идиот")

    def test_update_missing_book(self):
        """Обновление: несуществующая книга возвращает False"""
        self.assertFalse(self.lib.update_book(999, year=2000))

    def test_delete_book(self):
        """Удаление: после удаления книги её нет в базе"""
        book_id = self.lib.add_book("Преступление и наказание", "Ф. М. Достоевский", 1866)
        self.assertTrue(self.lib.delete_book(book_id))
        self.assertIsNone(self.lib.get_book(book_id))

    def test_delete_missing_book(self):
        """Удаление: несуществующая книга возвращает False"""
        self.assertFalse(self.lib.delete_book(999))

    def test_find_by_title(self):
        """Поиск: по части названия без учёта регистра"""
        self.lib.add_book("Мастер и Маргарита", "М. А. Булгаков", 1967)
        self.lib.add_book("Евгений Онегин", "А. С. Пушкин", 1833)
        found = self.lib.find_books("мастер")
        self.assertEqual([b.title for b in found], ["Мастер и Маргарита"])

    def test_find_by_author(self):
        """Поиск: по автору"""
        self.lib.add_book("Евгений Онегин", "А. С. Пушкин", 1833)
        self.lib.add_book("Капитанская дочка", "А. С. Пушкин", 1836)
        self.lib.add_book("Идиот", "Ф. М. Достоевский", 1869)
        self.assertEqual(len(self.lib.find_books("Пушкин")), 2)

    def test_find_nothing(self):
        """Поиск: ничего не найдено"""
        self.lib.add_book("Идиот", "Ф. М. Достоевский", 1869)
        self.assertEqual(self.lib.find_books("Гоголь"), [])


class TestReadersAndIssues(unittest.TestCase):
    def setUp(self):
        self.lib = Library()
        self.book_id = self.lib.add_book("Война и мир", "Л. Н. Толстой", 1869)
        self.reader_id = self.lib.add_reader("Иванов Иван", "+7 900 000-00-00")

    def tearDown(self):
        self.lib.close()

    def test_add_and_find_reader(self):
        """Читатели: регистрация и поиск читателя"""
        found = self.lib.find_readers("иванов")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].name, "Иванов Иван")

    def test_delete_reader(self):
        """Читатели: удаление читателя"""
        self.assertTrue(self.lib.delete_reader(self.reader_id))
        self.assertEqual(self.lib.find_readers("иванов"), [])

    def test_issue_and_return(self):
        """Выдача: после выдачи книга занята, после возврата снова свободна"""
        self.assertTrue(self.lib.is_available(self.book_id))
        issue_id = self.lib.issue_book(self.book_id, self.reader_id)
        self.assertFalse(self.lib.is_available(self.book_id))
        self.assertTrue(self.lib.return_book(issue_id))
        self.assertTrue(self.lib.is_available(self.book_id))

    def test_cannot_issue_twice(self):
        """Выдача: нельзя выдать одну книгу дважды"""
        self.lib.issue_book(self.book_id, self.reader_id)
        with self.assertRaises(ValueError):
            self.lib.issue_book(self.book_id, self.reader_id)

    def test_issue_missing_book(self):
        """Выдача: нельзя выдать несуществующую книгу"""
        with self.assertRaises(ValueError):
            self.lib.issue_book(999, self.reader_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
