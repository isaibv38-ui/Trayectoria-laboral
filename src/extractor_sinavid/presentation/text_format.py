"""Formato de etiquetas en la presentación, nunca en las fuentes del motor."""
import re
import unicodedata
from functools import lru_cache

# No aplicar a observaciones, evidencias, referencias, códigos o fechas.
_LABELS = frozenset({"sector", "emp-inst", "puesto", "ur reportada",
                     "tipo de plaza", "tipo de contratación", "institucion",
                     "pagaduria", "ur_reportada", "nombre_puesto", "tipo_plaza",
                     "tipo_personal", "tipo_contratacion", "tipo_funcion", "patrón", "entidad federativa"})
_INSTITUTION_LABELS = frozenset({"emp-inst", "institucion", "pagaduria",
                                 "ur reportada", "ur_reportada", "patrón"})
_CONNECTORS = frozenset("a al ante bajo con contra de del desde durante e el en entre hacia hasta la las los o para por según sin sobre tras u un una unos unas y".split())
_ACRONYMS = frozenset("APF ASF BANXICO CFE CJF CONADE CONAFOR CONAGUA CONAHCYT CONACYT CONALEP CONAPO CONAVI CONEVAL COFEPRIS CURP DIF DOF FGR FONACOT FOVISSSTE IMSS INAI INAH INBAL INE INEGI INFONAVIT INPI IPN ISSSTE LFT OIC PEMEX PGR RFC RUSP SABG SAT SCT SE SECTUR SEDATU SEDENA SEGOB SEMAR SEMARNAT SENER SEP SFP SHCP SIAP SICT SINAVID SRE SSA STPS UNAM UAM UR UMA I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX".split())
_SHORT_WORDS = frozenset("ano año bien de dos eje fin gas ley luz mar mes mil no paz pie red rol sal ser sol sur tres uno uso vía via vez voz".split())

# Solo equivalencias explícitas. No usar distancia de edición en nombres propios.
_ACCENTED = """administración adscripción adquisición área áreas
atención auditoría auditorías básico básica básicos básicas capacitación
clasificación código códigos comisión comunicación compensación contratación construcción
coordinación dirección distribución división educación ejecución
evaluación economía económica económico energía estadística estadísticas estadístico
federación fiscalización función gestión información informática informático
inspección instalación integración investigación jurídico jurídica jurídicos jurídicas
licitación médico médica médicos médicas méxico misión organización operación pagaduría
pagadurías planeación planificación población policía policías producción programación protección público
pública públicos públicas recaudación regulación remuneración representación
revisión sección selección subdirección supervisión técnica técnico técnicas
técnicos tecnología tecnologías tesorería titulación unión verificación vinculación
órgano órganos autónomo autónoma autónomos autónomas según análisis logística logístico logística informática diplomático diplomática químico química académico académica político política república procuraduría defensoría tesorería oficialía subsecretaría contraloría ingeniería ingeniería electrónica difusión inclusión""".split()


def _without_accents(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word)
                   if not unicodedata.combining(c))


_CORRECTIONS = {_without_accents(word): word for word in _ACCENTED}
_CORRECTIONS.update({
    "adminstracion": "administración", "admnistracion": "administración",
    "departameto": "departamento", "depatamento": "departamento",
    "direcion": "dirección", "dirreccion": "dirección",
    "subdirecion": "subdirección", "cordinacion": "coordinación",
    "coordiancion": "coordinación", "contratcion": "contratación",
    "institucion": "institución", "instituccion": "institución",
    "instituciones": "instituciones", "pagaduria": "pagaduría",
    "resursos": "recursos", "recusos": "recursos",
    "serivicios": "servicios", "servcios": "servicios",
    "humanoss": "humanos", "finazas": "finanzas",
    "tecnlogia": "tecnología", "informacón": "información",
    "jefatrua": "jefatura", "subdirectcion": "subdirección",
})
# Conservar códigos compuestos con dígitos y abreviaturas con puntos.
_TOKEN = re.compile(r"(?=[\w/-]*\d)\w+(?:[-/]\w+)*|(?:[^\W\d_]\.){2,}|\w+", re.UNICODE)


@lru_cache(maxsize=4096)
def _format_label(value: str, institution: bool) -> str:
    # No tocar direcciones ni valores que puedan ser fórmulas.
    if not value.strip() or "@" in value or "://" in value or value.lstrip().startswith(("=", "+", "-")):
        return value
    value = unicodedata.normalize("NFC", value)
    first = True

    def replace(match: re.Match) -> str:
        nonlocal first
        word = match.group(0)
        initial, first = first, False
        if not word.isalpha():
            return word
        key = word.casefold()
        if word.upper() in _ACRONYMS:
            return word.upper()
        # No transformar siglas cortas desconocidas salvo palabras comunes.
        if word.isupper() and 1 <= len(word) <= 3 and key not in _CONNECTORS and key not in _SHORT_WORDS:
            return word
        # Mantener grafías mixtas de nombres y marcas desconocidas.
        if not (word.isupper() or word.islower() or word.istitle()):
            return word
        if institution and key in {"secretaria", "secretaría"}:
            key = "secretaría"
        else:
            key = _CORRECTIONS.get(key, key)
        return key if not initial and key in _CONNECTORS else key.capitalize()

    return _TOKEN.sub(replace, value)


def format_rows(headers, rows) -> tuple[tuple, ...]:
    """Devuelve una proyección; conserva valores no textuales y otras columnas."""
    labels = tuple(header.casefold() for header in headers)
    return tuple(tuple(_format_label(value, labels[i] in _INSTITUTION_LABELS)
                       if i < len(labels) and labels[i] in _LABELS and isinstance(value, str)
                       else value for i, value in enumerate(row)) for row in rows)
