"""Tách dòng cho tiếng Myanmar (MYA) và tiếng Lào (LAO).

Hai chữ này không dùng dấu cách giữa từ và dấu hiệu (dấu thanh, nguyên âm, asat, virama) phải đi liền phụ âm,
nên bộ chia dòng mặc định cắt giữa âm tiết. Phân đoạn dùng thư viện, không tự viết quy tắc:
  - Myanmar: burmesenlp (word_segment / syllable_segment)
  - Lào:     laonlp (word_tokenize / syllable_tokenize)
  - Phương án cuối cho âm tiết vẫn quá rộng: cụm ký tự Unicode (\\X) của thư viện `regex`.
Ưu tiên ngắt ở dấu cách, rồi ở ranh giới từ, rồi ở ranh giới âm tiết.
"""
import re
from functools import lru_cache
from typing import Callable, List

import regex

_SPACE_SPLIT = re.compile(r'(\s+)')


def is_myanmar_lang(lang: str) -> bool:
    return (lang or '').lower().replace('_', '-').split('-')[0] in ('mya', 'my', 'bur', 'mm')


def is_lao_lang(lang: str) -> bool:
    return (lang or '').lower().replace('_', '-').split('-')[0] in ('lao', 'lo')


def is_sea_lang(lang: str) -> bool:
    return is_myanmar_lang(lang) or is_lao_lang(lang)


@lru_cache(maxsize=1)
def _burmese():
    from burmesenlp import BurmeseNLP
    return BurmeseNLP()


def words(text: str, lang: str) -> List[str]:
    if is_myanmar_lang(lang):
        return list(_burmese().word_segment(text))
    if is_lao_lang(lang):
        from laonlp.tokenize import word_tokenize
        return list(word_tokenize(text))
    return [text]


def syllables(text: str, lang: str) -> List[str]:
    if is_myanmar_lang(lang):
        return list(_burmese().syllable_segment(text))
    if is_lao_lang(lang):
        from laonlp import syllable_tokenize
        return list(syllable_tokenize(text))
    return [text]


def graphemes(text: str) -> List[str]:
    """Cụm ký tự Unicode (grapheme cluster): phụ âm + mọi dấu đi kèm, không bao giờ tách dấu."""
    return regex.findall(r'\X', text)


def phrase_tokens(paragraph: str) -> List[str]:
    """Cụm từ tách ở dấu cách; dấu cách dính cuối cụm trước để bộ chia dòng tự bỏ ở cuối dòng."""
    tokens: List[str] = []
    for p in _SPACE_SPLIT.split(paragraph):
        if not p:
            continue
        if p.isspace() and tokens:
            tokens[-1] += p
        else:
            tokens.append(p)
    return tokens


def _pieces(text: str, lang: str, measure: Callable[[str], int], limit: int, level: int = 0) -> List[str]:
    """Hạ dần mức tách (từ → âm tiết → cụm ký tự) cho tới khi từng mảnh vừa một dòng."""
    if measure(text) <= limit or level >= 3:
        return [text]
    splitter = (words, syllables, lambda t, _l: graphemes(t))[level]
    parts = splitter(text, lang)
    if len(parts) <= 1:
        return _pieces(text, lang, measure, limit, level + 1)
    out: List[str] = []
    for part in parts:
        out.extend(_pieces(part, lang, measure, limit, level + 1))
    return out


def tokens_for_width(paragraph: str, lang: str, measure: Callable[[str], int], limit: int) -> List[str]:
    """Cụm vừa một dòng thì giữ nguyên; quá rộng thì tách theo từ, rồi âm tiết, rồi cụm ký tự."""
    out: List[str] = []
    for tok in phrase_tokens(paragraph):
        body = tok.rstrip()
        trail = tok[len(body):]
        pieces = _pieces(body, lang, measure, limit)
        if trail:
            pieces[-1] += trail
        out.extend(pieces)
    return out
