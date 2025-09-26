
"""
وحدة تقييم جودة التوثيق البرمجي
"""

import re
from typing import Dict, List, Any, Tuple
from pathlib import Path

from .analyzer import code_analyzer, CodeElement


class DocumentationEvaluator:
    """مقيم جودة التوثيق البرمجي"""
    
    def __init__(self):
        self.quality_criteria = {
            "has_description": 2.0,      # وجود وصف
            "has_parameters": 1.5,       # توثيق المعاملات
            "has_return_info": 1.5,      # توثيق القيمة المرجعة
            "has_examples": 1.0,         # وجود أمثلة
            "proper_length": 1.0,        # طول مناسب
            "clear_language": 1.0,       # لغة واضحة
            "follows_style": 1.5,        # اتباع نمط التوثيق
            "no_typos": 1.0             # عدم وجود أخطاء إملائية
        }
    
    def evaluate_element(self, element: CodeElement) -> Dict[str, Any]:
        """تقييم جودة توثيق عنصر واحد"""
        if not element.docstring:
            return {
                "has_documentation": False,
                "quality_score": 0.0,
                "coverage_score": 0.0,
                "issues": ["لا يوجد توثيق"],
                "suggestions": ["إضافة توثيق للعنصر"]
            }
        
        docstring = element.docstring.strip()
        issues = []
        suggestions = []
        quality_scores = {}
        
        # تقييم وجود الوصف
        has_description = len(docstring) > 10
        quality_scores["has_description"] = 1.0 if has_description else 0.0
        if not has_description:
            issues.append("الوصف قصير جداً أو غير موجود")
            suggestions.append("إضافة وصف أكثر تفصيلاً للعنصر")
        
        # تقييم توثيق المعاملات
        if element.parameters:
            has_param_docs = self._check_parameter_documentation(docstring, element.parameters)
            quality_scores["has_parameters"] = 1.0 if has_param_docs else 0.0
            if not has_param_docs:
                issues.append("المعاملات غير موثقة")
                suggestions.append("إضافة توثيق للمعاملات")
        else:
            quality_scores["has_parameters"] = 1.0  # لا توجد معاملات للتوثيق
        
        # تقييم توثيق القيمة المرجعة
        if element.element_type in ["function", "method"] and element.return_type != "None":
            has_return_docs = self._check_return_documentation(docstring)
            quality_scores["has_return_info"] = 1.0 if has_return_docs else 0.0
            if not has_return_docs:
                issues.append("القيمة المرجعة غير موثقة")
                suggestions.append("إضافة توثيق للقيمة المرجعة")
        else:
            quality_scores["has_return_info"] = 1.0  # لا توجد قيمة مرجعة للتوثيق
        
        # تقييم وجود أمثلة
        has_examples = self._check_examples(docstring)
        quality_scores["has_examples"] = 1.0 if has_examples else 0.0
        if not has_examples:
            suggestions.append("إضافة أمثلة لتوضيح الاستخدام")
        
        # تقييم الطول المناسب
        proper_length = 20 <= len(docstring) <= 500
        quality_scores["proper_length"] = 1.0 if proper_length else 0.5
        if len(docstring) < 20:
            issues.append("التوثيق قصير جداً")
        elif len(docstring) > 500:
            issues.append("التوثيق طويل جداً")
        
        # تقييم وضوح اللغة
        clear_language = self._check_language_clarity(docstring)
        quality_scores["clear_language"] = clear_language
        if clear_language < 0.7:
            issues.append("اللغة غير واضحة أو معقدة")
            suggestions.append("تبسيط اللغة وجعلها أكثر وضوحاً")
        
        # تقييم اتباع نمط التوثيق
        follows_style = self._check_style_compliance(docstring, element)
        quality_scores["follows_style"] = follows_style
        if follows_style < 0.7:
            issues.append("لا يتبع نمط التوثيق المحدد")
            suggestions.append("تحديث التوثيق ليتبع النمط المحدد")
        
        # تقييم الأخطاء الإملائية
        no_typos = self._check_spelling(docstring)
        quality_scores["no_typos"] = no_typos
        if no_typos < 0.8:
            issues.append("يحتوي على أخطاء إملائية محتملة")
            suggestions.append("مراجعة الإملاء والنحو")
        
        # حساب النقاط الإجمالية
        total_score = sum(
            score * self.quality_criteria[criterion]
            for criterion, score in quality_scores.items()
        )
        max_score = sum(self.quality_criteria.values())
        quality_score = (total_score / max_score) * 10
        
        return {
            "has_documentation": True,
            "quality_score": quality_score,
            "coverage_score": 1.0,
            "detailed_scores": quality_scores,
            "issues": issues,
            "suggestions": suggestions,
            "docstring_length": len(docstring)
        }
    
    def evaluate_file(self, file_path: str) -> Dict[str, Any]:
        """تقييم جودة التوثيق في ملف"""
        elements = code_analyzer.analyze_file(file_path)
        
        if not elements:
            return {
                "file_path": file_path,
                "total_elements": 0,
                "documented_elements": 0,
                "coverage_percentage": 0.0,
                "quality_score": 0.0,
                "element_reports": [],
                "issues": ["لا توجد عناصر قابلة للتوثيق"],
                "suggestions": []
            }
        
        element_reports = []
        documented_count = 0
        total_quality = 0.0
        
        for element in elements:
            report = self.evaluate_element(element)
            report["element_name"] = element.name
            report["element_type"] = element.element_type
            report["line_number"] = element.start_line
            
            element_reports.append(report)
            
            if report["has_documentation"]:
                documented_count += 1
                total_quality += report["quality_score"]
        
        coverage_percentage = (documented_count / len(elements)) * 100
        average_quality = total_quality / documented_count if documented_count > 0 else 0.0
        
        # تجميع المشاكل والاقتراحات
        all_issues = []
        all_suggestions = []
        
        for report in element_reports:
            all_issues.extend(report["issues"])
            all_suggestions.extend(report["suggestions"])
        
        # إزالة التكرارات
        unique_issues = list(set(all_issues))
        unique_suggestions = list(set(all_suggestions))
        
        return {
            "file_path": file_path,
            "total_elements": len(elements),
            "documented_elements": documented_count,
            "coverage_percentage": coverage_percentage,
            "quality_score": average_quality,
            "element_reports": element_reports,
            "issues": unique_issues,
            "suggestions": unique_suggestions
        }
    
    def evaluate_directory(self, directory_path: str) -> Dict[str, Any]:
        """تقييم جودة التوثيق في مجلد"""
        file_elements = code_analyzer.analyze_directory(directory_path)
        
        if not file_elements:
            return {
                "directory_path": directory_path,
                "total_files": 0,
                "file_reports": {},
                "overall_coverage": 0.0,
                "overall_quality": 0.0,
                "summary": "لا توجد ملفات قابلة للتحليل"
            }
        
        file_reports = {}
        total_elements = 0
        total_documented = 0
        total_quality = 0.0
        quality_count = 0
        
        for file_path in file_elements.keys():
            report = self.evaluate_file(file_path)
            file_reports[file_path] = report
            
            total_elements += report["total_elements"]
            total_documented += report["documented_elements"]
            
            if report["documented_elements"] > 0:
                total_quality += report["quality_score"] * report["documented_elements"]
                quality_count += report["documented_elements"]
        
        overall_coverage = (total_documented / total_elements) * 100 if total_elements > 0 else 0.0
        overall_quality = total_quality / quality_count if quality_count > 0 else 0.0
        
        return {
            "directory_path": directory_path,
            "total_files": len(file_reports),
            "total_elements": total_elements,
            "total_documented": total_documented,
            "file_reports": file_reports,
            "overall_coverage": overall_coverage,
            "overall_quality": overall_quality,
            "summary": f"تم تحليل {len(file_reports)} ملف بإجمالي {total_elements} عنصر"
        }
    
    def _check_parameter_documentation(self, docstring: str, parameters: List[Dict]) -> bool:
        """التحقق من توثيق المعاملات"""
        docstring_lower = docstring.lower()
        
        # البحث عن كلمات مفتاحية تدل على توثيق المعاملات
        param_keywords = ["args:", "arguments:", "parameters:", "param", "@param"]
        
        has_param_section = any(keyword in docstring_lower for keyword in param_keywords)
        
        if not has_param_section:
            return False
        
        # التحقق من ذكر أسماء المعاملات
        param_names = [param["name"] for param in parameters]
        mentioned_params = sum(1 for name in param_names if name in docstring_lower)
        
        return mentioned_params >= len(param_names) * 0.5  # على الأقل 50% من المعاملات
    
    def _check_return_documentation(self, docstring: str) -> bool:
        """التحقق من توثيق القيمة المرجعة"""
        docstring_lower = docstring.lower()
        
        return_keywords = ["returns:", "return:", "@returns", "@return", "يرجع", "ترجع"]
        
        return any(keyword in docstring_lower for keyword in return_keywords)
    
    def _check_examples(self, docstring: str) -> bool:
        """التحقق من وجود أمثلة"""
        docstring_lower = docstring.lower()
        
        example_keywords = ["example:", "examples:", "مثال:", "أمثلة:", ">>>", "```"]
        
        return any(keyword in docstring_lower for keyword in example_keywords)
    
    def _check_language_clarity(self, docstring: str) -> float:
        """تقييم وضوح اللغة"""
        # معايير بسيطة لتقييم وضوح اللغة
        score = 1.0
        
        # تقليل النقاط للجمل الطويلة جداً
        sentences = re.split(r'[.!?]', docstring)
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
        
        if avg_sentence_length > 20:
            score -= 0.2
        
        # تقليل النقاط للكلمات المعقدة (أكثر من 15 حرف)
        words = docstring.split()
        complex_words = [w for w in words if len(w) > 15]
        complex_ratio = len(complex_words) / len(words) if words else 0
        
        if complex_ratio > 0.1:
            score -= 0.3
        
        return max(0.0, score)
    
    def _check_style_compliance(self, docstring: str, element: CodeElement) -> float:
        """تقييم اتباع نمط التوثيق"""
        score = 1.0
        
        # التحقق من استخدام علامات التنصيص المناسبة لـ Python
        if '"""' in docstring or "'''" in docstring:
            score += 0.0  # نمط Python صحيح
        elif element.element_type in ["function", "method", "class"]:
            score -= 0.3  # نقص في استخدام النمط المناسب
        
        # التحقق من التنسيق العام
        if docstring.strip() != docstring:
            score -= 0.1  # مسافات غير ضرورية
        
        return max(0.0, score)
    
    def _check_spelling(self, docstring: str) -> float:
        """تقييم الأخطاء الإملائية (تقييم بسيط)"""
        # تقييم بسيط بناءً على وجود كلمات مشكوك فيها
        suspicious_patterns = [
            r'\b\w*\d+\w*\b',  # كلمات تحتوي على أرقام بشكل غريب
            r'\b\w{20,}\b',    # كلمات طويلة جداً
            r'[^\w\s\.\,\!\?\:\;\-\(\)\[\]\{\}\"\'`]'  # رموز غريبة
        ]
        
        score = 1.0
        
        for pattern in suspicious_patterns:
            matches = len(re.findall(pattern, docstring))
            if matches > 0:
                score -= 0.1 * matches
        
        return max(0.0, score)


# إنشاء instance مشترك
documentation_evaluator = DocumentationEvaluator()

