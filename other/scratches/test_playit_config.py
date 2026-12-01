"""Regression test for PlayitManager._load_config parsing playit.toml.

RUN: python other/scratches/test_playit_config.py

Compiles the exact _load_config method from playit.py via AST, so no Kivy/auto-mcs import is needed.
"""
import ast, os, pathlib, tempfile, unittest

SRC = pathlib.Path(__file__).resolve().parents[2] / 'source' / 'core' / 'tools' / 'playit.py'


def _load_method():
    tree = ast.parse(SRC.read_text(encoding='utf-8'))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'PlayitManager')
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == '_load_config')
    ns = {'os': os}
    exec(compile(ast.Module([fn], []), str(SRC), 'exec'), ns)
    return ns['_load_config']


class Stub:
    _load_config = _load_method()
    def __init__(self, path): self.toml_path, self.config = path, {}
    def _send_log(self, *a): pass


class LoadConfigTest(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'playit.toml')
            with open(path, 'w', encoding='utf-8', newline='') as f: f.write(text)
            stub = Stub(path)
            return stub._load_config(), stub.config

    def test_key_value(self):
        self.assertEqual(self.parse('secret_key = "abc123"\n'), (True, {'secret_key': 'abc123'}))

    def test_bare_secret_written_by_agent(self):
        # Previously: ValueError: not enough values to unpack (expected 2, got 1)
        self.assertEqual(self.parse('abc123'), (True, {'secret_key': 'abc123'}))

    def test_crlf_and_blank_lines(self):
        self.assertEqual(self.parse('\r\nsecret_key = "abc123"\r\n\r\n'), (True, {'secret_key': 'abc123'}))

    def test_empty_file(self):
        self.assertEqual(self.parse(''), (False, {}))


if __name__ == '__main__':
    unittest.main(verbosity=2)
