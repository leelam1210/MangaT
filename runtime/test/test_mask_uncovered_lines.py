import numpy as np

from manga_translator.mask_refinement import fill_uncovered_text_lines


class _Region:
    def __init__(self, lines):
        self.lines = np.array(lines, dtype=np.float32)


def _box(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def test_uncovered_line_at_page_bottom_is_filled():
    mask = np.zeros((800, 690), np.uint8)
    mask[469:488, 213:331] = 255  # covered line
    regions = [_Region([_box(213, 469, 331, 488)]), _Region([_box(252, 774, 634, 799)])]
    out, filled = fill_uncovered_text_lines(mask, regions)
    assert filled == 1
    assert (out[775:798, 260:630] > 0).all()
    assert (out[:469] == 0).all()


def test_covered_line_is_left_alone():
    mask = np.zeros((100, 100), np.uint8)
    mask[10:30, 10:60] = 255
    out, filled = fill_uncovered_text_lines(mask, [_Region([_box(10, 10, 60, 30)])])
    assert filled == 0
    assert (out == mask).all()
