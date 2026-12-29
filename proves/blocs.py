"""Treu blocs de codi de les pàgines: el que es prova és el que es llegeix."""
import pathlib, re, textwrap

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'
BLOC = re.compile(r'^(?P<s> *)```(?P<l>[\w-]*)(?P<cap>[^\n]*)\n(?P<cos>.*?)^(?P=s)```\s*$', re.S | re.M)


def blocs(pagina):
    t = (DOCS / pagina).read_text(encoding='utf-8')
    return [(m['l'], m['cap'], textwrap.dedent(m['cos'])) for m in BLOC.finditer(t)]


def bloc(pagina, text, llengua=None):
    """L'únic bloc que té aquest text al títol o al cos."""
    r = [b for b in blocs(pagina) if (llengua in (None, b[0])) and (text in b[1] or text in b[2])]
    if len(r) != 1:
        raise LookupError(f'{pagina}: {len(r)} blocs amb «{text}»')
    return r[0][2]
