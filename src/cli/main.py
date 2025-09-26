
"""
واجهة سطر الأوامر لـ DocuMind
"""

import click
import sys
from pathlib import Path
from typing import Optional

# إضافة مسار المشروع إلى sys.path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config.settings import CLI_NAME, CLI_VERSION, SUPPORTED_MODELS
from src.core.models import model_manager
from src.core.analyzer import code_analyzer
from src.core.generator import docstring_generator, documentation_updater
from src.core.evaluator import documentation_evaluator


@click.group()
@click.version_option(version=CLI_VERSION, prog_name=CLI_NAME)
def cli():
    """DocuMind - المساعد الذكي للتوثيق البرمجي"""
    pass


@cli.command()
def models():
    """عرض النماذج المتاحة وحالتها"""
    click.echo("النماذج المتاحة:")
    click.echo("-" * 50)
    
    for key, info in SUPPORTED_MODELS.items():
        status = "✓ محمل" if model_manager.is_model_downloaded(key) else "✗ غير محمل"
        click.echo(f"{info['name']}: {status}")
        click.echo(f"  الوصف: {info['description']}")
        click.echo()


@cli.command()
@click.argument('model_key')
def download(model_key: str):
    """تنزيل نموذج محدد"""
    if model_key not in SUPPORTED_MODELS:
        click.echo(f"خطأ: النموذج '{model_key}' غير مدعوم")
        click.echo("النماذج المدعومة:")
        for key in SUPPORTED_MODELS.keys():
            click.echo(f"  - {key}")
        return
    
    click.echo(f"جاري تنزيل النموذج {SUPPORTED_MODELS[model_key]['name']}...")
    
    if model_manager.download_model(model_key):
        click.echo("✓ تم تنزيل النموذج بنجاح")
    else:
        click.echo("✗ فشل في تنزيل النموذج")


@cli.command()
@click.argument('model_key')
def load(model_key: str):
    """تحميل نموذج إلى الذاكرة"""
    if model_key not in SUPPORTED_MODELS:
        click.echo(f"خطأ: النموذج '{model_key}' غير مدعوم")
        return
    
    click.echo(f"جاري تحميل النموذج {SUPPORTED_MODELS[model_key]['name']}...")
    
    if model_manager.load_model(model_key):
        click.echo("✓ تم تحميل النموذج بنجاح")
    else:
        click.echo("✗ فشل في تحميل النموذج")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--language', '-l', help='لغة البرمجة (python, javascript)')
@click.option('--template', '-t', help='نمط التوثيق (google, jsdoc)')
@click.option('--output', '-o', help='ملف الإخراج')
def analyze(path: str, language: Optional[str], template: Optional[str], output: Optional[str]):
    """تحليل ملف أو مجلد كود"""
    path_obj = Path(path)
    
    click.echo(f"جاري تحليل: {path}")
    
    if path_obj.is_file():
        # تحليل ملف واحد
        elements = code_analyzer.analyze_file(path)
        
        if not elements:
            click.echo("لم يتم العثور على عناصر قابلة للتوثيق")
            return
        
        click.echo(f"تم العثور على {len(elements)} عنصر:")
        
        for element in elements:
            status = "✓ موثق" if element.docstring else "✗ غير موثق"
            click.echo(f"  {element.element_type}: {element.name} (السطر {element.start_line}) - {status}")
    
    else:
        # تحليل مجلد
        file_elements = code_analyzer.analyze_directory(path)
        
        if not file_elements:
            click.echo("لم يتم العثور على ملفات قابلة للتحليل")
            return
        
        total_elements = sum(len(elements) for elements in file_elements.values())
        documented_elements = sum(
            len([e for e in elements if e.docstring]) 
            for elements in file_elements.values()
        )
        
        click.echo(f"تم تحليل {len(file_elements)} ملف")
        click.echo(f"إجمالي العناصر: {total_elements}")
        click.echo(f"العناصر الموثقة: {documented_elements}")
        click.echo(f"نسبة التوثيق: {(documented_elements/total_elements)*100:.1f}%")
        
        # عرض تفاصيل كل ملف
        for file_path, elements in file_elements.items():
            documented = len([e for e in elements if e.docstring])
            click.echo(f"\n{file_path}: {documented}/{len(elements)} موثق")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--language', '-l', help='لغة البرمجة (python, javascript)')
