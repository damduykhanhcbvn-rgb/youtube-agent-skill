"""Vietnamese support for deadair.py and chapters.py.

    python3 -m unittest discover tests
"""
import os, sys, tempfile, unicodedata, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("yt-edit", "yt-chapters"):
    sys.path.insert(0, os.path.join(ROOT, "skills", d))

import deadair, chapters  # noqa: E402


class DeadairTest(unittest.TestCase):
    def test_vietnamese_filler_cue(self):
        for cue in ("ờ", "Ừm...", "kiểu", "nói chung là", "đúng không?", "rồi, ờ"):
            self.assertTrue(deadair.FILLER_ONLY.match(deadair.nfc(cue)), cue)

    def test_filler_word_inside_sentence_is_kept(self):
        for cue in ("rồi mình đánh boss", "kiểu này thì thua chắc", "thì con boss hồi máu"):
            self.assertFalse(deadair.FILLER_ONLY.match(cue), cue)

    def test_english_filler_unchanged(self):
        self.assertTrue(deadair.FILLER_ONLY.match("um, so yeah"))
        self.assertFalse(deadair.FILLER_ONLY.match("so here is the plan"))

    def test_norm_keeps_diacritics(self):
        self.assertEqual(deadair.norm("Con boss này"), ["con", "boss", "này"])
        nfd = unicodedata.normalize("NFD", "Con boss này")
        self.assertEqual(deadair.norm(nfd), ["con", "boss", "này"])

    def test_vietnamese_retake_found(self):
        srt = ("1\n00:00:00,000 --> 00:00:02,000\ncon boss này có hai\n\n"
               "2\n00:00:02,100 --> 00:00:03,000\nờ\n\n"
               "3\n00:00:03,100 --> 00:00:06,000\ncon boss này có hai phase\n")
        with tempfile.NamedTemporaryFile("w", suffix=".srt", delete=False, encoding="utf-8") as f:
            f.write(srt)
        try:
            cues = deadair.load(f.name)
        finally:
            os.unlink(f.name)
        a1, b1 = deadair.norm(cues[0][2])[:5], deadair.norm(cues[2][2])[:5]
        self.assertEqual(a1, b1)


class ChaptersTest(unittest.TestCase):
    def test_detects_vietnamese(self):
        self.assertTrue(chapters.is_vi("hôm nay mình đánh boss cuối"))
        self.assertFalse(chapters.is_vi("today we fight the final boss"))

    def test_vietnamese_keywords_are_pairs(self):
        kw = chapters.keywords("Trang bị tốt nhất là giáp nặng", vi=True)
        self.assertIn("trang bị", kw)
        self.assertIn("giáp nặng", kw)
        self.assertFalse(any(len(k.split()) != 2 for k in kw))

    def test_pairs_do_not_cross_punctuation_or_stop_words(self):
        kw = chapters.keywords("xong. Trang bị", vi=True)
        self.assertNotIn("xong trang", kw)
        self.assertNotIn("bây giờ", chapters.keywords("bây giờ đánh boss", vi=True))

    def test_english_keywords_unchanged(self):
        self.assertEqual(chapters.keywords("The thumbnail should say it", vi=False),
                         {"thumbnail"})


if __name__ == "__main__":
    unittest.main()
