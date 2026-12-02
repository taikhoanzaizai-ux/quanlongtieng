import unittest,re
from html.parser import HTMLParser
from pathlib import Path
class Options(HTMLParser):
 def __init__(self):super().__init__();self.current=None;self.options={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='select':self.current=a.get('id');self.options[self.current]=[]
  elif tag=='option' and self.current:self.options[self.current].append(a.get('value'))
 def handle_endtag(self,tag):
  if tag=='select':self.current=None
class UIOptions(unittest.TestCase):
 def test_language_translation_and_export_choices_are_real_options(self):
  text=(Path(__file__).resolve().parents[1]/'dist/index.html').read_text();p=Options();p.feed(text)
  self.assertLess(text.index('id="translationOpenSource"'),text.index('id="tab-voice"'));self.assertIn('en',p.options['sourceLang']);self.assertIn('mp4',p.options['exportFormat']);self.assertIn('auto',p.options['translatorMode']);self.assertIn('local',p.options['translatorMode']);self.assertIsNone(re.search(r'</option\s+[^>]+>',text))
if __name__=='__main__':unittest.main()
