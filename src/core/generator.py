
"""
وحدة توليد التوثيق البرمجي
"""

from typing import Dict, List, Any, Optional
from pathlib import Path

from config.settings import DOCSTRING_TEMPLATES, SUPPORTED_LANGUAGES
from .models import model_manager
from .analyzer import CodeElement, code_analyzer


class DocstringGenerator:
    """مولد التوثيق البرمجي"""
    
    def __init__(self):
        self.templates = DOCSTRING_TEMPLATES
    
    def generate_for_element(self, element: CodeElement, language: str = "python", 
                           template_style: str = "google") -> str:
        """توليد docstring لعنصر كود محدد"""
        
        # الحصول على سياق العنصر
        context = code_analyzer.get_element_context(element)
        
        # توليد التوثيق باستخدام النموذج
        if model_manager.current_pipeline:
            generated_docstring = model_manager.generate_docstring(element.code, context)
        else:
            # fallback إلى توليد بسيط إذا لم يكن النموذج متاحاً
            generated_docstring = self._generate_simple_docstring(context, language)
        
        # تطبيق القالب
        formatted_docstring = self._apply_template(
            generated_docstring, context, template_style, element.element_type
        )
        
        return formatted_docstring
    
    def generate_for_file(self, file_path: str, language: str = None, 
                         template_style: str = None) -> Dict[str, str]:
        """توليد التوثيق لجميع العناصر في ملف"""
        
        # تحليل الملف
        elements = code_analyzer.analyze_file(file_path)
        
        if not elements:
            return {}
        
        # تحديد اللغة والقالب
        if not language:
            language = self._detect_language_from_file(file_path)
        
        if not template_style:
            template_style = SUPPORTED_LANGUAGES.get(language, {}).get("docstring_style", "google")
        
        results = {}
        
        # توليد التوثيق لكل عنصر
        for element in elements:
            docstring = self.generate_for_element(element, language, template_style)
            results[f"{element.name}_{element.start_line}"] = {
                "element": element,
                "docstring": docstring,
                "original_docstring": element.docstring
            }
        
        return results
    
    def generate_for_directory(self, directory_path: str, language: str = None,
                             template_style: str = None) -> Dict[str, Dict[str, str]]:
        """توليد التوثيق لجميع الملفات في مجلد"""
        
        # تحليل المجلد
        file_elements = code_analyzer.analyze_directory(directory_path)
        
        results = {}
        
        for file_path, elements in file_elements.items():
            file_results = {}
            
            # تحديد اللغة والقالب للملف
            file_language = language or self._detect_language_from_file(file_path)
            file_template = template_style or SUPPORTED_LANGUAGES.get(file_language, {}).get("docstring_style", "google")
            
            # توليد التوثيق لكل عنصر في الملف
            for element in elements:
                docstring = self.generate_for_element(element, file_language, file_template)
                file_results[f"{element.name}_{element.start_line}"] = {
                    "element": element,
                    "docstring": docstring,
                    "original_docstring": element.docstring
                }
            
            results[file_path] = file_results
        
        return results
    
    def _generate_simple_docstring(self, context: Dict[str, Any], language: str) -> str:
        """توليد docstring بسيط بدون نموذج AI"""
        
        element_type = context.get("type", "function")
        name = context.get("name", "unknown")
        parameters = context.get("parameters", [])
        return_type = context.get("return_type")
        
        if element_type == "function" or element_type == "method":
            description = f"وصف الدالة {name}"
            
            if parameters:
                description += f"\n\nالمعاملات:\n"
                for param in parameters:
                    description += f"    {param}: وصف المعامل\n"
            
            if return_type and return_type != "None":
                description += f"\nالإرجاع:\n    {return_type}: وصف القيمة المرجعة"
            
            exceptions = context.get("exceptions", [])
            if exceptions:
                description += f"\n\nالاستثناءات:\n"
                for exc in exceptions:
                    description += f"    {exc}: وصف الاستثناء\n"
        
        elif element_type == "class":
            description = f"وصف الكلاس {name}"
        
        else:
            description = f"وصف العنصر {name}"
        
        return description
    
    def _apply_template(self, content: str, context: Dict[str, Any], 
                       template_style: str, element_type: str) -> str:
        """تطبيق قالب التوثيق على المحتوى"""
        
        if template_style not in self.templates:
            return content
        
        template_dict = self.templates[template_style]
        
        if element_type not in template_dict:
            element_type = "function"  # fallback
        
        template = template_dict.get(element_type, content)
        
        # إعداد المتغيرات للقالب
        template_vars = {
            "description": content,
            "args": self._format_args(context.get("parameter_details", []), template_style),
            "returns": context.get("return_type", "None"),
            "raises": self._format_exceptions(context.get("exceptions", []), template_style),
            "attributes": "",  # للكلاسات
            "params": self._format_params_jsdoc(context.get("parameter_details", [])),
            "return_description": "وصف القيمة المرجعة"
        }
        
        try:
            return template.format(**template_vars)
        except KeyError:
            # إذا فشل التنسيق، إرجاع المحتوى الأصلي
            return content
    
    def _format_args(self, parameters: List[Dict[str, Any]], template_style: str) -> str:
        """تنسيق المعاملات لقالب Google Style"""
        if not parameters:
            return ""
        
        formatted_args = []
        for param in parameters:
            param_name = param.get("name", "")
            param_type = param.get("type", "")
            
            if param_type:
                formatted_args.append(f"    {param_name} ({param_type}): وصف المعامل")
            else:
                formatted_args.append(f"    {param_name}: وصف المعامل")
        
        return "\n".join(formatted_args)
    
    def _format_params_jsdoc(self, parameters: List[Dict[str, Any]]) -> str:
        """تنسيق المعاملات لقالب JSDoc"""
        if not parameters:
            return ""
        
        formatted_params = []
        for param in parameters:
            param_name = param.get("name", "")
            param_type = param.get("type", "any")
            
            formatted_params.append(f" * @param {{{param_type}}} {param_name} - وصف المعامل")
        
        return "\n".join(formatted_params)
    
    def _format_exceptions(self, exceptions: List[str], template_style: str) -> str:
        """تنسيق الاستثناءات للقوالب"""
        if not exceptions:
            return ""
        
        if template_style == "google":
            formatted_excs = []
            for exc in exceptions:
                formatted_excs.append(f"    {exc}: وصف الاستثناء")
            return "\n".join(formatted_excs)
        elif template_style == "jsdoc":
            formatted_excs = []
            for exc in exceptions:
                formatted_excs.append(f" * @throws {{{exc}}} - وصف الاستثناء")
            return "\n".join(formatted_excs)
        
        return ", ".join(exceptions)
    
    def _detect_language_from_file(self, file_path: str) -> str:
        """تحديد لغة البرمجة من مسار الملف"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()
        
        for language, config in SUPPORTED_LANGUAGES.items():
            if extension in config["extensions"]:
                return language
        
        return "python"  # fallback


class DocumentationUpdater:
    """محدث التوثيق في الملفات"""
    
    def __init__(self):
        self.generator = DocstringGenerator()
    
    def update_file(self, file_path: str, backup: bool = True) -> bool:
        """تحديث التوثيق في ملف"""
        try:
            file_path = Path(file_path)
            
            if backup:
                backup_path = file_path.with_suffix(file_path.suffix + ".backup")
                backup_path.write_text(file_path.read_text(encoding='utf-8'), encoding='utf-8')
            
            # قراءة الملف
            content = file_path.read_text(encoding='utf-8')
            lines = content.split('\n')
            
            # تحليل العناصر
            elements = code_analyzer.analyze_file(file_path)
            
            if not elements:
                return False
            
            # تحديد اللغة
            language = self.generator._detect_language_from_file(str(file_path))
            template_style = SUPPORTED_LANGUAGES.get(language, {}).get("docstring_style", "google")
            
            # تحديث التوثيق لكل عنصر
            updated_lines = lines.copy()
            offset = 0  # لتتبع التغييرات في أرقام الأسطر
            
            for element in sorted(elements, key=lambda x: x.start_line):
                if not element.docstring:  # فقط إضافة توثيق للعناصر التي لا تحتوي على توثيق
                    new_docstring = self.generator.generate_for_element(element, language, template_style)
                    
                    # إدراج التوثيق
                    insert_line = element.start_line + offset
                    
                    if language == "python":
                        # إدراج بعد تعريف الدالة/الكلاس
                        docstring_lines = [f'    """{new_docstring}"""']
                    else:  # JavaScript
                        # إدراج قبل تعريف الدالة/الكلاس
                        insert_line = element.start_line - 1 + offset
                        docstring_lines = new_docstring.split('\n')
                    
                    # إدراج الأسطر الجديدة
                    for i, line in enumerate(docstring_lines):
                        updated_lines.insert(insert_line + i, line)
                    
                    offset += len(docstring_lines)
            
            # كتابة الملف المحدث
            updated_content = '\n'.join(updated_lines)
            file_path.write_text(updated_content, encoding='utf-8')
            
            return True
            
        except Exception as e:
            print(f"خطأ في تحديث الملف {file_path}: {e}")
            return False
    
    def update_directory(self, directory_path: str, backup: bool = True) -> Dict[str, bool]:
        """تحديث التوثيق في جميع ملفات المجلد"""
        directory_path = Path(directory_path)
        results = {}
        
        # البحث عن جميع الملفات المدعومة
        for language, config in SUPPORTED_LANGUAGES.items():
            for extension in config["extensions"]:
                for file_path in directory_path.rglob(f"*{extension}"):
                    success = self.update_file(str(file_path), backup)
                    results[str(file_path)] = success
        
        return results


# إنشاء instances مشتركة
docstring_generator = DocstringGenerator()
documentation_updater = DocumentationUpdater()

