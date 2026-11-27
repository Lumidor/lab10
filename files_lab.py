"""Чтение матрицы из текстового файла и вычисление по индивидуальному варианту."""
import re

# Только ASCII-цифры: int() принял бы и "1_0", и цифры других алфавитов.
_INT_RE = re.compile(r"[+-]?[0-9]+")


def _parse_int(token, line_no, what):
    if not _INT_RE.fullmatch(token):
        raise ValueError(
            f"Строка {line_no}: {what} «{token}» не является целым числом"
        )
    return int(token)


def read_matrix(path):
    """Читает матрицу из файла (UTF-8) и возвращает список списков целых чисел.

    Формат: первая строка — количество строк и столбцов (положительные целые),
    далее ровно столько строк по столько целых чисел. Пустые и лишние строки —
    ошибка; один перевод строки после последней строки данных допустим.

    Файл открывается только на чтение. При неверном формате выбрасывается
    ValueError с пояснением и номером строки; отсутствие файла и ошибки доступа
    (FileNotFoundError, OSError) и ошибки кодировки (UnicodeError) не
    перехватываются — их обрабатывает вызывающий код.
    """
    with open(path, "r", encoding="utf-8") as file:
        text = file.read()

    if text == "":
        raise ValueError("Файл пуст: нет строки заголовка")

    lines = text.split("\n")
    if lines[-1] == "":  # единственный допустимый перевод строки в конце
        lines.pop()

    header = lines[0].split()
    if len(header) != 2:
        raise ValueError(
            "Строка 1: заголовок должен содержать два числа — "
            "количество строк и столбцов"
        )
    rows = _parse_int(header[0], 1, "количество строк")
    cols = _parse_int(header[1], 1, "количество столбцов")
    if rows <= 0 or cols <= 0:
        raise ValueError("Строка 1: размеры матрицы должны быть больше нуля")

    matrix = []
    for line_no, line in enumerate(lines[1:], start=2):
        if line.strip() == "":
            raise ValueError(f"Строка {line_no}: пустая строка недопустима")
        if len(matrix) == rows:
            raise ValueError(
                f"Строка {line_no}: лишняя строка данных, "
                f"ожидалось строк: {rows}"
            )
        tokens = line.split()
        if len(tokens) != cols:
            raise ValueError(
                f"Строка {line_no}: ожидалось чисел: {cols}, найдено: {len(tokens)}"
            )
        matrix.append([_parse_int(token, line_no, "значение") for token in tokens])

    if len(matrix) < rows:
        raise ValueError(
            f"Недостаточно строк данных: ожидалось {rows}, найдено {len(matrix)}"
        )
    return matrix


def selected_sum(matrix):
    """Вариант 1: сумма положительных элементов матрицы (нет таких — 0)."""
    return sum(value for row in matrix for value in row if value > 0)
