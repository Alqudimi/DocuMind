
"""
تطبيق واجهة الويب لـ DocuMind
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import sys
import tempfile
import shutil
from pathlib import Path

# إضافة مسار المشروع إلى sys.path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.settings import WEB_UI_HOST, WEB_UI_PORT, SUPPORTED_MODELS, SUPPORTED_LANGUAGES
from src.core.models import model_manager
from src.core.analyzer import code_analyzer
from src.core.generator import docstring_generator, documentation_updater
from src.core.evaluator import documentation_evaluator

app = FastAPI(
    title="DocuMind Web UI",
    description="واجهة الويب لمشروع DocuMind - المساعد الذكي للتوثيق البرمجي",
    version="1.0.0"
)

# إعداد CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# نماذج البيانات
class AnalyzeRequest(BaseModel):
    code: str
    language: Optional[str] = None

class GenerateRequest(BaseModel):
    code: str
    language: Optional[str] = None
    template_style: Optional[str] = None

class EvaluateRequest(BaseModel):
    code: str
    language: Optional[str] = None

class ModelLoadRequest(BaseModel):
    model_key: str

# المسارات الأساسية
@app.get("/")
async def root():
    """الصفحة الرئيسية"""
    return {"message": "مرحباً بك في DocuMind Web UI"}

@app.get("/health")
async def health_check():
    """فحص صحة النظام"""
    return {
        "status": "healthy",
        "models_available": len(SUPPORTED_MODELS),
        "languages_supported": len(SUPPORTED_LANGUAGES)
    }

# مسارات النماذج
@app.get("/api/models")
async def get_models():
    """الحصول على قائمة النماذج المتاحة"""
    models = []
    for key, info in SUPPORTED_MODELS.items():
        models.append({
            "key": key,
            "name": info["name"],
            "description": info["description"],
            "downloaded": model_manager.is_model_downloaded(key),
            "loaded": False  # يمكن تحسينه لاحقاً
        })
    return {"models": models}

@app.post("/api/models/download/{model_key}")
async def download_model(model_key: str):
    """تنزيل نموذج محدد"""
    if model_key not in SUPPORTED_MODELS:
        raise HTTPException(status_code=404, detail="النموذج غير موجود")
    
    success = model_manager.download_model(model_key)
    
    if success:
        return {"message": f"تم تنزيل النموذج {SUPPORTED_MODELS[model_key]['name']} بنجاح"}
    else:
        raise HTTPException(status_code=500, detail="فشل في تنزيل النموذج")

@app.post("/api/models/load")
async def load_model(request: ModelLoadRequest):
    """تحميل نموذج إلى الذاكرة"""
    if request.model_key not in SUPPORTED_MODELS:
        raise HTTPException(status_code=404, detail="النموذج غير موجود")
    
    success = model_manager.load_model(request.model_key)
    
    if success:
        return {"message": f"تم تحميل النموذج {SUPPORTED_MODELS[request.model_key]['name']} بنجاح"}
    else:
        raise HTTPException(status_code=500, detail="فشل في تحميل النموذج")

@app.get("/api/models/status")
async def get_model_status():
    """الحصول على حالة النموذج المحمل حالياً"""
    model_info = model_manager.get_model_info()
    return {"current_model": model_info}

# مسارات التحليل
@app.post("/api/analyze")
async def analyze_code(request: AnalyzeRequest):
    """تحليل الكود وإرجاع العناصر القابلة للتوثيق"""
    try:
        # إنشاء ملف مؤقت
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(request.code)
            temp_file_path = temp_file.name
        
        # تحليل الكود
        elements = code_analyzer.analyze_file(temp_file_path)
        
        # تنظيف الملف المؤقت
        os.unlink(temp_file_path)
        
        # تحويل العناصر إلى قاموس
        result = []
        for element in elements:
            result.append({
                "name": element.name,
                "type": element.element_type,
                "start_line": element.start_line,
                "end_line": element.end_line,
                "parameters": element.parameters,
                "return_type": element.return_type,
                "has_docstring": element.docstring is not None,
                "current_docstring": element.docstring
            })
        
        return {"elements": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في تحليل الكود: {str(e)}")

# مسارات التوليد
@app.post("/api/generate")
async def generate_documentation(request: GenerateRequest):
    """توليد التوثيق للكود"""
    try:
        # إنشاء ملف مؤقت
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(request.code)
            temp_file_path = temp_file.name
        
        # توليد التوثيق
        results = docstring_generator.generate_for_file(
            temp_file_path, 
            request.language, 
            request.template_style
        )
        
        # تنظيف الملف المؤقت
        os.unlink(temp_file_path)
        
        # تحويل النتائج إلى تنسيق مناسب
        generated_docs = []
        for key, result in results.items():
            element = result['element']
            generated_docs.append({
                "element_name": element.name,
                "element_type": element.element_type,
                "line_number": element.start_line,
                "generated_docstring": result['docstring'],
                "original_docstring": result['original_docstring']
            })
        
        return {"generated_documentation": generated_docs}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في توليد التوثيق: {str(e)}")

# مسارات التقييم
@app.post("/api/evaluate")
async def evaluate_documentation(request: EvaluateRequest):
    """تقييم جودة التوثيق"""
    try:
        # إنشاء ملف مؤقت
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(request.code)
            temp_file_path = temp_file.name
        
        # تقييم التوثيق
        report = documentation_evaluator.evaluate_file(temp_file_path)
        
        # تنظيف الملف المؤقت
        os.unlink(temp_file_path)
        
        return {"evaluation_report": report}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في تقييم التوثيق: {str(e)}")

# مسارات رفع الملفات
@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """رفع ملف كود لتحليله"""
    try:
        # التحقق من نوع الملف
        allowed_extensions = []
        for lang_config in SUPPORTED_LANGUAGES.values():
            allowed_extensions.extend(lang_config["extensions"])
        
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"نوع الملف غير مدعوم. الأنواع المدعومة: {', '.join(allowed_extensions)}"
            )
        
        # قراءة محتوى الملف
        content = await file.read()
        code = content.decode('utf-8')
        
        # تحليل الكود
        with tempfile.NamedTemporaryFile(mode='w', suffix=file_extension, delete=False) as temp_file:
            temp_file.write(code)
            temp_file_path = temp_file.name
        
        elements = code_analyzer.analyze_file(temp_file_path)
        
        # تنظيف الملف المؤقت
        os.unlink(temp_file_path)
        
        # تحويل العناصر إلى قاموس
        result = []
        for element in elements:
            result.append({
                "name": element.name,
                "type": element.element_type,
                "start_line": element.start_line,
                "end_line": element.end_line,
                "parameters": element.parameters,
                "return_type": element.return_type,
                "has_docstring": element.docstring is not None,
                "current_docstring": element.docstring
            })
        
        return {
            "filename": file.filename,
            "code": code,
            "elements": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في معالجة الملف: {str(e)}")

# مسارات الإعدادات
@app.get("/api/settings")
async def get_settings():
    """الحصول على إعدادات النظام"""
    return {
        "supported_models": SUPPORTED_MODELS,
        "supported_languages": SUPPORTED_LANGUAGES,
        "current_model": model_manager.get_model_info()
    }

# تشغيل التطبيق
if __name__ == "__main__":
    import uvicorn
    
    print("جاري تشغيل DocuMind Web UI...")
    print(f"الواجهة متاحة على: http://{WEB_UI_HOST}:{WEB_UI_PORT}")
    
    uvicorn.run(
        "app:app",
        host=WEB_UI_HOST,
        port=WEB_UI_PORT,
        reload=True
    )

