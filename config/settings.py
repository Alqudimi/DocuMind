
"""
إعدادات مشروع DocuMind
"""

import os
from pathlib import Path

# مسارات المشروع
PROJECT_ROOT = Path(__file__).parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
SRC_DIR = PROJECT_ROOT / "src"

# إعدادات النماذج
SUPPORTED_MODELS = {
    "codet5": {
        "name": "CodeT5+-220M",
        "model_id": "Salesforce/codet5p-220m",
        "description": "نموذج متخصص في فهم وتوليد الكود"
    },
    "phi": {
        "name": "Phi-1.5B",
        "model_id": "microsoft/phi-1_5",
        "description": "نموذج لغوي عام بحجم أكبر"
    },
    "documind": {
        "name": "DocuMind Custom",
        "model_id": "custom/documind",
        "description": "نموذج مخصص لتوليد التوثيق البرمجي"
    }
}

# إعدادات اللغات المدعومة
SUPPORTED_LANGUAGES = {
    "python": {
        "extensions": [".py"],
        "parser": "python",
        "docstring_style": "google"
    },
    "javascript": {
        "extensions": [".js", ".jsx", ".ts", ".tsx"],
        "parser": "javascript",
        "docstring_style": "jsdoc"
    }
}

# إعدادات قوالب التوثيق
DOCSTRING_TEMPLATES = {
    "google": {
        "function": '''"""
{description}

Args:
{args}

Returns:
{returns}

Raises:
{raises}
"""''',
        "class": '''"""
{description}

Attributes:
{attributes}
"""'''
    },
    "jsdoc": {
        "function": '''/**
 * {description}
 * {params}
 * @returns {{{returns}}} {return_description}
 */''',
        "class": '''/**
 * {description}
 * @class
 */'''
    }
}

# إعدادات واجهة الويب
WEB_UI_HOST = "0.0.0.0"
WEB_UI_PORT = 8000

# إعدادات CLI
CLI_NAME = "documind"
CLI_VERSION = "1.0.0"

