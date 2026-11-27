"""Основная программа: чтение matrix.txt и запись report.txt.

Запуск:
    python main.py         # построить отчёт по matrix.txt
    python main.py size    # демонстрация надёжного ввода размера
"""
import sys
from pathlib import Path

from files_lab import read_matrix, selected_sum
from table import column_sums, row_sums


def read_positive_integer(prompt="Введите размер: "):
    """Повторяет ввод, пока не получено целое число больше нуля."""
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("Ошибка: не целое число")
        else:
            if number > 0:
                return number
            print("Ошибка: число должно быть больше нуля")


def build_report(matrix):
    """Формирует текст отчёта целиком (до какой-либо записи в файл)."""
    rows = " ".join(str(value) for value in row_sums(matrix))
    cols = " ".join(str(value) for value in column_sums(matrix))
    return (
        f"Суммы строк: {rows}\n"
        f"Суммы столбцов: {cols}\n"
        f"Результат варианта: {selected_sum(matrix)}\n"
    )


def main(folder=None):
    """Возвращает 0 при успехе и 1 при любой ошибке."""
    folder = Path(__file__).resolve().parent if folder is None else Path(folder)
    source = folder / "matrix.txt"
    report = folder / "report.txt"

    # 1. Чтение и проверка входа. report.txt здесь не трогаем.
    try:
        matrix = read_matrix(source)
        text = build_report(matrix)
    except FileNotFoundError:
        print(f"Ошибка: файл {source.name} не найден")
        return 1
    except UnicodeError:  # подкласс ValueError, поэтому раньше него
        print(f"Ошибка кодировки: {source.name} должен быть в UTF-8")
        return 1
    except ValueError as error:
        print(f"Ошибка формата: {error}")
        return 1
    except OSError as error:
        print(f"Ошибка доступа к файлу {source.name}: {error}")
        return 1

    # 2. Все данные верны — только теперь открываем отчёт на запись.
    try:
        with open(report, "w", encoding="utf-8") as file:
            file.write(text)
    except OSError as error:
        print(f"Ошибка записи {report.name}: {error}")
        return 1

    print(f"Отчёт записан: {report.name}")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["size"]:
        print("Размер:", read_positive_integer())
    else:
        sys.exit(main())
