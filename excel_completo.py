"""Excel completo: los mismos totales que muestra la aplicación, con categorías propias e ingresos de cada mes.

Se genera desde cero y NO toca Cuentas.xlsx. Sin librerías de terceros.
"""
from __future__ import annotations
from datetime import date
from html import escape
from io import BytesIO
import re
from zipfile import ZipFile, ZIP_DEFLATED

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
REL = 'http://schemas.openxmlformats.org/'
TIPO = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'


def _limpio(s):
    return escape(re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(s)))


def _texto(d, t, e=0):
    return f'<c r="{d}" s="{e}" t="inlineStr"><is><t xml:space="preserve">{_limpio(t)}</t></is></c>'


def _num(d, v, e=2):
    return f'<c r="{d}" s="{e}"/>' if v is None else f'<c r="{d}" s="{e}"><v>{round(v, 2)}</v></c>'


def _formula(d, f, v):
    return f'<c r="{d}" s="3"><f>{f}</f><v>{round(v, 2)}</v></c>'


def crear(nombre, datos, meses, comparacion, bancos):
    """datos: {año: {'annual':…, 'info':[12], 'details':[12]}}; devuelve los bytes del XLSX."""
    col = lambda m: chr(65 + m)          # 1..12 -> B..M ; 13 -> N
    hojas = []

    def hoja(titulo, filas, anchos, panel):
        columnas = ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(anchos, 1))
        cuerpo = ''.join(f'<row r="{r}">{"".join(c)}</row>' for r, c in filas)
        fijo = f'<pane {panel}/>' if panel else ''
        hojas.append((titulo, f'{XML}<worksheet xmlns="{NS}"><sheetViews><sheetView workbookViewId="0">{fijo}</sheetView></sheetViews>'
                              f'<cols>{columnas}</cols><sheetData>{cuerpo}</sheetData></worksheet>'))

    for year, d in datos.items():
        info = d['info']
        activo = [not m['pending'] for m in d['annual']['months']]
        filas = [(1, [_texto('A1', f'{nombre} · {year}', 4)]),
                 (3, [_texto('A3', 'CONCEPTO', 1)] + [_texto(col(i) + '3', m, 1) for i, m in enumerate(meses, 1)] + [_texto('N3', 'Total', 1)])]
        r = 4

        def linea(titulo, valores):
            nonlocal r
            filas.append((r, [_texto(f'A{r}', titulo)] + [_num(f'{col(i)}{r}', v) for i, v in enumerate(valores, 1)]
                          + [_formula(f'N{r}', f'SUM(B{r}:M{r})', sum(v or 0 for v in valores))]))
            r += 1
            return r - 1

        def totales(titulo, formula, valores):
            nonlocal r
            filas.append((r, [_texto(f'A{r}', titulo, 1)]
                          + [_formula(f'{col(i)}{r}', formula(col(i)), v) if activo[i - 1] else _num(f'{col(i)}{r}', None, 3) for i, v in enumerate(valores, 1)]
                          + [_formula(f'N{r}', f'SUM(B{r}:M{r})', sum(v for v, a in zip(valores, activo) if a))]))
            r += 1
            return r - 1

        for grupo in d['details'][0]['expenseGroups']:
            filas.append((r, [_texto(f'A{r}', grupo, 5)]))
            r += 1
            for c in (c for c in d['details'][0]['categories'] if c['group'] == grupo):
                if c['builtIn']:
                    linea(c['name'], [next(x['value'] for x in i['categories'] if x['row'] == c['row']) for i in info])
                else:
                    propias = [next(x for x in i['customExpenseCategories'] if x['id'] == c['id']) for i in info]
                    linea(c['name'], [x['value'] if x['baseExists'] or x['movement'] else None for x in propias])
        gastos = totales('TOTAL DE GASTOS', lambda c, u=r - 1: f'SUM({c}4:{c}{u})', [i['monthExpense'] for i in info])
        r += 1
        primera = r
        for n in range(3):
            linea(info[0]['incomes'][n]['name'], [i['incomes'][n]['value'] if a else None for i, a in zip(info, activo)])
        ingresos = totales('TOTAL DE INGRESOS', lambda c, a=primera, b=r - 1: f'SUM({c}{a}:{c}{b})', [i['monthlyIncome'] for i in info])
        totales('DINERO DISPONIBLE', lambda c: f'{c}{ingresos}-{c}{gastos}', [i['available'] for i in info])
        hoja(str(year), filas, [30] + [12] * 12 + [14], 'xSplit="1" ySplit="3" topLeftCell="B4" activePane="bottomRight" state="frozen"')

    filas, r = [(1, [_texto('A1', 'SALDOS BANCARIOS', 4)])], 3
    for year, d in datos.items():
        filas.append((r, [_texto(f'A{r}', f'FIN DE MES · {year}', 1)] + [_texto(f'{col(i)}{r}', m, 1) for i, m in enumerate(meses, 1)]))
        v = [[i['banks'][n]['value'] for i in d['info']] for n in (0, 1)]
        for n in (0, 1):
            filas.append((r + 1 + n, [_texto(f'A{r+1+n}', bancos[n])] + [_num(f'{col(i)}{r+1+n}', x) for i, x in enumerate(v[n], 1)]))
        filas.append((r + 3, [_texto(f'A{r+3}', 'TOTAL DE CUENTAS', 1)] + [
            _formula(f'{col(i)}{r+3}', f'SUM({col(i)}{r+1}:{col(i)}{r+2})', (a or 0) + (b or 0)) if a or b else _num(f'{col(i)}{r+3}', None, 3)
            for i, (a, b) in enumerate(zip(*v), 1)]))
        r += 5
    if comparacion:
        filas.append((r, [_texto(f'A{r}', 'AL EMPEZAR EL AÑO', 1), _texto(f'B{r}', bancos[0], 1), _texto(f'C{r}', bancos[1], 1), _texto(f'D{r}', 'Total', 1)]))
        for x in comparacion:
            r += 1
            filas.append((r, [_texto(f'A{r}', x['year']), _num(f'B{r}', x['caixa']), _num(f'C{r}', x['sabadell']), _formula(f'D{r}', f'B{r}+C{r}', x['caixa'] + x['sabadell'])]))
    hoja('Bancos', filas, [26] + [13] * 12, '')

    filas, r = [(1, [_texto(f'{c}1', t, 1) for c, t in zip('ABCD', ('Fecha', 'Categoría', 'Descripción', 'Importe'))])], 2
    for d in datos.values():
        for mes in d['details']:
            for x in reversed(mes['items']):
                dia = (date.fromisoformat(x['date']) - date(1899, 12, 30)).days
                filas.append((r, [f'<c r="A{r}" s="6"><v>{dia}</v></c>', _texto(f'B{r}', x['categoryName']), _texto(f'C{r}', x['description']), _num(f'D{r}', float(x['amount']))]))
                r += 1
    hoja('Compras', filas, [12, 28, 44, 13], 'ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"')

    fmt = lambda n, f, l: f'<xf numFmtId="{n}" fontId="{f}" fillId="{l}" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"/>'
    fuente = lambda t, extra='', negrita=True: f'<font>{"<b/>" if negrita else ""}<sz val="{t}"/>{extra}<name val="Calibri"/></font>'
    partes = {
        '[Content_Types].xml': f'{XML}<Types xmlns="{REL}package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{TIPO}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{TIPO}styles+xml"/>'
            + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{TIPO}worksheet+xml"/>' for i in range(1, len(hojas) + 1)) + '</Types>',
        '_rels/.rels': f'{XML}<Relationships xmlns="{REL}package/2006/relationships"><Relationship Id="rId1" Type="{REL}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': f'{XML}<workbook xmlns="{NS}" xmlns:r="{REL}officeDocument/2006/relationships"><sheets>'
            + ''.join(f'<sheet name="{t}" sheetId="{i}" r:id="rId{i}"/>' for i, (t, _) in enumerate(hojas, 1)) + '</sheets><calcPr calcMode="auto" fullCalcOnLoad="1"/></workbook>',
        'xl/_rels/workbook.xml.rels': f'{XML}<Relationships xmlns="{REL}package/2006/relationships">'
            + ''.join(f'<Relationship Id="rId{i}" Type="{REL}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(hojas) + 1))
            + f'<Relationship Id="rId99" Type="{REL}officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>',
        'xl/styles.xml': f'{XML}<styleSheet xmlns="{NS}"><numFmts count="1"><numFmt numFmtId="164" formatCode="#,##0.00\\ &quot;€&quot;"/></numFmts><fonts count="4">'
            + fuente(11, negrita=False) + fuente(11) + fuente(15, '<color rgb="FF101C33"/>') + fuente(11, '<color rgb="FF3764DF"/>')
            + '</fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFEEF3FF"/></patternFill></fill></fills>'
            + '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="7">'
            + fmt(0, 0, 0) + fmt(0, 1, 2) + fmt(164, 0, 0) + fmt(164, 1, 2) + fmt(0, 2, 0) + fmt(0, 3, 0) + fmt(14, 0, 0) + '</cellXfs></styleSheet>',
        **{f'xl/worksheets/sheet{i}.xml': x for i, (_, x) in enumerate(hojas, 1)},
    }
    salida = BytesIO()
    with ZipFile(salida, 'w', ZIP_DEFLATED) as z:
        for n, x in partes.items():
            z.writestr(n, x)
    return salida.getvalue()
