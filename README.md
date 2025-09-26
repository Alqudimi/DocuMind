
# DocuMind - المساعد الذكي للتوثيق البرمجي

DocuMind هو أداة ذكية ومتكاملة لتوليد التوثيق البرمجي تلقائياً من الأكواد المصدرية، مما يساعد المطورين على إنشاء توثيق واضح ومتناسق لمشاريعهم بأقل جهد ممكن.

## 🎯 الميزات الرئيسية

- **توليد تلقائي للـ Docstrings**: توليد توثيق تلقائي للدوال والكلاسات
- **دعم متعدد اللغات**: Python و JavaScript (مع إمكانية التوسع)
- **قوالب متنوعة**: دعم Google Style Docstrings و JSDoc
- **تقييم الجودة**: تحليل وتقييم جودة التوثيق الحالي
- **واجهة سطر أوامر**: CLI سهل الاستخدام
- **واجهة ويب تفاعلية**: واجهة ويب محلية للاستخدام المرئي
- **نماذج ذكية**: استخدام نماذج الذكاء الاصطناعي لتوليد توثيق عالي الجودة

## 🚀 التثبيت والإعداد

### متطلبات النظام

- Python 3.11+
- Node.js 18+ (للواجهة الأمامية)
- 4GB RAM على الأقل (للنماذج الكبيرة)

### خطوات التثبيت

1. **استنساخ المشروع**:
```bash
git clone https://github.com/Alqudimi/DocuMind.git
cd DocuMind
```

2. **إنشاء بيئة افتراضية**:
```bash
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# أو
venv\Scripts\activate  # Windows
```

3. **تثبيت التبعيات**:
```bash
pip install -r requirements.txt
npm install  # للواجهة الأمامية
```

## 📖 الاستخدام

### واجهة سطر الأوامر (CLI)

#### عرض النماذج المتاحة:
```bash
python -m src.cli.main models
```

#### تنزيل نموذج:
```bash
python -m src.cli.main download codet5
```

#### تحميل نموذج:
```bash
python -m src.cli.main load codet5
```

#### تحليل ملف:
```bash
python -m src.cli.main analyze path/to/file.py
```

#### توليد التوثيق:
```bash
python -m src.cli.main generate path/to/file.py --model codet5 --template google
```

#### تقييم جودة التوثيق:
```bash
python -m src.cli.main evaluate path/to/file.py --output report.json
```

### واجهة الويب

1. **تشغيل الخادم**:
```bash
cd src/web_ui
python app.py
```

2. **فتح المتصفح**:
```
http://localhost:8000
```

## 🏗︄1�7 بنية المشروع

```
documind/
├─┄1�7 src/
┄1�7   ├─┄1�7 cli/
┄1�7   ┄1�7   └─┄1�7 main.py         # واجهة سطر الأوامر
┄1�7   ├─┄1�7 core/
┄1�7   ┄1�7   ├─┄1�7 analyzer.py     # تحليل الكود
┄1�7   ┄1�7   ├─┄1�7 generator.py    # توليد التوثيق
┄1�7   ┄1�7   ├─┄1�7 evaluator.py    # تقييم الجودة
┄1�7   ┄1�7   └─┄1�7 models.py       # إدارة النماذج
┄1�7   ├─┄1�7 web_ui/
┄1�7   ┄1�7   ├─┄1�7 app.py          # خادم FastAPI
┄1�7   ┄1�7   └─┄1�7 static/         # الواجهة الأمامية
┄1�7   └─┄1�7 utils/
├─┄1�7 models/                 # النماذج المحملة
├─┄1�7 config/
┄1�7   └─┄1�7 settings.py         # الإعدادات
├─┄1�7 tests/                  # الاختبارات
├─┄1�7 requirements.txt        # تبعيات Python
├─┄1�7 package.json           # تبعيات Node.js
└─┄1�7 README.md
```

## 🤖 النماذج المدعومة

- **CodeT5+-220M**: نموذج متخصص في فهم وتوليد الكود
- **Phi-1.5B**: نموذج لغوي عام بحجم أكبر
- **DocuMind Custom**: نموذج مخصص (قيد التطوير)

## 🌐 اللغات المدعومة

- **Python**: دعم كامل مع Google Style Docstrings
- **JavaScript/TypeScript**: دعم JSDoc
- **المزيد قريباً**: Java, C++, Go

## 📊 أمثلة الاستخدام

### مثال Python:

**الكود الأصلي**:
```python
def calculate_sum(a, b):
    return a + b
```

**بعد التوثيق**:
```python
def calculate_sum(a, b):
    """
    حساب مجموع رقمين.

    Args:
        a (int): الرقم الأول
        b (int): الرقم الثاني

    Returns:
        int: مجموع الرقمين
    """
    return a + b
```

### مثال JavaScript:

**الكود الأصلي**:
```javascript
function multiply(x, y) {
    return x * y;
}
```

**بعد التوثيق**:
```javascript
/**
 * ضرب رقمين
 * @param {number} x - الرقم الأول
 * @param {number} y - الرقم الثاني
 * @returns {number} ناتج الضرب
 */
function multiply(x, y) {
    return x * y;
}
```

## 🔧 التخصيص

يمكن تخصيص الإعدادات من خلال ملف `config/settings.py`:

- إضافة لغات برمجة جديدة
- تخصيص قوالب التوثيق
- تعديل معايير تقييم الجودة

## 🧪 الاختبار

```bash
# تشغيل جميع الاختبارات
python -m pytest tests/

# اختبار مكون محدد
python -m pytest tests/test_analyzer.py
```

## 📈 تقييم الجودة

يقوم DocuMind بتقييم التوثيق بناءً على:

- **التغطية**: نسبة العناصر الموثقة
- **الاكتمال**: توثيق المعاملات والقيم المرجعة
- **الوضوح**: وضوح اللغة المستخدمة
- **الاتساق**: اتباع أنماط التوثيق المحددة

## 🤝 المساهمة

نرحب بالمساهمات! يرجى:

1. عمل Fork للمشروع
2. إنشاء branch جديد للميزة
3. كتابة الاختبارات اللازمة
4. إرسال Pull Request

## 📄 الترخيص

هذا المشروع مرخص تحت رخصة MIT - راجع ملف [LICENSE](LICENSE) للتفاصيل.

## 🆘 الدعم

- **الوثائق**: راجع مجلد `docs/`
- **المشاكل**: أبلغ عن المشاكل في GitHub Issues
- **المناقشات**: انضم للمناقشات في GitHub Discussions

## 🗺︄1�7 خارطة الطريق

- [ ] دعم المزيد من اللغات (Java, C++, Go)
- [ ] تحسين دقة النماذج
- [ ] إضافة دعم للتوثيق التفاعلي
- [ ] تطوير إضافات للمحررات (VS Code, PyCharm)
- [ ] دعم التوثيق متعدد اللغات

---

**DocuMind** - اجعل التوثيق أسهل وأذكى! 🚀

