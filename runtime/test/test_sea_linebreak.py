import _bootstrap  # noqa: F401

import unittest

from manga_translator.rendering import sea_linebreak as sea
from manga_translator.translators.common import ISO_639_1_TO_VALID_LANGUAGES, VALID_LANGUAGES
from manga_translator.utils.textblock import LANGUAGE_ORIENTATION_PRESETS

MY = 'ကျွန်တော်ဒီနေ့သတင်းကောင်းရှိတယ်မင်္ဂလာပါ'
LO = 'ຂ້ອຍມີຂ່າວດີທີ່ຫນ້າຕື່ນເຕັ້ນຫຼາຍມາບອກເຈົ້າແລ້ວນະ'


def _width(s):
    return len(s)  # mỗi ký tự một đơn vị: đủ để kiểm tra logic tách, không cần Qt


class LanguageRegistrationTest(unittest.TestCase):
    def test_codes_registered(self):
        self.assertEqual(VALID_LANGUAGES['MYA'], 'Burmese (Myanmar)')
        self.assertEqual(VALID_LANGUAGES['LAO'], 'Lao')
        self.assertEqual(ISO_639_1_TO_VALID_LANGUAGES['my'], 'MYA')
        self.assertEqual(ISO_639_1_TO_VALID_LANGUAGES['lo'], 'LAO')
        self.assertEqual(LANGUAGE_ORIENTATION_PRESETS['MYA'], 'h')
        self.assertEqual(LANGUAGE_ORIENTATION_PRESETS['LAO'], 'h')

    def test_lang_detection(self):
        for code in ('MYA', 'mya', 'my', 'my_MM'):
            self.assertTrue(sea.is_myanmar_lang(code))
        for code in ('LAO', 'lao', 'lo', 'lo_LA'):
            self.assertTrue(sea.is_lao_lang(code))
        for code in ('VIN', 'THA', 'ENG', '', None):
            self.assertFalse(sea.is_sea_lang(code))


class SegmentationTest(unittest.TestCase):
    """Thư viện tách đúng và không làm mất ký tự."""

    def test_myanmar_lossless_and_kinzi_stays(self):
        for fn in (sea.words, sea.syllables):
            parts = fn(MY, 'MYA')
            self.assertEqual(''.join(parts), MY)
            self.assertIn('မင်္ဂ', ''.join(parts))
        self.assertIn('မင်္ဂ', sea.syllables(MY, 'MYA'))  # kinzi không bị tách

    def test_lao_lossless(self):
        for fn in (sea.words, sea.syllables):
            self.assertEqual(''.join(fn(LO, 'LAO')), LO)

    def test_graphemes_never_split_marks(self):
        for g in sea.graphemes(MY + LO):
            self.assertEqual(len(g.strip()), len(g))
        self.assertEqual(''.join(sea.graphemes(MY + LO)), MY + LO)


class TokensForWidthTest(unittest.TestCase):
    def test_phrase_kept_when_it_fits(self):
        toks = sea.tokens_for_width('ကျွန်တော် ဒီနေ့', 'MYA', _width, 20)
        self.assertEqual([t.strip() for t in toks], ['ကျွန်တော်', 'ဒီနေ့'])

    def test_myanmar_long_phrase_lossless_and_split(self):
        toks = sea.tokens_for_width(MY, 'MYA', _width, 8)
        self.assertEqual(''.join(toks), MY)
        self.assertGreater(len(toks), 1)

    def test_lao_long_phrase_lossless_and_split(self):
        toks = sea.tokens_for_width(LO, 'LAO', _width, 6)
        self.assertEqual(''.join(toks), LO)
        self.assertGreater(len(toks), 1)

    def test_tokens_fit_limit_when_possible(self):
        for text, lang in ((MY, 'MYA'), (LO, 'LAO')):
            for tok in sea.tokens_for_width(text, lang, _width, 10):
                self.assertLessEqual(_width(tok), 10)


if __name__ == '__main__':
    unittest.main()
