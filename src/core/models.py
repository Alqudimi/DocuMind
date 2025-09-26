
"""
وحدة إدارة النماذج اللغوية الكبيرة (LLMs)
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
import torch

from config.settings import SUPPORTED_MODELS, MODELS_DIR


class ModelManager:
    """مدير النماذج اللغوية الكبيرة"""
    
    def __init__(self):
        self.current_model = None
        self.current_tokenizer = None
        self.current_pipeline = None
        self.models_dir = Path(MODELS_DIR)
        self.models_dir.mkdir(exist_ok=True)
        
    def list_available_models(self) -> Dict[str, Dict[str, str]]:
        """إرجاع قائمة بالنماذج المتاحة"""
        return SUPPORTED_MODELS
    
    def is_model_downloaded(self, model_key: str) -> bool:
        """التحقق من وجود النموذج محلياً"""
        if model_key not in SUPPORTED_MODELS:
            return False
            
        model_path = self.models_dir / model_key
        return model_path.exists() and any(model_path.iterdir())
    
    def download_model(self, model_key: str) -> bool:
        """تنزيل النموذج محلياً"""
        if model_key not in SUPPORTED_MODELS:
            print(f"النموذج {model_key} غير مدعوم")
            return False
            
        model_info = SUPPORTED_MODELS[model_key]
        model_id = model_info["model_id"]
        
        # تخطي النموذج المخصص للآن
        if model_key == "documind":
            print("النموذج المخصص DocuMind غير متوفر حالياً")
            return False
            
        try:
            print(f"جاري تنزيل النموذج {model_info['name']}...")
            
            # تنزيل النموذج والمحلل اللغوي
            model_path = self.models_dir / model_key
            model_path.mkdir(exist_ok=True)
            
            # تنزيل المحلل اللغوي
            tokenizer = AutoTokenizer.from_pretrained(model_id)
            tokenizer.save_pretrained(model_path)
            
            # تنزيل النموذج
            model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
            model.save_pretrained(model_path)
            
            print(f"تم تنزيل النموذج {model_info['name']} بنجاح")
            return True
            
        except Exception as e:
            print(f"خطأ في تنزيل النموذج: {e}")
            return False
    
    def load_model(self, model_key: str) -> bool:
        """تحميل النموذج إلى الذاكرة"""
        if not self.is_model_downloaded(model_key):
            print(f"النموذج {model_key} غير موجود محلياً. جاري التنزيل...")
            if not self.download_model(model_key):
                return False
        
        try:
            model_path = self.models_dir / model_key
            
            print(f"جاري تحميل النموذج {SUPPORTED_MODELS[model_key]['name']}...")
            
            # تحميل المحلل اللغوي والنموذج
            self.current_tokenizer = AutoTokenizer.from_pretrained(model_path)
            self.current_model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
            
            # إنشاء pipeline للتوليد
            self.current_pipeline = pipeline(
                "text2text-generation",
                model=self.current_model,
                tokenizer=self.current_tokenizer,
                device=0 if torch.cuda.is_available() else -1
            )
            
            print(f"تم تحميل النموذج {SUPPORTED_MODELS[model_key]['name']} بنجاح")
            return True
            
        except Exception as e:
            print(f"خطأ في تحميل النموذج: {e}")
            return False
    
    def generate_docstring(self, code_snippet: str, context: Dict[str, Any]) -> str:
        """توليد docstring للكود المعطى"""
        if not self.current_pipeline:
            return "خطأ: لم يتم تحميل أي نموذج"
        
        try:
            # إنشاء prompt للنموذج
            prompt = self._create_prompt(code_snippet, context)
            
            # توليد النص
            result = self.current_pipeline(
                prompt,
                max_length=200,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True
            )
            
            generated_text = result[0]['generated_text']
            
            # تنظيف النص المولد
            docstring = self._clean_generated_text(generated_text, prompt)
            
            return docstring
            
        except Exception as e:
            return f"خطأ في توليد التوثيق: {e}"
    
    def _create_prompt(self, code_snippet: str, context: Dict[str, Any]) -> str:
        """إنشاء prompt للنموذج"""
        function_name = context.get('name', 'unknown')
        parameters = context.get('parameters', [])
        return_type = context.get('return_type', 'None')
        
        prompt = f"""Generate a docstring for this function:

Function name: {function_name}
Parameters: {', '.join(parameters)}
Return type: {return_type}

Code:
{code_snippet}

Docstring:"""
        
        return prompt
    
    def _clean_generated_text(self, generated_text: str, prompt: str) -> str:
        """تنظيف النص المولد من النموذج"""
        # إزالة الـ prompt من النص المولد
        if prompt in generated_text:
            docstring = generated_text.replace(prompt, "").strip()
        else:
            docstring = generated_text.strip()
        
        # تنظيف إضافي
        if docstring.startswith('"""'):
            docstring = docstring[3:]
        if docstring.endswith('"""'):
            docstring = docstring[:-3]
            
        return docstring.strip()
    
    def get_model_info(self) -> Optional[Dict[str, str]]:
        """الحصول على معلومات النموذج المحمل حالياً"""
        if not self.current_model:
            return None
            
        # البحث عن النموذج المحمل
        for key, info in SUPPORTED_MODELS.items():
            model_path = self.models_dir / key
            if model_path.exists():
                return {
                    "key": key,
                    "name": info["name"],
                    "description": info["description"]
                }
        
        return None


# إنشاء instance مشترك
model_manager = ModelManager()

