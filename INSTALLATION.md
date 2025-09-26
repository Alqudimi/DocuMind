# دليل التثبيت والتشغيل - DocuMind

## متطلبات النظام

### الحد الأدنى:
- **نظام التشغيل**: Linux, macOS, Windows 10+
- **Python**: 3.11 أو أحدث
- **الذاكرة**: 4GB RAM
- **مساحة القرص**: 2GB مساحة فارغة

### الموصى به:
- **الذاكرة**: 8GB RAM أو أكثر
- **معالج الرسوميات**: GPU مع دعم CUDA (اختياري للأداء الأفضل)
- **مساحة القرص**: 5GB مساحة فارغة

## خطوات التثبيت

### 1. استخراج المشروع
```bash
# استخراج الملف المضغوط
tar -xzf documind_project.tar.gz
cd documind/
```

### 2. إنشاء البيئة الافتراضية
```bash
# إنشاء بيئة افتراضية جديدة
python3.11 -m venv venv

# تفعيل البيئة الافتراضية
# على Linux/macOS:
source venv/bin/activate

# على Windows:
venv\Scripts\activate
```

### 3. تثبيت التبعيات
```bash
# تثبيت جميع التبعيات المطلوبة
pip install -r requirements.txt

# تثبيت تبعيات واجهة الويب (اختياري)
npm install
```

### 4. التحقق من التثبيت
```bash
# التحقق من عمل واجهة سطر الأوامر
python -m src.cli.main --help

# عرض حالة النظام
python -m src.cli.main status
```

## التشغيل

### واجهة سطر الأوامر (CLI)

#### الأوامر الأساسية:

```bash
# عرض النماذج المتاحة
python -m src.cli.main models

# تحليل ملف
python -m src.cli.main analyze path/to/your/file.py

# توليد التوثيق
python -m src.cli.main generate path/to/your/file.py

# تقييم جودة التوثيق
python -m src.cli.main evaluate path/to/your/file.py
```

#### أمثلة متقدمة:

```bash
# توليد التوثيق مع تحديد النموذج والقالب
python -m src.cli.main generate mycode.py --model codet5 --template google

# تحليل مجلد كامل
python -m src.cli.main analyze ./src/ --output analysis_report.json

# تقييم مجلد مع حفظ التقرير
python -m src.cli.main evaluate ./src/ --output quality_report.json
```

### واجهة الويب

#### تشغيل الخادم:
```bash
# الانتقال إلى مجلد واجهة الويب
cd src/web_ui/

# تشغيل الخادم
python app.py
```

#### الوصول للواجهة:
- افتح المتصفح واذهب إلى: `http://localhost:8000`
- ستظهر لك واجهة تفاعلية لاستخدام جميع ميزات DocuMind

## إدارة النماذج

### تنزيل النماذج:
```bash
# تنزيل نموذج CodeT5
python -m src.cli.main download codet5

# تنزيل نموذج Phi
python -m src.cli.main download phi
```

### تحميل النماذج:
```bash
# تحميل نموذج إلى الذاكرة
python -m src.cli.main load codet5
```

**ملاحظة**: النماذج كبيرة الحجم وقد تستغرق وقتاً في التنزيل والتحميل.

## استكشاف الأخطاء

### مشاكل شائعة وحلولها:

#### 1. خطأ في تثبيت tree-sitter:
```bash
# إعادة تثبيت tree-sitter
pip uninstall tree-sitter tree-sitter-languages
pip install tree-sitter tree-sitter-languages
```

#### 2. مشاكل في الذاكرة:
- تأكد من توفر ذاكرة كافية (4GB على الأقل)
- أغلق التطبيقات الأخرى قبل تحميل النماذج الكبيرة

#### 3. مشاكل في النماذج:
```bash
# مسح cache النماذج
rm -rf models/
rm -rf ~/.cache/huggingface/

# إعادة تنزيل النماذج
python -m src.cli.main download codet5
```

#### 4. مشاكل في واجهة الويب:
```bash
# التحقق من تشغيل الخادم
netstat -tlnp | grep 8000

# إعادة تشغيل الخادم
pkill -f "python app.py"
python src/web_ui/app.py
```

## التخصيص

### إضافة لغة برمجة جديدة:
1. عدل ملف `config/settings.py`
2. أضف اللغة الجديدة إلى `SUPPORTED_LANGUAGES`
3. أضف قوالب التوثيق المناسبة

### تخصيص قوالب التوثيق:
1. عدل `DOCSTRING_TEMPLATES` في `config/settings.py`
2. أضف القوالب الجديدة أو عدل الموجودة

### تغيير إعدادات الخادم:
1. عدل `WEB_UI_HOST` و `WEB_UI_PORT` في `config/settings.py`
2. أعد تشغيل الخادم

## الأداء والتحسين

### نصائح لتحسين الأداء:
1. **استخدم GPU**: إذا كان متاحاً، سيحسن أداء النماذج بشكل كبير
2. **النماذج الأصغر**: استخدم النماذج الأصغر للملفات البسيطة
3. **المعالجة المجمعة**: عالج عدة ملفات مرة واحدة بدلاً من ملف واحد

### مراقبة الأداء:
```bash
# مراقبة استخدام الذاكرة
htop

# مراقبة استخدام GPU (إذا كان متاحاً)
nvidia-smi
```

## الدعم والمساعدة

### الحصول على المساعدة:
```bash
# عرض مساعدة الأمر
python -m src.cli.main --help
python -m src.cli.main COMMAND --help
```

### ملفات السجل:
- سجلات النظام: `logs/documind.log`
- سجلات الأخطاء: `logs/errors.log`

### الإبلاغ عن المشاكل:
1. تحقق من ملفات السجل
2. جرب الحلول في قسم استكشاف الأخطاء
3. اجمع معلومات النظام والخطأ
4. أبلغ عن المشكلة مع التفاصيل الكاملة

---

**نصيحة**: ابدأ بالأمثلة البسيطة واختبر النظام قبل استخدامه على مشاريع كبيرة.

