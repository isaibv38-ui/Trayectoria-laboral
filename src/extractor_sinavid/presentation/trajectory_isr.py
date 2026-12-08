"""Agrega el sueldo neto RUSP a la presentación sin alterar la trayectoria."""
from datetime import date
from decimal import Decimal, DecimalException

from ..calculadora_isr import calcular_isr
from ..reconciliation.models import HEADERS, Trajectory

_SALARY = HEADERS.index("Sueldo")
_CONCEPT = HEADERS.index("Concepto sueldo")
_END = HEADERS.index("F-Fin")
_INSERT = _SALARY + 1
OUTPUT_HEADERS = HEADERS[:_INSERT] + ("Sueldo neto",) + HEADERS[_INSERT:]


def _net_salary(row: tuple) -> Decimal | None:
    if row[_CONCEPT] != "RUSP: sueldo base + compensación":
        return None
    salary, end = row[_SALARY], row[_END]
    if salary is None or not isinstance(end, date):
        return None
    try:
        return calcular_isr(ingreso=salary, fecha=end,
                           periodo="MENSUAL")["neto_solo_isr"]
    except (ValueError, DecimalException):
        # Sin importe válido o tarifa histórica, no inventar un neto.
        return None


def rows_with_isr(trajectory: Trajectory) -> tuple[tuple, ...]:
    """Inserta una sola columna; preserva cada valor original y su orden."""
    return tuple(row[:_INSERT] + (_net_salary(row),) + row[_INSERT:]
                 for row in trajectory.rows)
