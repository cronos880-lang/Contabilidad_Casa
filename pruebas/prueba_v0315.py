"""Pruebas de V0.3.15 con datos inventados, creados en una carpeta temporal que se borra al terminar.

Uso: python pruebas/prueba_v0315.py
"""
import json, os, sys, tempfile, unittest, zipfile, io, shutil
from datetime import datetime, timedelta
from pathlib import Path

TMP = tempfile.mkdtemp(prefix='cc_prueba_')
os.environ['CC_CONFIG_DIR'] = str(Path(TMP)/'config'); os.environ['CC_DATA_DIR'] = str(Path(TMP)/'datos')
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import Contabilidad_Casa as a          # noqa: E402
from perfiles import Profiles          # noqa: E402


class Pruebas(unittest.TestCase):
    @classmethod
    def tearDownClass(cls): shutil.rmtree(TMP, ignore_errors=True)

    def setUp(self):
        a.PROFILES = Profiles(a.ROOT)
        self.p = a.PROFILES.create(self._testMethodName); a.PROFILES.select(self.p['id']); a._activate_profile(self.p)

    def guarda(self, y, m, **e): return a.save_data({'year': y, 'month': m, 'edits': {k.replace('__', ':'): v for k, v in e.items()}})['data']

    def compra(self, y, m, cat, importe, **x):
        return a.modify_detail({'action': 'add', 'year': y, 'month': m, 'categoryId': cat, 'date': f'{y}-{m:02d}-05', 'description': 'Inventada', 'amount': importe, **x})

    def test_bancos_desde_2027(self):
        for y in (2026, 2027, 2028, 2031):
            d = self.guarda(y, 3, bank__7='1.500,25', bank__8='500')
            self.assertEqual([b['value'] for b in d['banks']], [1500.25, 500.0], y)
            self.assertEqual(a.annual_summary(y)['totals']['bankTotal'], 2000.25)
        self.assertIn(2032 if datetime.now().year < 2031 else 2031, [*a.readable_info(2026, 1)['years'], 2032])
        with self.assertRaises(ValueError): self.guarda(2027, 3, bank__7='-1')

    def test_anios_nuevos(self):
        c = a.create_category({'name': 'Propia', 'group': 'Gastos variables'})['category']['id']
        self.guarda(2028, 2, expense__9='10', income__39='1000', income__38='50', income__40='5', **{'custom__' + c: '7'})
        self.compra(2028, 2, 'base-9', '2,50'); self.compra(2028, 2, c, '3'); d = self.compra(2028, 2, 'base-31', '4')['data']
        self.assertEqual((d['monthExpense'], d['monthlyIncome']), (26.5, 1055.0))
        with self.assertRaises(ValueError): self.guarda(2028, 2, expense__9='1')
        self.assertEqual(self.guarda(2028, 2, expense__9='20')['monthExpense'], 34.0)
        disco = json.loads(a.LEDGER.read_text(encoding='utf-8'))
        self.assertEqual((disco['items'], disco['bases'], '_abierto' in disco), ([], {}, False))
        self.assertEqual(disco['nube']['meses']['2028-02']['v'], {'9': '17.50'})
        self.assertEqual(a.category_impact('base-9')['amount'], 20.0)
        a.delete_category({'id': 'base-9', 'confirmName': 'LUZ'}); a.delete_category({'id': c, 'confirmName': 'PROPIA'})
        self.assertEqual(a.readable_info(2028, 2)['monthExpense'], 4.0)
        i = a.get_details(2028, 2)['items'][0]['id']
        a.modify_detail({'action': 'delete', 'year': 2028, 'month': 2, 'id': i})
        self.assertEqual(a.readable_info(2028, 2)['monthExpense'], 0)

    def test_comparacion(self):
        self.assertEqual(a.annual_summary(2026)['bankComparison'], [])
        self.guarda(2026, 1, **{'cmp__2025__a': '300', 'cmp__2025__b': '400'}); self.guarda(2026, 12, bank__7='10', bank__8='20')
        f = lambda: [(x['year'], x['caixa'], x['sabadell'], x['auto']) for x in a.annual_summary(2027)['bankComparison']]
        self.assertEqual(f(), [('2025', 300, 400, False), ('2027', 10, 20, True)])
        self.guarda(2026, 1, **{'cmp__2025__a': '', 'cmp__2025__b': '', 'cmp__2027__a': '99'})
        self.assertEqual(f(), [('2027', 99, 20, False)])

    def test_copia_zip(self):
        self.guarda(2027, 1, bank__7='5', bank__8='6', cmp__2024__a='1'); self.guarda(2029, 1, expense__10='9')
        self.compra(2029, 1, 'base-10', '1')
        z = a.PROFILES.make_backup(self.p['id']); q = a.PROFILES.import_backup(z, 'Copia ' + self.id()); a._activate_profile(q)
        self.assertEqual([a.readable_info(2027, 1)['banks'][0]['value'], a.readable_info(2029, 1)['monthExpense']], [5.0, 10.0])
        from perfiles import _validate_ledger_bytes as v
        for malo in ({'meses': {'2028-13': {}}}, {'meses': {'2028-01': {'v': {'9': 'x'}}}}, {'bancos': []}, {'cmp': {'2025': {'c': 1}}}):
            with self.assertRaises(ValueError): v(json.dumps({'version': 1, 'bases': {}, 'items': [], 'nube': malo}).encode())

    def test_limite_de_copias(self):
        self.guarda(2026, 1, expense__9='1')
        hoy = datetime.now()
        for d in range(400):
            for h in (1, 2):
                s = (hoy - timedelta(days=d + 1)).replace(hour=h).strftime('%Y%m%d_%H%M%S_%f')
                (a.BACKUPS/f'Cuentas_antes_{s}.xlsx').write_bytes(b'x'); (a.BACKUPS/f'Gastos_detallados_antes_{s}.json').write_bytes(b'x')
        ajenos = ['Antes_de_borrar_categoria_20200101_000000_000000.zip', 'Mi copia.xlsx', 'Cuentas_antes_de_navidad.xlsx']
        for n in ajenos: (a.BACKUPS/n).write_bytes(b'x')
        self.guarda(2026, 1, expense__9='2')
        n = [x.name for x in a.BACKUPS.iterdir()]
        self.assertTrue(all(x in n for x in ajenos))
        xl = [x for x in n if x.startswith('Cuentas_antes_2')]
        self.assertTrue(40 <= len(xl) <= 80, len(xl)); self.assertGreaterEqual(len({x[14:20] for x in xl}), 13)
        self.assertEqual(len(xl), len([x for x in n if x.startswith('Gastos_detallados_antes_2')]))

    def test_excel_completo(self):
        c = a.create_category({'name': 'Propia & <b>', 'group': 'Hipoteca'})['category']['id']
        self.guarda(2027, 4, expense__9='10', income__39='1000', **{'custom__' + c: '7'}); self.compra(2028, 1, c, '3')
        antes = a.XLSX.read_bytes(); b = a.full_excel('Prueba')
        self.assertEqual(antes, a.XLSX.read_bytes())
        z = zipfile.ZipFile(io.BytesIO(b)); self.assertIsNone(z.testzip())
        x = z.read('xl/worksheets/sheet2.xml').decode()
        for t in ('PROPIA &amp; &lt;B&gt;', '<v>17.0</v>', '<v>983.0</v>'): self.assertIn(t, x)
        if os.environ.get('CC_EXCEL'): Path(os.environ['CC_EXCEL']).write_bytes(b)


if __name__ == '__main__': unittest.main()
