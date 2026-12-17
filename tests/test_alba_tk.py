import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from alba_tk import state_for  # noqa: E402  (não precisa de Tk)


class AlbaStateTests(unittest.TestCase):
    def test_mood_and_needle_follow_focus(self):
        self.assertEqual(state_for(False, False, None, 0), ('neutral', 0.0))
        self.assertEqual(state_for(True, False, 'focus', 0), ('happy', 0.0))
        self.assertEqual(state_for(True, False, 'study', 0), ('happy', 0.0))
        mood, needle = state_for(True, False, 'distraction', 0)
        self.assertEqual(mood, 'worried')
        self.assertLess(needle, -20)
        self.assertEqual(state_for(True, True, 'focus', 0)[0], 'tired')
        self.assertEqual(state_for(True, False, 'focus', 120)[0], 'tired')
        self.assertEqual(state_for(True, False, 'distraction', 0, cheering=True), ('cheer', 0.0))


if __name__ == '__main__':
    unittest.main()


class AlbaToastTests(unittest.TestCase):
    def test_toast_xml_is_valid_and_escaped(self):
        import xml.dom.minidom
        import platform_runtime as pr
        x = pr.build_alba_toast_xml('Mandou bem!', '40 min em "TCC" & <prova>', '/tmp/pasta com espaço/alba.png')
        doc = xml.dom.minidom.parseString(x)
        texts = [t.firstChild.data for t in doc.getElementsByTagName('text')]
        self.assertEqual(texts, ['Mandou bem!', '40 min em "TCC" & <prova>'])
        img = doc.getElementsByTagName('image')[0]
        self.assertEqual(img.getAttribute('placement'), 'appLogoOverride')
        self.assertTrue(img.getAttribute('src').startswith('file:///'))

    def test_script_survives_apostrophes(self):
        import platform_runtime as pr
        script = pr.build_alba_toast_script(pr.build_alba_toast_xml("Tá on", "Bora d'novo"))
        self.assertIn("Bora d''novo", script)
        self.assertIn("CreateToastNotifier('Compasso.Alba')", script)
