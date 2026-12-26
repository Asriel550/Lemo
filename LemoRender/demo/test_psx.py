"""Run with python3 LemoRender/demo/test_psx.py. No API or audio."""
import unittest
import numpy as np
from PIL import Image
from psx import finish


class TestPSX(unittest.TestCase):
    def test_palette(self):
        pixels = np.arange(90 * 160 * 3, dtype=np.uint8).reshape(160, 90, 3)
        frame = Image.fromarray(pixels)
        result = np.asarray(finish(frame))
        self.assertEqual(result.shape, (1280, 720, 3))
        self.assertTrue(np.isin(result, np.rint(np.arange(32) * 255 / 31)).all())
        np.testing.assert_array_equal(result[::2, ::2], result[1::2, 1::2])
        np.testing.assert_array_equal(result, np.asarray(finish(frame)))
        self.assertFalse(np.array_equal(result, np.asarray(finish(frame, exterior=True))))

    def test_geometry(self):
        with self.assertRaises(ValueError):
            finish(Image.new('RGB', (160, 90)))


if __name__ == '__main__':
    unittest.main()
