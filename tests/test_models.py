
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from config.settings import SUPPORTED_MODELS
from src.core.models import ModelManager


class TestModelManager(unittest.TestCase):
    def setUp(self):
        self.model_manager = ModelManager()
        self.model_key = "codet5"
        self.model_info = SUPPORTED_MODELS[self.model_key]

    def test_init(self):
        """اختبار تهيئة مدير النماذج"""
        self.assertIsNone(self.model_manager.current_model)
        self.assertIsNone(self.model_manager.current_tokenizer)
        self.assertIsNone(self.model_manager.current_pipeline)
        self.assertTrue(self.model_manager.models_dir.exists())

    @patch('pathlib.Path.iterdir')
    @patch('pathlib.Path.exists')
    def test_is_model_downloaded(self, mock_exists, mock_iterdir):
        """اختبار التحقق من تنزيل النموذج"""
        mock_exists.return_value = True
        mock_iterdir.return_value = [Path("dummy_file")]
        self.assertTrue(self.model_manager.is_model_downloaded(self.model_key))
        
        mock_exists.return_value = False
        self.assertFalse(self.model_manager.is_model_downloaded(self.model_key))

    def test_download_model_invalid_key(self):
        """اختبار تنزيل نموذج بمفتاح غير صالح"""
        self.assertFalse(self.model_manager.download_model("invalid_key"))

    def test_download_model_custom_model(self):
        """اختبار تنزيل النموذج المخصص (غير متوفر حالياً)"""
        self.assertFalse(self.model_manager.download_model("documind"))

    @patch('src.core.models.AutoTokenizer.from_pretrained')
    @patch('src.core.models.AutoModelForSeq2SeqLM.from_pretrained')
    @patch('pathlib.Path.mkdir')
    def test_download_model_success(self, mock_mkdir, mock_model, mock_tokenizer):
        """اختبار نجاح تنزيل النموذج"""
        mock_tokenizer.return_value.save_pretrained = MagicMock()
        mock_model.return_value.save_pretrained = MagicMock()
        
        self.assertTrue(self.model_manager.download_model(self.model_key))
        mock_tokenizer.assert_called_once()
        mock_model.assert_called_once()

    @patch('src.core.models.AutoTokenizer.from_pretrained')
    @patch('src.core.models.AutoModelForSeq2SeqLM.from_pretrained')
    @patch('src.core.models.pipeline')
    @patch.object(ModelManager, 'is_model_downloaded')
    def test_load_model_success(self, mock_downloaded, mock_pipeline, mock_model, mock_tokenizer,):
        """اختبار نجاح تحميل النموذج"""
        mock_downloaded.return_value = True
        
        self.assertTrue(self.model_manager.load_model(self.model_key))
        self.assertIsNotNone(self.model_manager.current_tokenizer)
        self.assertIsNotNone(self.model_manager.current_model)
        self.assertIsNotNone(self.model_manager.current_pipeline)

    def test_generate_docstring_no_pipeline(self):
        """اختبار التوليد بدون تحميل نموذج"""
        self.model_manager.current_pipeline = None
        result = self.model_manager.generate_docstring("def test(): pass", {})
        self.assertIn("خطأ", result)

    def test_create_prompt(self):
        """اختبار إنشاء الـ prompt"""
        context = {
            'name': 'my_func',
            'parameters': ['a', 'b'],
            'return_type': 'int'
        }
        code = "def my_func(a, b): return a + b"
        prompt = self.model_manager._create_prompt(code, context)
        
        self.assertIn("my_func", prompt)
        self.assertIn("a, b", prompt)
        self.assertIn("int", prompt)
        self.assertIn(code, prompt)

    def test_clean_generated_text(self):
        """اختبار تنظيف النص المولد"""
        prompt = "Generate docstring:"
        generated = "Generate docstring: \"\"\"This is a test\"\"\""
        cleaned = self.model_manager._clean_generated_text(generated, prompt)
        self.assertEqual(cleaned, "This is a test")
        
        # اختبار بدون prompt في النص
        generated = "\"\"\"Another test\"\"\""
        cleaned = self.model_manager._clean_generated_text(generated, prompt)
        self.assertEqual(cleaned, "Another test")

    def test_get_model_info_none(self):
        """اختبار الحصول على معلومات النموذج عندما لا يكون محملًا"""
        self.model_manager.current_model = None
        self.assertIsNone(self.model_manager.get_model_info())

    @patch('pathlib.Path.exists')
    def test_get_model_info_success(self, mock_exists):
        """اختبار الحصول على معلومات النموذج المحمل"""
        self.model_manager.current_model = MagicMock()
        mock_exists.side_effect = lambda: True # Make all paths exist
        
        # We need to mock the path check inside the loop
        with patch('src.core.models.SUPPORTED_MODELS', {self.model_key: self.model_info}), \
             patch('pathlib.Path.exists', return_value=True):
            info = self.model_manager.get_model_info()
            self.assertIsNotNone(info)
            self.assertEqual(info['key'], self.model_key)
            self.assertEqual(info['name'], self.model_info['name'])

    @patch('src.core.models.AutoTokenizer.from_pretrained')
    def test_download_model_exception(self, mock_tokenizer):
        """اختبار فشل تنزيل النموذج بسبب استثناء"""
        mock_tokenizer.side_effect = Exception("Download failed")
        self.assertFalse(self.model_manager.download_model(self.model_key))

    @patch.object(ModelManager, 'is_model_downloaded')
    @patch('src.core.models.AutoTokenizer.from_pretrained')
    def test_load_model_exception(self, mock_tokenizer, mock_downloaded):
        """اختبار فشل تحميل النموذج بسبب استثناء"""
        mock_downloaded.return_value = True
        mock_tokenizer.side_effect = Exception("Load failed")
        self.assertFalse(self.model_manager.load_model(self.model_key))

    @patch('src.core.models.pipeline')
    def test_generate_docstring_success(self, mock_pipeline):
        """اختبار نجاح توليد التوثيق"""
        mock_pipe = MagicMock()
        mock_pipe.return_value = [{'generated_text': 'Generated docstring'}]
        self.model_manager.current_pipeline = mock_pipe
        
        result = self.model_manager.generate_docstring("def test(): pass", {"name": "test"})
        self.assertEqual(result, 'Generated docstring')
        mock_pipe.assert_called_once()

    @patch('src.core.models.pipeline')
    def test_generate_docstring_exception(self, mock_pipeline):
        """اختبار فشل توليد التوثيق بسبب استثناء"""
        mock_pipe = MagicMock()
        mock_pipe.side_effect = Exception("Generation failed")
        self.model_manager.current_pipeline = mock_pipe
        
        result = self.model_manager.generate_docstring("code", {})
        self.assertIn("خطأ", result)

    def test_get_model_info_no_match(self):
        """اختبار الحصول على معلومات النموذج عندما لا يتطابق أي مسار"""
        self.model_manager.current_model = MagicMock()
        with patch('pathlib.Path.exists', return_value=False):
            self.assertIsNone(self.model_manager.get_model_info())

if __name__ == '__main__':
    unittest.main()
