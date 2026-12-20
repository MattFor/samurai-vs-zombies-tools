import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

BIN = str(Path(__file__).resolve().parent.parent / "bin" / "svz-mp-patch")
loader = importlib.machinery.SourceFileLoader("svz_mp_patch", BIN)
spec = importlib.util.spec_from_loader("svz_mp_patch", loader)
assert spec
sm = importlib.util.module_from_spec(spec)
loader.exec_module(sm)


class SvzMpPatchTests(unittest.TestCase):
	def test_shipped_hunks_are_same_length(self):
		for lib, (sha, hunks) in sm.PATCHES.items():
			with self.subTest(lib=lib):
				self.assertRegex(sha, "^[0-9a-f]{64}$")
				for _, old, new, _ in hunks:
					self.assertEqual(len(old), len(new))
					self.assertNotEqual(old, new)

	def test_unknown_library_is_refused(self):
		with self.assertRaises(SystemExit) as ctx:
			sm.patch_library("lib/arm64-v8a/libil2cpp.so", b"not a real library")
		self.assertIn("not the v1.1-arm64 build", str(ctx.exception))


if __name__ == "__main__":
	unittest.main()
