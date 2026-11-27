import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from files_lab import read_matrix, selected_sum
from main import main, read_positive_integer


def check_matrix(content, expected):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "matrix.txt"
        path.write_text(content, encoding="utf-8")
        assert read_matrix(path) == expected, content


def check_value_error(content, line=None):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "matrix.txt"
        path.write_text(content, encoding="utf-8")
        try:
            read_matrix(path)
        except ValueError as error:
            if line is not None:
                assert f"Строка {line}" in str(error), str(error)
        else:
            assert False, "Ошибка не обнаружена"


# --- read_matrix: корректные данные ---
check_matrix("1 2\n7 -1\n", [[7, -1]])
check_matrix("2 3\n1 -2 3\n4 0 -6\n", [[1, -2, 3], [4, 0, -6]])
check_matrix("1 1\n0", [[0]])          # без перевода строки в конце
check_matrix("1 1\n0\n", [[0]])
check_matrix("1 1\r\n5\r\n", [[5]])    # Windows-переводы строк

# --- read_matrix: ошибки формата ---
check_value_error("")                   # пустой файл
check_value_error("\n")                 # только перевод строки
check_value_error("0 3\n")              # неверный заголовок
check_value_error("-1 2\n1 2\n", 1)
check_value_error("2\n1 2\n", 1)        # в заголовке одно число
check_value_error("a 2\n1 2\n", 1)
check_value_error("1 2\n1\n", 2)        # мало чисел в строке
check_value_error("1 2\n1 x\n", 2)      # нечисловая ячейка
check_value_error("1 2\n1 2.5\n", 2)
check_value_error("1 1\n1_0\n", 2)      # int() принял бы, мы — нет
check_value_error("1 1\n0\n1\n", 3)     # лишняя строка данных
check_value_error("1 1\n0\n\n", 3)      # лишняя пустая строка в конце
check_value_error("2 1\n1\n\n2\n", 3)   # пустая строка внутри
check_value_error("2 1\n1\n")           # не хватает строк

# --- отсутствующий путь ---
with TemporaryDirectory() as directory:
    try:
        read_matrix(Path(directory) / "none.txt")
    except FileNotFoundError:
        pass
    else:
        assert False, "Ошибка не обнаружена"

# --- selected_sum (вариант 1: положительные элементы) ---
assert selected_sum([[1, -2, 3], [4, 0, -6]]) == 8
assert selected_sum([[-1, -2]]) == 0
assert selected_sum([[5]]) == 5      # матрица 1×1 — элемент один раз
assert selected_sum([[0]]) == 0

# --- read_positive_integer: abc, 0, -2, 3 ---
buffer = io.StringIO()
with patch("builtins.input", side_effect=["abc", "0", "-2", "3"]):
    with redirect_stdout(buffer):
        assert read_positive_integer() == 3
messages = buffer.getvalue().splitlines()
assert messages == [
    "Ошибка: не целое число",
    "Ошибка: число должно быть больше нуля",
    "Ошибка: число должно быть больше нуля",
], messages


# --- main: отчёт и сохранность старого report.txt ---
def run_main(directory, quiet=True):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(directory)
    return code, buffer.getvalue()


with TemporaryDirectory() as directory:
    folder = Path(directory)
    (folder / "matrix.txt").write_text("2 3\n1 -2 3\n4 0 -6\n", encoding="utf-8")
    code, _ = run_main(folder)
    assert code == 0
    assert (folder / "report.txt").read_text(encoding="utf-8") == (
        "Суммы строк: 2 -2\nСуммы столбцов: 5 -2 -3\nРезультат варианта: 8\n"
    )

for bad in (b"2 2\n1 2\n", b"\xff\xfe\x00", None):  # формат, кодировка, нет файла
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        (folder / "report.txt").write_text("СТАРЫЙ ОТЧЁТ\n", encoding="utf-8")
        if bad is not None:
            (folder / "matrix.txt").write_bytes(bad)
        code, output = run_main(folder)
        assert code == 1 and output.startswith("Ошибка"), output
        assert (folder / "report.txt").read_text(encoding="utf-8") == "СТАРЫЙ ОТЧЁТ\n"

print("Проверка чтения пройдена")
