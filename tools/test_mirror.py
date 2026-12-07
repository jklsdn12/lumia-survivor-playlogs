import unittest
from mirror import validate_row

class TestBuild(unittest.TestCase):
    base=dict(seq=2,hero='hyunwoo',outcome='withdraw',seconds=5,kills=2)
    def test_compatible(self):
        for fields in ({},dict(buildVersion='0.022',buildSequence=16)):
            validate_row(self.base|fields,1)
    def test_malformed(self):
        for fields in (dict(buildVersion='0.022'),dict(buildSequence=16),
                       dict(buildVersion='bad',buildSequence=16),dict(buildVersion='0.022',buildSequence=True),
                       dict(buildVersion='0.022',buildSequence=0),dict(player='unknown')):
            with self.assertRaises(ValueError): validate_row(self.base|fields,1)
if __name__=='__main__': unittest.main()
