import importlib.machinery
import importlib.util
import itertools
import unittest
from pathlib import Path

BIN = str(Path(__file__).resolve().parent.parent / "bin" / "svz-ui")
loader = importlib.machinery.SourceFileLoader("svz_ui", BIN)
spec = importlib.util.spec_from_loader("svz_ui", loader)
assert spec
su = importlib.util.module_from_spec(spec)
loader.exec_module(su)


class SvzUiTable(unittest.TestCase):
	def test_shipped_edits_are_well_formed(self):
		for game, files in su.PATCHES.items():
			for rel, pairs, extend_to, orig_len, edits in files:
				with self.subTest(game=game, file=rel):
					self.assertTrue(pairs)
					for before, after in pairs:
						self.assertRegex(before, "^[0-9a-f]{64}$")
						self.assertRegex(after, "^[0-9a-f]{64}$")
						self.assertNotEqual(before, after)
					if extend_to is not None:
						self.assertGreater(extend_to, orig_len)
					spans = sorted((off, off + len(old) // 2) for off, old, _ in edits)
					self.assertTrue(all(a[1] <= b[0] for a, b in itertools.pairwise(spans)), "edits overlap")
					for _, old, new_hex in edits:
						self.assertEqual(len(old), len(new_hex))
						self.assertNotEqual(old, new_hex)


if __name__ == "__main__":
	unittest.main()
