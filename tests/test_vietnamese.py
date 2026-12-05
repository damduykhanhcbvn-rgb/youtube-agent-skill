"""Vietnamese and gaming support for title.py, hookscore.py and swipe.py.

    python3 -m unittest discover tests
"""
import os, re, sys, unicodedata, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("yt-package", "yt-script", "yt-viral"):
    sys.path.insert(0, os.path.join(ROOT, "skills", d))

import title, hookscore, swipe  # noqa: E402


class TitleTest(unittest.TestCase):
    def test_words_keep_diacritics(self):
        self.assertEqual(title.words("Chơi 1 giờ"), ["chơi", "1", "giờ"])
        self.assertEqual(title.words("Đường giữa"), ["đường", "giữa"])

    def test_decomposed_text_counts_as_composed(self):
        nfd = unicodedata.normalize("NFD", "Leo rank trong 1 giờ")
        self.assertEqual(title.check(nfd)["chars"], len("Leo rank trong 1 giờ"))

    def test_thumbnail_duplicate_matches_whole_syllable(self):
        r = title.check("Leo Thách Đấu trong 24 giờ", thumb="1 GIỜ")
        dup = [m for k, m in r["issues"] if k == "duplicate"]
        self.assertTrue(dup and "giờ" in dup[0])
        # "gì" and "giờ" used to collapse to the same "gi" and read as a duplicate
        r = title.check("Tướng này làm được gì sau 10 trận", thumb="1 GIỜ")
        self.assertFalse([k for k, _ in r["issues"] if k == "duplicate"])

    def test_vietnamese_vague_phrase(self):
        r = title.check("Tướng bá đạo nhất mùa 12")
        vague = dict(r["issues"]).get("vague", "")
        self.assertIn("bá đạo", vague)
        self.assertNotIn("bá,", vague)

    def test_vietnamese_front_load_filler(self):
        r = title.check("Cách để mà leo rank 2026")
        self.assertIn("front-load", [k for k, _ in r["issues"]])


class HookTest(unittest.TestCase):
    CASES = {
        "Tại sao anh em thắng lane mà vẫn thua cả trận?": "The Question",
        "Đừng nâng cấp thêm vũ khí nào trước khi anh em xem cài đặt này.": "The Warning",
        "1 máu, một cân bốn, trận gần như đã thua. Xem pha xử lý của thằng support này.": "The Clutch",
        "Từ Vàng lên Kim Cương trong 40 trận chỉ với một tướng. Bộ đồ đây.": "The Rank Climb",
        "Xếp hạng toàn bộ súng mùa mới. Khẩu hạng S là khẩu chẳng ai dùng.": "The Tier List",
        "Phá đảo cả game mà không được dính một đòn nào.": "The Challenge Run",
        "Clutch 1v4 on the last HP, watch this.": "The Clutch",
    }

    def test_classifies_vietnamese_and_gaming(self):
        for hook, want in self.CASES.items():
            with self.subTest(hook=hook):
                self.assertEqual(hookscore.classify(unicodedata.normalize("NFC", hook))[0], want)

    def test_vietnamese_examples_hit_their_own_formula(self):
        for f in hookscore.FORMULAS:
            with self.subTest(formula=f["id"]):
                pats = f["match"] + f["match_vi"]
                self.assertTrue(any(re.search(p, f["example_vi"], re.I) for p in pats))

    def test_address_counts_vietnamese_you(self):
        self.assertGreater(hookscore.address("Anh em đang build sai"), hookscore.address("Build này sai"))

    def test_game_is_not_vague_on_a_gaming_channel(self):
        self.assertEqual(hookscore.specificity("This game has 3 endings"),
                         hookscore.specificity("This film has 3 endings"))
        self.assertLess(hookscore.specificity("This is a game changer"),
                        hookscore.specificity("This is a big change"))

    def test_vietnamese_brevity_band(self):
        hook = "Đừng nâng cấp thêm vũ khí nào trước khi anh em xem cài đặt này"  # 15 syllables
        self.assertEqual(hookscore.brevity(hook), 100)

    def test_swipe_uses_vietnamese_patterns(self):
        self.assertEqual(swipe.classify("Leo rank từ Bạc lên Cao Thủ trong 30 trận"), "The Rank Climb")


if __name__ == "__main__":
    unittest.main()
