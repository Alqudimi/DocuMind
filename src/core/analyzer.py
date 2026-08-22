
"""
وحدة تحليل الأكواد المصدرية
"""

import ast
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from tree_sitter import Language, Parser
from tree_sitter_languages import get_language, get_parser

from config.settings import SUPPORTED_LANGUAGES


class CodeElement:
    """فئة تمثل عنصر في الكود (دالة، كلاس، إلخ)"""
    
    def __init__(self, name: str, element_type: str, start_line: int, end_line: int, 
                 parameters: List = None, return_type: str = None, docstring: str = None,
                 exceptions: List = None, code: str = "", parent: Any = None):
        self.name = name
        self.element_type = element_type  # function, class, method
        self.start_line = start_line
        self.end_line = end_line
        self.parameters = parameters if parameters is not None else []
        self.return_type = return_type
        self.docstring = docstring
        self.exceptions = exceptions if exceptions is not None else []
        self.code = code
        self.parent = parent
    
    def __str__(self):
        return f"CodeElement(name={self.name}, type={self.element_type}, line={self.start_line})"


class PythonAnalyzer:
    """محلل الكود لـ Python"""
    
    def __init__(self):
        self.parser = get_parser("python")
    
    def analyze_file(self, file_path: Union[str, Path]) -> List[CodeElement]:
        """تحليل ملف Python وإرجاع قائمة بالعناصر"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # تحليل باستخدام AST
            tree = ast.parse(content)
            elements = []
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    element = self._analyze_function(node, content)
                    elements.append(element)
                elif isinstance(node, ast.ClassDef):
                    element = self._analyze_class(node, content)
                    elements.append(element)
                    
                    # تحليل الدوال داخل الكلاس
                    for item in node.body:
                        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            method_element = self._analyze_function(item, content, parent=element)
                            elements.append(method_element)
            
            return elements
            
        except Exception as e:
            print(f"خطأ في تحليل الملف {file_path}: {e}")
            return []
    
    def _analyze_function(self, node: ast.FunctionDef, content: str, parent: Optional[CodeElement] = None) -> CodeElement:
        """تحليل دالة Python"""
        element = CodeElement(
            name=node.name,
            element_type="method" if parent else "function",
            start_line=node.lineno,
            end_line=node.end_lineno or node.lineno
        )
        
        element.parent = parent
        
        # استخراج المعاملات
        for arg in node.args.args:
            param_name = arg.arg
            param_type = None
            if arg.annotation:
                param_type = ast.unparse(arg.annotation)
            element.parameters.append({
                "name": param_name,
                "type": param_type,
                "default": None
            })
        
        # استخراج نوع الإرجاع
        if node.returns:
            element.return_type = ast.unparse(node.returns)
        
        # استخراج الاستثناءات المرفوعة
        for subnode in ast.walk(node):
            if isinstance(subnode, ast.Raise):
                if subnode.exc:
                    if isinstance(subnode.exc, ast.Call):
                        exc_name = ast.unparse(subnode.exc.func)
                    else:
                        exc_name = ast.unparse(subnode.exc)
                    if exc_name not in element.exceptions:
                        element.exceptions.append(exc_name)
        
        # استخراج الـ docstring الحالي
        if (node.body and isinstance(node.body[0], ast.Expr) 
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)):
            element.docstring = node.body[0].value.value
        
        # استخراج الكود
        lines = content.split('\n')
        element.code = '\n'.join(lines[node.lineno-1:node.end_lineno])
        
        return element
    
    def _analyze_class(self, node: ast.ClassDef, content: str) -> CodeElement:
        """تحليل كلاس Python"""
        element = CodeElement(
            name=node.name,
            element_type="class",
            start_line=node.lineno,
            end_line=node.end_lineno or node.lineno
        )
        
        # استخراج الـ docstring الحالي
        if (node.body and isinstance(node.body[0], ast.Expr) 
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)):
            element.docstring = node.body[0].value.value
        
        # استخراج الكود
        lines = content.split('\n')
        element.code = '\n'.join(lines[node.lineno-1:node.end_lineno])
        
        return element


class JavaScriptAnalyzer:
    """محلل الكود لـ JavaScript"""
    
    def __init__(self):
        self.parser = get_parser("javascript")
    
    def analyze_file(self, file_path: Union[str, Path]) -> List[CodeElement]:
        """تحليل ملف JavaScript وإرجاع قائمة بالعناصر"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = self.parser.parse(bytes(content, "utf8"))
            elements = []
            
            self._traverse_tree(tree.root_node, content, elements)
            
            return elements
            
        except Exception as e:
            print(f"خطأ في تحليل الملف {file_path}: {e}")
            return []
    
    def _traverse_tree(self, node, content: str, elements: List[CodeElement]):
        """التنقل عبر شجرة التحليل النحوي"""
        if node.type == "function_declaration":
            element = self._analyze_js_function(node, content)
            elements.append(element)
        elif node.type == "class_declaration":
            element = self._analyze_js_class(node, content)
            elements.append(element)
        
        # التنقل عبر العقد الفرعية
        for child in node.children:
            self._traverse_tree(child, content, elements)
    
    def _analyze_js_function(self, node, content: str) -> CodeElement:
        """تحليل دالة JavaScript"""
        # البحث عن اسم الدالة
        name_node = None
        for child in node.children:
            if child.type == "identifier":
                name_node = child
                break
        
        function_name = content[name_node.start_byte:name_node.end_byte] if name_node else "anonymous"
        
        element = CodeElement(
            name=function_name,
            element_type="function",
            start_line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1
        )
        
        # استخراج المعاملات
        for child in node.children:
            if child.type == "formal_parameters":
                for param_child in child.children:
                    if param_child.type == "identifier":
                        param_name = content[param_child.start_byte:param_child.end_byte]
                        element.parameters.append({
                            "name": param_name,
                            "type": None,
                            "default": None
                        })
        
        # استخراج الكود
        element.code = content[node.start_byte:node.end_byte]
        
        return element
    
    def _analyze_js_class(self, node, content: str) -> CodeElement:
        """تحليل كلاس JavaScript"""
        # البحث عن اسم الكلاس
        name_node = None
        for child in node.children:
            if child.type == "identifier":
                name_node = child
                break
        
        class_name = content[name_node.start_byte:name_node.end_byte] if name_node else "anonymous"
        
        element = CodeElement(
            name=class_name,
            element_type="class",
            start_line=node.start_point[0] + 1,
            end_line=node.end_point[0] + 1
        )
        
        # استخراج الكود
        element.code = content[node.start_byte:node.end_byte]
        
        return element