@click.option('--template', '-t', help='نمط التوثيق (google, jsdoc)')
@click.option('--model', '-m', help='النموذج المستخدم للتوليد')
@click.option('--output', '-o', help='مجلد الإخراج')
@click.option('--dry-run', is_flag=True, help='معاينة فقط بدون تطبيق التغييرات')
def generate(path: str, language: Optional[str], template: Optional[str], 
            model: Optional[str], output: Optional[str], dry_run: bool):
    """توليد التوثيق للملف أو المجلد"""
    
    # تحميل النموذج إذا تم تحديده
    if model:
        if not model_manager.load_model(model):
            click.echo(f"فشل في تحميل النموذج {model}")
            return
    
    path_obj = Path(path)
    
    click.echo(f"جاري توليد التوثيق لـ: {path}")
    
    if path_obj.is_file():
        # توليد للملف الواحد
        results = docstring_generator.generate_for_file(str(path), language, template)
        
        if not results:
            click.echo("لم يتم العثور على عناصر قابلة للتوثيق")
            return
        
        click.echo(f"تم توليد التوثيق لـ {len(results)} عنصر:")
        
        for key, result in results.items():
            element = result['element']
            docstring = result['docstring']
            
            click.echo(f"\n{element.element_type}: {element.name}")
            click.echo("-" * 40)
            click.echo(docstring)
        
        if not dry_run:
            # تطبيق التغييرات
            if documentation_updater.update_file(str(path)):
                click.echo("\n✓ تم تحديث الملف بنجاح")
            else:
                click.echo("\n✗ فشل في تحديث الملف")
    
    else:
        # توليد للمجلد
        if dry_run:
            results = docstring_generator.generate_for_directory(str(path), language, template)
            total_generated = sum(len(file_results) for file_results in results.values())
            click.echo(f"سيتم توليد التوثيق لـ {total_generated} عنصر في {len(results)} ملف")
        else:
            results = documentation_updater.update_directory(str(path))
            successful = sum(1 for success in results.values() if success)
            click.echo(f"تم تحديث {successful}/{len(results)} ملف بنجاح")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--output', '-o', help='ملف تقرير الجودة')
def evaluate(path: str, output: Optional[str]):
    """تقييم جودة التوثيق الحالي"""
    click.echo(f"جاري تقييم جودة التوثيق لـ: {path}")
    
    path_obj = Path(path)
    
    if path_obj.is_file():
        # تقييم ملف واحد
        report = documentation_evaluator.evaluate_file(str(path))
        
        click.echo(f"\nتقرير جودة التوثيق:")
        click.echo(f"نسبة التوثيق: {report['coverage_percentage']:.1f}%")
        click.echo(f"نقاط الجودة: {report['quality_score']:.1f}/10")
        
        if report['issues']:
            click.echo(f"\nالمشاكل المكتشفة ({len(report['issues'])}):")
            for issue in report['issues']:
                click.echo(f"  - {issue}")
        
        if report['suggestions']:
            click.echo(f"\nاقتراحات التحسين ({len(report['suggestions'])}):")
            for suggestion in report['suggestions']:
                click.echo(f"  - {suggestion}")
    
    else:
        # تقييم مجلد
        report = documentation_evaluator.evaluate_directory(str(path))
        
        click.echo(f"\nتقرير جودة التوثيق للمجلد:")
        click.echo(f"نسبة التوثيق العامة: {report['overall_coverage']:.1f}%")
        click.echo(f"نقاط الجودة العامة: {report['overall_quality']:.1f}/10")
        click.echo(f"عدد الملفات: {len(report['file_reports'])}")
        
        # عرض أسوأ الملفات
        worst_files = sorted(
            report['file_reports'].items(), 
            key=lambda x: x[1]['coverage_percentage']
        )[:5]
        
        click.echo(f"\nالملفات التي تحتاج لتحسين:")
        for file_path, file_report in worst_files:
            click.echo(f"  {file_path}: {file_report['coverage_percentage']:.1f}% توثيق")
    
    # حفظ التقرير إذا تم تحديد ملف الإخراج
    if output:
        import json
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        click.echo(f"\nتم حفظ التقرير في: {output}")


@cli.command()
def status():
    """عرض حالة النظام"""
    click.echo("حالة DocuMind:")
    click.echo("-" * 30)
    
    # حالة النموذج المحمل
    model_info = model_manager.get_model_info()
    if model_info:
        click.echo(f"النموذج المحمل: {model_info['name']}")
    else:
        click.echo("لا يوجد نموذج محمل")
    
    # إحصائيات النماذج
    downloaded_count = sum(
        1 for key in SUPPORTED_MODELS.keys() 
        if model_manager.is_model_downloaded(key)
    )
    click.echo(f"النماذج المحملة: {downloaded_count}/{len(SUPPORTED_MODELS)}")
    
    # اللغات المدعومة
    from config.settings import SUPPORTED_LANGUAGES
    click.echo(f"اللغات المدعومة: {', '.join(SUPPORTED_LANGUAGES.keys())}")


if __name__ == '__main__':
    cli()

