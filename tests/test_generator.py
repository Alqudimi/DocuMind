"""
اختبارات وحدة توليد التوثيق
"""

import unittest
import tempfile
import os
from pathlib import Path
import sys

# إضافة مسار المشروع إلى sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.generator import DocstringGenerator, DocumentationUpdater
from src.core.analyzer import CodeElement


class TestDocstringGenerator(unittest.TestCase):
    """اختبارات مولد التوثيق"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.generator = DocstringGenerator()
    
    def test_generate_for_element(self):
        """اختبار توليد التوثيق لعنصر واحد"""
        element = CodeElement(
            name='test_function',
            element_type='function',
            start_line=1,
            end_line=3,
            parameters=[{'name': 'a', 'type': 'int'}, {'name': 'b', 'type': 'str'}],
            return_type='bool',
            code='def test_function(a: int, b: str) -> bool: pass'
        )
        
        docstring = self.generator.generate_for_element(element, 'python', 'google')
        
        self.assertIsInstance(docstring, str)
        self.assertGreater(len(docstring), 0)
    
    def test_generate_for_file(self):
        """اختبار توليد التوثيق لملف"""
        code = '''
def test_function(a, b):
    return a + b

class TestClass:
    def method(self, x):
        return x * 2
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            results = self.generator.generate_for_file(f.name, 'python', 'google')
            
            self.assertIsInstance(results, dict)
            # قد تكون النتائج فارغة إذا لم يكن هناك نموذج محمل
            
        os.unlink(f.name)
    
    def test_generate_simple_docstring(self):
        """اختبار توليد توثيق بسيط"""
        context = {
            'type': 'function',
            'name': 'test_func',
            'parameters': [{'name': 'x', 'type': 'int'}],
            'return_type': 'str'
        }
        
        docstring = self.generator._generate_simple_docstring(context, 'python')
        
        self.assertIsInstance(docstring, str)
        self.assertIn('test_func', docstring)
        self.assertIn('x', docstring)
    
    def test_apply_template(self):
        """اختبار تطبيق قالب التوثيق"""
        content = "وصف الدالة"
        context = {
            'parameter_details': [{'name': 'x', 'type': 'int'}],
            'return_type': 'str'
        }
        
        formatted = self.generator._apply_template(
            content, context, 'google', 'function'
        )
        
        self.assertIsInstance(formatted, str)
        self.assertIn(content, formatted)
    
    def test_detect_language_from_file(self):
        """اختبار تحديد اللغة من الملف"""
        # اختبار Python
        language = self.generator._detect_language_from_file('/path/to/file.py')
        self.assertEqual(language, 'python')
        
        # اختبار JavaScript
        language = self.generator._detect_language_from_file('/path/to/file.js')
        self.assertEqual(language, 'javascript')
        
        # اختبار ملف غير معروف
        language = self.generator._detect_language_from_file('/path/to/file.unknown')
        self.assertEqual(language, 'python')  # fallback


class TestDocumentationUpdater(unittest.TestCase):
    """اختبارات محدث التوثيق"""
    
    def setUp(self):
        """إعداد الاختبارات"""
        self.updater = DocumentationUpdater()
    
    def test_update_file_with_backup(self):
        """اختبار تحديث ملف مع إنشاء نسخة احتياطية"""
        code = '''
def test_function(a, b):
    return a + b
'''
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            # تحديث الملف
            success = self.updater.update_file(f.name, backup=True)
            
            # التحقق من وجود النسخة الاحتياطية
            backup_path = f.name + '.backup'
            self.assertTrue(os.path.exists(backup_path))
            
            # تنظيف الملفات
            os.unlink(f.name)
            if os.path.exists(backup_path):
                os.unlink(backup_path)
    
    def test_update_directory(self):
        """اختبار تحديث مجلد"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # إنشاء ملفات اختبار
            file1_path = os.path.join(temp_dir, 'test1.py')
            with open(file1_path, 'w') as f:
                f.write('def func1(x): return x')
            
            file2_path = os.path.join(temp_dir, 'test2.py')
            with open(file2_path, 'w') as f:
                f.write('def func2(y): return y * 2')
            
            # تحديث المجلد
            results = self.updater.update_directory(temp_dir, backup=False)
            
            self.assertIsInstance(results, dict)
            self.assertGreaterEqual(len(results), 2)


if __name__ == '__main__':
    unittest.main()

