import unittest
import tempfile
import os
from src.core.analyzer import PythonAnalyzer
from src.core.generator import DocstringGenerator

class TestExceptionsRegression(unittest.TestCase):
    def setUp(self):
        self.analyzer = PythonAnalyzer()
        self.generator = DocstringGenerator()

    def test_exception_extraction(self):
        code = """
def divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            elements = self.analyzer.analyze_file(f.name)
            self.assertEqual(len(elements), 1)
            self.assertIn("ValueError", elements[0].exceptions)
        os.unlink(f.name)

    def test_exception_formatting_google(self):
        code = """
def func():
    raise RuntimeError("error")
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            elements = self.analyzer.analyze_file(f.name)
            docstring = self.generator.generate_for_element(elements[0], language="python", template_style="google")
            self.assertIn("Raises:", docstring)
            self.assertIn("RuntimeError: وصف الاستثناء", docstring)
        os.unlink(f.name)

if __name__ == '__main__':
    unittest.main()
