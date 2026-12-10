import unittest
import tempfile

from pathlib import Path
from PIL import Image

from backend.image_extractor import validate_image, MAX_IMAGE_SIZE


class TestImageValidation(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_dir = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_image(self, filename, image_format):
        image_path = self.test_dir / filename

        image = Image.new("RGB", (100, 100))
        image.save(image_path, format=image_format)

        return image_path

    def test_valid_jpeg(self):
        image_path = self.create_image("test.jpg", "JPEG")

        image_data, mime_type = validate_image(image_path)

        self.assertTrue(image_data)
        self.assertEqual(mime_type, "image/jpeg")

    def test_valid_png(self):
        image_path = self.create_image("test.png", "PNG")

        image_data, mime_type = validate_image(image_path)

        self.assertTrue(image_data)
        self.assertEqual(mime_type, "image/png")

    def test_missing_image(self):
        image_path = self.test_dir / "missing.jpg"

        with self.assertRaises(FileNotFoundError):
            validate_image(image_path)

    def test_empty_image(self):
        image_path = self.test_dir / "empty.jpg"
        image_path.write_bytes(b"")

        with self.assertRaises(ValueError):
            validate_image(image_path)

    def test_unsupported_format(self):
        image_path = self.create_image("test.gif", "GIF")

        with self.assertRaises(ValueError):
            validate_image(image_path)

    def test_corrupted_image(self):
        image_path = self.test_dir / "corrupted.jpg"
        image_path.write_bytes(b"not a valid image")

        with self.assertRaises(ValueError):
            validate_image(image_path)

    def test_image_exceeding_size_limit(self):
        image_path = self.test_dir / "large.jpg"
        image_path.write_bytes(b"x" * (MAX_IMAGE_SIZE + 1))

        with self.assertRaises(ValueError):
            validate_image(image_path)


if __name__ == "__main__":
    unittest.main()