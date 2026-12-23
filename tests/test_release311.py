from unittest import TestCase
from core import transcript310 as tr

class Timing311(TestCase):
    def test_line_50(self):
        rows=[tr.cue(i,i+1,'row') for i in range(49)]+[tr.cue(301.8,307.28,'50'),tr.cue(311.919,318.84,'51')]
        with self.assertRaises(tr.OutsideVideo) as err:tr.check_duration(rows,305,'WebVTT',0)
        self.assertEqual(err.exception.index,49)
        result,count=tr.window(rows,305)
        self.assertEqual((len(result),count,result[-1]['end']),(50,1,305))
        self.assertEqual(rows[49]['end'],307.28)
    def test_mid(self):
        r=[tr.cue(1,4,'A'),tr.cue(4,9,'B'),tr.cue(9,10,'C')]
        result,n=tr.window(r,5,3)
        self.assertEqual([(x['start'],x['end']) for x in result],[(0,1),(1,5)])
        self.assertEqual(n,2)
        self.assertEqual(tr.window(r,1,10),([],0))
    def test_bad_timeline(self):
        with self.assertRaisesRegex(ValueError,'Timeline'):tr.check_duration([tr.cue(2,1,'bad')],1,'WebVTT',0)
    def test_last(self):
        with self.assertRaises(tr.OutsideVideo):tr.parse('WEBVTT\n\n00:00:00.000 --> 00:00:10.000\nHello',5)
