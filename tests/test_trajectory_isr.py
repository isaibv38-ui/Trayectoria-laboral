from datetime import date
from decimal import Decimal
import unittest

# Incluye también las pruebas del módulo fiscal original en unittest discover.
from extractor_sinavid.calculadora_isr import PruebasISR, calcular_isr
from extractor_sinavid.presentation.trajectory_isr import OUTPUT_HEADERS, rows_with_isr
from extractor_sinavid.reconciliation.models import HEADERS, Trajectory


def row(salary=Decimal("30000.00"), end=date(2026, 12, 15),
        concept="RUSP: sueldo base + compensación", source="RUSP"):
    values = {"ID": "T1", "F-Ini": date(2014, 1, 1), "F-Fin": end,
              "Sueldo": salary, "Concepto sueldo": concept, "Fuente(s)": source}
    return tuple(values.get(header) for header in HEADERS)


def trajectory(*rows, cutoff=date(2026, 12, 31)):
    return Trajectory(rows, (), (), (), cutoff)


class TrajectoryISR(unittest.TestCase):
    def test_rusp_monthly_preserves_original(self):
        original = row()
        value = trajectory(original)
        result, = rows_with_isr(value)
        self.assertEqual(result[:len(HEADERS)], original)
        self.assertEqual(value.rows, (original,))
        self.assertEqual(len(result), len(OUTPUT_HEADERS))
        self.assertEqual(result[-4:], (Decimal("4519.65"), Decimal("25480.35"),
                                       date(2026, 12, 15), "Estimado"))

    def test_combined_sources_uses_rusp_salary(self):
        result, = rows_with_isr(trajectory(row(source="SINAVID / RUSP")))
        self.assertEqual(result[-4], Decimal("4519.65"))

    def test_sinavid_and_incomplete(self):
        values = trajectory(row(concept="SINAVID: sueldo básico cotizable", source="SINAVID"),
                            row(None, concept="RUSP: incompleto"))
        sinavid, incomplete = rows_with_isr(values)
        self.assertEqual(sinavid[-4:], (None, None, None, "No aplica"))
        self.assertEqual(incomplete[-4:-1], (None, None, None))
        self.assertIn("incompleto", incomplete[-1])

    def test_uses_f_fin_not_start_or_cutoff(self):
        for end in (date(2018, 12, 31), date(2024, 4, 30), date(2024, 5, 1),
                    date(2026, 1, 15), date(2026, 2, 15)):
            with self.subTest(end=end):
                original = row(Decimal("5000.00"), end)
                result, = rows_with_isr(trajectory(original))
                expected = calcular_isr(original[HEADERS.index("Sueldo")], end, "MENSUAL")
                self.assertEqual(result[-4:-1], (expected["isr_retener"],
                                                expected["neto_solo_isr"], end))

    def test_open_uses_cutoff_without_changing_display(self):
        original = row(end="A LA FECHA")
        cutoff = date(2025, 12, 31)
        result, = rows_with_isr(trajectory(original, cutoff=cutoff))
        self.assertEqual(result[:len(HEADERS)], original)
        self.assertEqual(result[-2], cutoff)
        self.assertEqual(result[-4], calcular_isr(30000, cutoff)["isr_retener"])
        self.assertIn("corte", result[-1])

    def test_unsupported_or_invalid_does_not_stop_other_rows(self):
        value = trajectory(row(end=date(2013, 12, 31)), row(end=date(2027, 1, 1)),
                           row(end=None), row(Decimal("-1")), row())
        results = rows_with_isr(value)
        for result in results[:4]:
            self.assertEqual(result[-4:-2], (None, None))
            self.assertIn("Sin cálculo", result[-1])
        self.assertEqual(results[-1][-4], Decimal("4519.65"))

    def test_zero_is_not_missing(self):
        result, = rows_with_isr(trajectory(row(Decimal("0.00"))))
        self.assertEqual(result[-4:-2], (Decimal("0.00"), Decimal("0.00")))

    def test_empty(self):
        self.assertEqual(rows_with_isr(trajectory()), ())


if __name__ == "__main__":
    unittest.main()
