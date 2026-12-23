import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import make_dogesh_animated as m


class DogeshAnimatedTest(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(len(m.LINES), 10)
        self.assertEqual(m.LINES[-1][1], 60)
        speakers = {l[3] for l in m.LINES}
        self.assertTrue({"dogesh", "kachua", "chotu", "bhainsa"} <= speakers)

    def test_frames_vertical(self):
        for t in (3, 15, 33, 57):
            self.assertEqual(m.frame(t).size, (720, 1280))

    def test_thumbnail_and_meta(self):
        with tempfile.TemporaryDirectory() as td:
            thumb = os.path.join(td, "t.jpg")
            m.make_thumbnail(thumb)
            from PIL import Image
            self.assertEqual(Image.open(thumb).size, (1280, 720))
            meta = m.write_meta(td)
            self.assertIn("Dogesh Bhai", meta["title"])
            self.assertTrue(os.path.exists(os.path.join(td, "title.txt")))


if __name__ == "__main__":
    unittest.main()
