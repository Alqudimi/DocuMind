"""
اختبارات وحدة تقييم التوثيق
"""

import unittest
import tempfile
import os
from pathlib import Path
import sys

# إضافة مسار المشروع إلى sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.evaluator import DocumentationEvaluator
from src.core.analyzer import CodeElement


class TestDocumentationEvaluator(unittest.TestCase):
    """اختبارات مقيم التوثيق"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.evaluator = DocumentationEvaluator()
    
    def test_evaluate_element_with_docstring(self):
        """اختبار تقييم عنصر مع توثيق"""
        element = CodeElement(
            name='test_function',
            element_type='function',
            start_line=1,
            end_line=5,
            parameters=[{'name': 'a', 'type': 'int'}, {'name': 'b', 'type': 'str'}],
            return_type='bool',
            docstring='''
            This is a well-documented function that does something useful.
            
            Args:
                a (int): The first parameter
                b (str): The second parameter
            
            Returns:
                bool: The result of the operation
            ''',
            code='def test_function(a: int, b: str) -> bool: pass'
        )
        
        report = self.evaluator.evaluate_element(element)
        
        self.assertTrue(report['has_documentation'])
        self.assertGreater(report['quality_score'], 0)
        self.assertEqual(report['coverage_score'], 1.0)
        self.assertIsInstance(report['issues'], list)
        self.assertIsInstance(report['suggestions'], list)
    
    def test_evaluate_element_without_docstring(self):
        """اختبار تقييم عنصر بدون توثيق"""
        element = CodeElement(
            name='test_function',
            element_type='function',
            start_line=1,
            end_line=3,
            parameters=[{'name': 'a', 'type': 'int'}],
            return_type='str',
            docstring=None,
            code='def test_function(a: int) -> str: pass'
        )
        
        report = self.evaluator.evaluate_element(element)
        
        self.assertFalse(report['has_documentation'])
        self.assertEqual(report['quality_score'], 0.0)
        self.assertEqual(report['coverage_score'], 0.0)
        self.assertIn('لا يوجد توثيق', report['issues'])
        self.assertIn('إضافة توثيق للعنصر', report['suggestions'])
    
    def test_evaluate_file(self):
        """اختبار تقييم ملف"""
        code = '''
def documented_function(a, b):
    """
    This function is documented.
    
    Args:
        a: First parameter
        b: Second parameter
    
    Returns:
        The sum of a and b
    """
    return a + b

def undocumented_function(x, y):
    return x * y
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            report = self.evaluator.evaluate_file(f.name)
            
            self.assertIsInstance(report, dict)
            self.assertIn('file_path', report)
            self.assertIn('total_elements', report)
            self.assertIn('documented_elements', report)
            self.assertIn('coverage_percentage', report)
            self.assertIn('quality_score', report)
            
        os.unlink(f.name)
    
    def test_evaluate_directory(self):
        """اختبار تقييم مجلد"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # إنشاء ملفات اختبار
            file1_path = os.path.join(temp_dir, 'test1.py')
            with open(file1_path, 'w') as f:
                f.write('''
def func1(x):
    """Documented function"""
    return x
''')
            
            file2_path = os.path.join(temp_dir, 'test2.py')
            with open(file2_path, 'w') as f:
                f.write('''
def func2(y):
    return y * 2
''')
            
            # تقييم المجلد
            report = self.evaluator.evaluate_directory(temp_dir)
            
            self.assertIsInstance(report, dict)
            self.assertIn('directory_path', report)
            self.assertIn('total_files', report)
            self.assertIn('file_reports', report)
            self.assertIn('overall_coverage', report)
            self.assertIn('overall_quality', report)
    
    def test_check_parameter_documentation(self):
        """اختبار فحص توثيق المعاملات"""
        # توثيق جيد
        docstring_good = """
        Function description
        
        Args:
            param1: Description of param1
            param2: Description of param2
        """
        
        parameters = [{'name': 'param1'}, {'name': 'param2'}]
        
        result = self.evaluator._check_parameter_documentation(docstring_good, parameters)
        self.assertTrue(result)
        
        # توثيق سيء
        docstring_bad = "Function description without parameter docs"
        
        result = self.evaluator._check_parameter_documentation(docstring_bad, parameters)
        self.assertFalse(result)
    
    def test_check_return_documentation(self):
        """اختبار فحص توثيق القيمة المرجعة"""
        # توثيق جيد
        docstring_good = """
        Function description
        
        Returns:
            The result of the operation
        """
        
        result = self.evaluator._check_return_documentation(docstring_good)
        self.assertTrue(result)
        
        # توثيق سيء
        docstring_bad = "Function description without return docs"
        
        result = self.evaluator._check_return_documentation(docstring_bad)
        self.assertFalse(result)
    
    def test_check_examples(self):
        """اختبار فحص وجود أمثلة"""
        # توثيق مع أمثلة
        docstring_with_examples = """
        Function description
        
        Example:
            >>> func(1, 2)
            3
        """
        
        result = self.evaluator._check_examples(docstring_with_examples)
        self.assertTrue(result)
        
        # توثيق بدون أمثلة
        docstring_without_examples = "Function description"
        
        result = self.evaluator._check_examples(docstring_without_examples)
        self.assertFalse(result)
    
    def test_check_language_clarity(self):
        """اختبار فحص وضوح اللغة"""
        # نص واضح
        clear_text = "This is a clear and simple description."
        score = self.evaluator._check_language_clarity(clear_text)
        self.assertGreaterEqual(score, 0.7)
        
        # نص معقد
        complex_text = "This is an extraordinarily complicated and unnecessarily verbose description with extremely long words."
        score = self.evaluator._check_language_clarity(complex_text)
        self.assertLessEqual(score, 1.0)
    
    def test_check_style_compliance(self):
        """اختبار فحص اتباع النمط"""
        element = CodeElement(
            name='test_func',
            element_type='function',
            start_line=1,
            end_line=3
        )
        
        # نمط جيد
        good_docstring = '"""This is a proper docstring"""'
        score = self.evaluator._check_style_compliance(good_docstring, element)
        self.assertGreaterEqual(score, 0.7)
        
        # نمط سيء
        bad_docstring = 'This is not a proper docstring'
        score = self.evaluator._check_style_compliance(bad_docstring, element)
        self.assertLessEqual(score, 1.0)
    
    def test_check_spelling(self):
        """اختبار فحص الإملاء"""
        # نص عادي
        normal_text = "This is a normal text with proper spelling."
        score = self.evaluator._check_spelling(normal_text)
        self.assertGreaterEqual(score, 0.8)
        
        # نص مع رموز غريبة
        weird_text = "This text has w3ird ch@racters and numbers123mixed."
        score = self.evaluator._check_spelling(weird_text)
        self.assertLessEqual(score, 1.0)


if __name__ == '__main__':
    unittest.main()

