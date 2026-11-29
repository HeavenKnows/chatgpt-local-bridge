import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from native_host import handle
class HostTests(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            with patch('pathlib.Path.home',return_value=root):
                r=handle(root,dict(op='write',path='a.md',content='hello\n',version=None))
                v=r['version']
                self.assertEqual(handle(root,dict(op='read',path='a.md'))['content'],'hello\n')
                self.assertIn('+world',handle(root,dict(op='preview',path='a.md',content='world\n',version=v))['diff'])
                with self.assertRaises(ValueError): handle(root,dict(op='write',path='a.md',content='bad',version=None))
                handle(root,dict(op='append',path='a.md',content='world\n',version=v))
                self.assertEqual((root/'a.md').read_text(),'hello\nworld\n')
                self.assertEqual(len(list((root/'.chatgpt-local-bridge'/'backups').iterdir())),1)
                self.assertEqual(handle(root,dict(op='list'))['files'],['a.md'])
    def test_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            for p in ['../escape.md','/etc/test.md','.env','x.exe','a/../../b.md','C:/test.md','a\\b.md']:
                with self.subTest(p=p),self.assertRaises(ValueError):
                    handle(root,dict(op='write',path=p,content='x',version=None))
if __name__=='__main__': unittest.main()
