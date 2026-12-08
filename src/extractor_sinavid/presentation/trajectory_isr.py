"""Proyeccion de ISR mensual RUSP; no modifica la trayectoria conciliada."""
from datetime import date
from decimal import DecimalException

from ..calculadora_isr import calcular_isr
from ..reconciliation.models import HEADERS, Trajectory


ISR_HEADERS = ("ISR mensual estimado", "Sueldo neto RUSP estimado",
               "Fecha base ISR", "Estado cálculo ISR")
OUTPUT_HEADERS = HEADERS + ISR_HEADERS
_SALARY = HEADERS.index("Sueldo")
_CONCEPT = HEADERS.index("Concepto sueldo")
_END = HEADERS.index("F-Fin")


def _isr_columns(row: tuple, cutoff: date) -> tuple:
    concept = row[_CONCEPT]
    if concept == "RUSP: incompleto":
        return None, None, None, "Sin cálculo: sueldo RUSP incompleto"
    if concept != "RUSP: sueldo base + compensación":
        return None, None, None, "No aplica"
    if row[_SALARY] is None:
        return None, None, None, "Sin cálculo: sueldo RUSP incompleto"

    end = row[_END]
    # El motor usa este marcador cuando el tramo abierto llega al corte.
    payment_date = cutoff if end == "A LA FECHA" else end
    if not isinstance(payment_date, date):
        return None, None, None, "Sin cálculo: F-Fin inválida"
    try:
        result = calcular_isr(ingreso=row[_SALARY], fecha=payment_date,
                              periodo="MENSUAL")
    except (ValueError, DecimalException) as exc:
        return None, None, payment_date, f"Sin cálculo: {exc}"
    status = ("Estimado; A LA FECHA usa corte de cálculo"
              if end == "A LA FECHA" else "Estimado")
    return result["isr_retener"], result["neto_solo_isr"], payment_date, status


def rows_with_isr(trajectory: Trajectory) -> tuple[tuple, ...]:
    """Conserva todas las columnas de origen; agrega solo datos de presentación."""
    return tuple((*row, *_isr_columns(row, trajectory.cutoff))
                 for row in trajectory.rows)
