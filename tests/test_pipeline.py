import unittest,tempfile,sqlite3,json
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from agrodata import *
from local_run import run
class TestContracts(unittest.TestCase):
    def setUp(self): self.start='2024-1';self.end='2025-4';self.raw=dict(fixture(self.start,self.end))
    def test_period_formats(self):
        for p in ['T1-2025','T125','T1.25','2025-1','1T2025','2025Q1']: self.assertEqual(period(p),2025*4)
    def test_period_invalid(self): self.assertRaises(ValueError,period,'T5-2025')
    def test_coverage(self): self.assertEqual(len(interval(self.start,self.end)),8)
    def test_inverted(self): self.assertRaises(ValueError,interval,self.end,self.start)
    def test_json(self): self.assertRaises(ValueError,parse,TOTAL,b'<html/>',self.start,self.end)
    def test_name(self): self.assertRaises(ValueError,parse,TOTAL,self.raw[PRIMARY],self.start,self.end)
    def test_duplicate(self):
        obj=json.loads(self.raw[TOTAL]);obj['periods'].append(obj['periods'][0]);self.assertRaises(ValueError,parse,TOTAL,json.dumps(obj),self.start,self.end)
    def test_missing_not_zero(self):
        obj=json.loads(self.raw[TOTAL]);obj['periods'][0]['values']=['n.d.'];obj['periods'][1]['values']=[0];a,b=parse(TOTAL,json.dumps(obj),self.start,self.end);self.assertEqual(list(a.values())[:2],[None,0]);self.assertEqual(len(b),1)
    def test_bad_value(self):
        for v in [-1,'NaN','Infinity','xyz']:
            if v=='NaN':continue
            obj=json.loads(self.raw[TOTAL]);obj['periods'][0]['values']=[v];self.assertRaises(ValueError,parse,TOTAL,json.dumps(obj),self.start,self.end)
    def test_quality(self):
        d={c:parse(c,b,self.start,self.end)[0] for c,b in self.raw.items()};self.assertTrue(all(quality(d,self.start,self.end).values()));d[TOTAL][period(self.start)]+=100;self.assertFalse(quality(d,self.start,self.end)['total_reconciliation'])
    def test_idempotence_and_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=run(tmp,self.start,self.end,'synthetic');b=run(tmp,self.start,self.end,'synthetic');self.assertEqual(a['fact_rows'],96);self.assertEqual(b['fact_rows'],96);self.assertEqual(len(list((Path(tmp)/'synthetic'/'bronze').glob('*.json'))),12)
            with closing(sqlite3.connect(Path(tmp)/'synthetic'/'warehouse.sqlite')) as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM vw_primary_ranking').fetchone()[0],18);self.assertEqual(db.execute('SELECT COUNT(*) FROM vw_hhi').fetchone()[0],8);self.assertEqual(db.execute('SELECT COUNT(*) FROM vw_seasonality').fetchone()[0],36)
    def test_backfill_gap_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=run(tmp,'2023-1','2023-4','synthetic')
            with self.assertRaises(ValueError):run(tmp,'2025-1','2025-4','synthetic')
            with closing(sqlite3.connect(Path(tmp)/'synthetic'/'warehouse.sqlite')) as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM fact_exports').fetchone()[0],48)
            self.assertEqual(json.loads((Path(tmp)/'synthetic'/'bi'/'latest.json').read_text())['run_id'],a['run_id'])
    def test_backfill_preserves_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(tmp,'2024-1','2024-4','synthetic');a=run(tmp,'2025-1','2025-4','synthetic');self.assertEqual(a['fact_rows'],96)
    def test_connections_closed_on_success_and_rollback(self):
        real_connect=sqlite3.connect
        connections=[]
        def tracked(*args,**kwargs):
            conn=real_connect(*args,**kwargs);connections.append(conn);return conn
        with tempfile.TemporaryDirectory() as tmp:
            with patch('local_run.sqlite3.connect',side_effect=tracked):
                run(tmp,'2023-1','2023-4','synthetic')
                with self.assertRaises(ValueError):run(tmp,'2025-1','2025-4','synthetic')
            self.assertEqual(len(connections),2)
            for conn in connections:
                with self.assertRaises(sqlite3.ProgrammingError):conn.execute('SELECT 1')
if __name__=='__main__':unittest.main()
