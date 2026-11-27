"""Операции над таблицей (прямоугольной матрицей).

Если в работе №9 у вас уже есть свой table.py — замените этот файл им
(main.py использует только row_sums и column_sums).
"""


def row_sums(matrix):
    """Суммы по строкам."""
    return [sum(row) for row in matrix]


def column_sums(matrix):
    """Суммы по столбцам."""
    return [sum(column) for column in zip(*matrix)]
