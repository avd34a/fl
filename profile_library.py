"""Профилирование программы «Автоматизация библиотеки»:
время работы, загрузка процессора, использование памяти, узкие места."""
import cProfile
import io
import os
import pstats
import resource
import tempfile
import time
import tracemalloc

from library import Library

N = 2000  # количество книг в тесте


def make_data(n):
    return [(f"Книга {i}", f"Автор {i % 500}", 1900 + i % 120) for i in range(n)]


def new_library():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    return Library(path), path


def scenario_insert_one_by_one():
    lib, path = new_library()
    for item in make_data(N):
        lib.add_book(*item)
    lib.close()
    os.remove(path)


def scenario_insert_bulk():
    lib, path = new_library()
    lib.add_books(make_data(N))
    lib.close()
    os.remove(path)


def scenario_search():
    lib, path = new_library()
    lib.add_books(make_data(N))
    for i in range(100):
        lib.find_books(f"автор {i}")
    lib.close()
    os.remove(path)


def measure(label, func):
    t0, c0 = time.perf_counter(), time.process_time()
    func()
    wall, cpu = time.perf_counter() - t0, time.process_time() - c0
    load = 100 * cpu / wall if wall else 0
    print(f"{label:<42} время {wall:7.3f} с | CPU {cpu:7.3f} с | загрузка CPU {load:5.1f}%")
    return wall


def measure_memory(label, func):
    tracemalloc.start()
    func()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label:<42} пик памяти Python {peak / 1024 / 1024:6.2f} МБ")


def main():
    print(f"=== Профилирование: {N} книг ===\n")
    print("1. Время и процессор")
    t1 = measure("Вставка по одной (commit на каждую)", scenario_insert_one_by_one)
    t2 = measure("Пакетная вставка (одна транзакция)", scenario_insert_bulk)
    measure("Поиск (100 запросов)", scenario_search)
    if t2 > 0:
        print(f"\nПакетная вставка быстрее в {t1 / t2:.1f} раз\n")

    print("2. Память")
    measure_memory("Вставка по одной", scenario_insert_one_by_one)
    measure_memory("Пакетная вставка", scenario_insert_bulk)
    measure_memory("Поиск (100 запросов)", scenario_search)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"Максимум оперативной памяти процесса: {rss:.1f} МБ\n")

    print("3. Узкие места: вставка по одной, самые «дорогие» функции")
    pr = cProfile.Profile()
    pr.enable()
    scenario_insert_one_by_one()
    pr.disable()
    s = io.StringIO()
    pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(8)
    print(s.getvalue())

    print("4. Узкие места: поиск, самые «дорогие» функции")
    pr = cProfile.Profile()
    pr.enable()
    scenario_search()
    pr.disable()
    s = io.StringIO()
    pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(8)
    print(s.getvalue())


if __name__ == "__main__":
    main()
