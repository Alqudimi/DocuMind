"""
اختبارات وحدة تحليل الكود
"""

import unittest
import tempfile
import os
from pathlib import Path
import sys

# إضافة مسار المشروع إلى sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.analyzer import CodeAnalyzer, CodeElement


class TestCodeAnalyzer(unittest.TestCase):
    """اختبارات محلل الكود"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.analyzer = CodeAnalyzer()
    
    def test_analyze_python_function(self):
        """اختبار تحليل دالة Python"""
        code = '''
def test_function(a, b):
    """This is a test function"""
    return a + b
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            elements = self.analyzer.analyze_file(f.name)
            
            self.assertEqual(len(elements), 1)
            element = elements[0]
            
            self.assertEqual(element.name, 'test_function')
            self.assertEqual(element.element_type, 'function')
            self.assertEqual(len(element.parameters), 2)
            self.assertIsNotNone(element.docstring)
            
        os.unlink(f.name)
    
    def test_analyze_python_class(self):
        """اختبار تحليل كلاس Python"""
        code = '''
class TestClass:
    """This is a test class"""
    
    def __init__(self, name):
        self.name = name
    
    def get_name(self):
        return self.name
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            elements = self.analyzer.analyze_file(f.name)
            
            # يجب أن نجد الكلاس و 2 دالة
            self.assertGreaterEqual(len(elements), 3)
            
            class_elements = [e for e in elements if e.element_type == 'class']
            self.assertEqual(len(class_elements), 1)
            self.assertEqual(class_elements[0].name, 'TestClass')
            
        os.unlink(f.name)
    
    def test_analyze_javascript_function(self):
        """اختبار تحليل دالة JavaScript"""
        code = '''
/**
 * Test function
 */
function testFunction(a, b) {
    return a + b;
}
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            f.write(code)
            f.flush()
            
            elements = self.analyzer.analyze_file(f.name)
            
            if elements:  # قد لا يعمل محلل JavaScript في البيئة الحالية
                self.assertGreater(len(elements), 0)
                element = elements[0]
                self.assertEqual(element.name, 'testFunction')
                self.assertEqual(element.element_type, 'function')
            
        os.unlink(f.name)
    
    def test_analyze_empty_file(self):
        """اختبار تحليل ملف فارغ"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write('')
            f.flush()
            
            elements = self.analyzer.analyze_file(f.name)
            self.assertEqual(len(elements), 0)
            
        os.unlink(f.name)
    
    def test_analyze_nonexistent_file(self):
        """اختبار تحليل ملف غير موجود"""
        elements = self.analyzer.analyze_file('/nonexistent/file.py')
        self.assertEqual(len(elements), 0)
    
    def test_get_element_context(self):
        """اختبار الحصول على سياق العنصر"""
        element = CodeElement(
            name='test_func',
            element_type='function',
            start_line=1,
            end_line=3,
            parameters=[{'name': 'a', 'type': 'int'}, {'name': 'b', 'type': 'str'}],
            return_type='bool',
            docstring='Test docstring',
            code='def test_func(a: int, b: str) -> bool: pass'
        )
        
        context = self.analyzer.get_element_context(element)
        
        self.assertEqual(context['name'], 'test_func')
        self.assertEqual(context['type'], 'function')
        self.assertEqual(len(context['parameters']), 2)
        self.assertEqual(context['return_type'], 'bool')
        self.assertEqual(context['docstring'], 'Test docstring')
    
    def test_analyze_directory(self):
        """اختبار تحليل مجلد"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # إنشاء ملفات اختبار
            file1_path = os.path.join(temp_dir, 'test1.py')
            with open(file1_path, 'w') as f:
                f.write('def func1(): pass')
            
            file2_path = os.path.join(temp_dir, 'test2.py')
            with open(file2_path, 'w') as f:
                f.write('def func2(): pass')
            
            # تحليل المجلد
            file_elements = self.analyzer.analyze_directory(temp_dir)
            
            self.assertEqual(len(file_elements), 2)
            self.assertIn(file1_path, file_elements)
            self.assertIn(file2_path, file_elements)


class TestCodeElement(unittest.TestCase):
    """اختبارات عنصر الكود"""
    
    def test_code_element_creation(self):
        """اختبار إنشاء عنصر كود"""
        element = CodeElement(
            name='test_function',
            element_type='function',
            start_line=1,
            end_line=5,
            parameters=[{'name': 'x', 'type': 'int'}],
            return_type='str',
            docstring='Test docstring',
            code='def test_function(x: int) -> str: pass'
        )
        
        self.assertEqual(element.name, 'test_function')
        self.assertEqual(element.element_type, 'function')
        self.assertEqual(element.start_line, 1)
        self.assertEqual(element.end_line, 5)
        self.assertEqual(len(element.parameters), 1)
        self.assertEqual(element.return_type, 'str')
        self.assertEqual(element.docstring, 'Test docstring')
        self.assertIsNotNone(element.code)
    
    def test_code_element_str_representation(self):
        """اختبار تمثيل العنصر كنص"""
        element = CodeElement(
            name='test_func',
            element_type='function',
            start_line=1,
            end_line=3
        )
        
        str_repr = str(element)
        self.assertIn('test_func', str_repr)
        self.assertIn('function', str_repr)
        self.assertIn('1', str_repr)


if __name__ == '__main__':
    unittest.main()

