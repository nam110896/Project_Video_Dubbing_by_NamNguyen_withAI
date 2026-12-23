import unittest
from unittest.mock import Mock, patch
from test_queue304 import method

class Preview(unittest.TestCase):
    def setUp(self):
        self.page=Mock(english_preview=False)
        self.studio=self.page.m.studio
        self.studio.language.currentIndex.return_value=0
        self.studio.backend.currentText.return_value='VieNeu-TTS'
        self.studio.voices={'A':Mock()}
        self.deps=dict(VIE='VieNeu-TTS',EDGE='Edge TTS',SAMPLE='Việt',EN_SAMPLE='Hello, welcome to the app!')
        self.page.sync_preview.side_effect=lambda en:self.call('sync_preview',en)

    def call(self,name,*args):
        return method('app/options22.py',name,**self.deps)(self.page,*args)

    def test_english(self):
        self.call('choose_sample',True)
        self.page.sample.setText.assert_called_with('Hello, welcome to the app!')
        self.page.kind.setCurrentText.assert_called_with('Piper')
        self.studio.language.setCurrentIndex.assert_not_called()
        self.studio.backend.setCurrentText.assert_not_called()
        self.call('choose_sample',False)
        self.page.kind.setCurrentText.assert_called_with('VieNeu-TTS')

    def test_edge(self):
        self.studio.language.currentIndex.return_value=1
        self.studio.backend.currentText.return_value='Edge TTS'
        self.studio.voices['A'].currentText.return_value='en-US-GuyNeural'
        self.call('choose_sample',True)
        self.page.voice.setCurrentText.assert_called_with('en-US-GuyNeural')

    def test_cancel(self):
        self.page.english_preview=True
        self.page.kind.currentText.return_value='Piper'
        self.page.m.book.install_en.return_value=False
        with patch('core.reader28.require_english',side_effect=ValueError):
            self.assertFalse(self.call('preview_ready'))
        self.page.m.book.install_en.assert_called_once_with(False)