class CodeAnalyzer:
    """المحلل الرئيسي للكود"""
    
    def __init__(self):
        self.analyzers = {
            "python": PythonAnalyzer(),
            "javascript": JavaScriptAnalyzer()
        }
    
    def analyze_file(self, file_path: Union[str, Path]) -> List[CodeElement]:
        """تحليل ملف كود وإرجاع قائمة بالعناصر"""
        file_path = Path(file_path)
        
        # تحديد نوع اللغة من الامتداد
        language = self._detect_language(file_path)
        
        if language not in self.analyzers:
            print(f"اللغة {language} غير مدعومة")
            return []
        
        analyzer = self.analyzers[language]
        return analyzer.analyze_file(file_path)
    
    def analyze_directory(self, directory_path: Union[str, Path]) -> Dict[str, List[CodeElement]]:
        """تحليل مجلد كامل وإرجاع قاموس بالملفات والعناصر"""
        directory_path = Path(directory_path)
        results = {}
        
        if not directory_path.exists() or not directory_path.is_dir():
            return results
        
        # البحث عن جميع الملفات المدعومة
        for language, config in SUPPORTED_LANGUAGES.items():
            for extension in config["extensions"]:
                for file_path in directory_path.rglob(f"*{extension}"):
                    elements = self.analyze_file(file_path)
                    if elements:
                        results[str(file_path)] = elements
        
        return results
    
    def _detect_language(self, file_path: Path) -> Optional[str]:
        """تحديد لغة البرمجة من امتداد الملف"""
        extension = file_path.suffix.lower()
        
        for language, config in SUPPORTED_LANGUAGES.items():
            if extension in config["extensions"]:
                return language
        
        return None
    
    def get_element_context(self, element: CodeElement) -> Dict[str, Any]:
        """الحصول على سياق العنصر لتوليد التوثيق"""
        return {
            "name": element.name,
            "type": element.element_type,
            "parameters": [param["name"] for param in element.parameters],
            "parameter_details": element.parameters,
            "return_type": element.return_type,
            "exceptions": element.exceptions,
            "docstring": element.docstring,
            "has_docstring": element.docstring is not None,
            "current_docstring": element.docstring,
            "code": element.code,
            "start_line": element.start_line,
            "end_line": element.end_line
        }


# إنشاء instance مشترك
code_analyzer = CodeAnalyzer()

