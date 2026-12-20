import contextlib
import hashlib
import importlib.machinery
import importlib.util
import io
import itertools
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

BIN = str(Path(__file__).resolve().parent.parent / "bin" / "svz-iap")
loader = importlib.machinery.SourceFileLoader("svz_iap", BIN)
spec = importlib.util.spec_from_loader("svz_iap", loader)
assert spec
si = importlib.util.module_from_spec(spec)
loader.exec_module(si)

A = b"head\x00\x01\x02\x03tail" * 4
B = bytes(range(64))


def sha(data):
	return hashlib.sha256(data).hexdigest()


def patched(data, edits):
	return si.change(data, edits, undo=False)


EDITS_A = ((4, "00010203", "17000000"), (17, "01", "2a"))
EDITS_B = ((0, "0001", "ffff"),)
FAKE = {
	"1": (("Managed/Assembly-CSharp.dll", ((sha(A), sha(patched(A, EDITS_A))),), EDITS_A),),
	"2": (
		("Managed/Assembly-CSharp.dll", ((sha(A), sha(patched(A, EDITS_A))),), EDITS_A),
		("resources.assets", ((sha(B), sha(patched(B, EDITS_B))),), EDITS_B),
	),
}


class SvzIap(unittest.TestCase):
	def setUp(self):
		d = tempfile.TemporaryDirectory()
		self.addCleanup(d.cleanup)
		self.root = Path(d.name)
		for p in (mock.patch.dict(os.environ, {"SVZ_ROOT": d.name}), mock.patch.object(si, "PATCHES", FAKE)):
			p.start()
			self.addCleanup(p.stop)
		self.dll1 = self.put("svz1/Game/Game_Data/Managed/Assembly-CSharp.dll", A)
		self.dll2 = self.put("svz2/Game/Game_Data/Managed/Assembly-CSharp.dll", A)
		self.res2 = self.put("svz2/Game/Game_Data/resources.assets", B)

	def put(self, rel, data):
		path = self.root / rel
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_bytes(data)
		return path

	def run_main(self, *args):
		out = io.StringIO()
		with contextlib.redirect_stdout(out):
			si.main(list(args))
		return out.getvalue()

	def test_switch_on_and_back(self):
		self.assertIn("2: free store", self.run_main("2"))
		self.assertEqual(sha(self.dll2.read_bytes()), FAKE["2"][0][1][0][1])
		self.assertEqual(sha(self.res2.read_bytes()), FAKE["2"][1][1][0][1])
		self.assertIn("(already)", self.run_main("2"))
		self.assertIn("2: original", self.run_main("2", "--undo"))
		self.assertEqual(self.dll2.read_bytes(), A)
		self.assertEqual(self.res2.read_bytes(), B)

	def test_show(self):
		self.run_main("1")
		out = self.run_main()
		self.assertIn("1           free store", out)
		self.assertIn("2           original", out)

	def test_unknown_build_changes_nothing(self):
		self.res2.write_bytes(B[::-1])
		with self.assertRaises(SystemExit) as e:
			self.run_main("2")
		self.assertIn("not the build", str(e.exception.code))
		self.assertEqual(self.dll2.read_bytes(), A)  # checked before the first file was written

	def test_missing_game(self):
		self.dll1.unlink()
		with self.assertRaises(SystemExit) as e:
			self.run_main("1")
		self.assertIn("0 copies", str(e.exception.code))

	def test_extra_is_refused(self):
		r = subprocess.run([sys.executable, BIN, "extra"], check=False, capture_output=True, text=True)
		self.assertNotEqual(r.returncode, 0)
		self.assertIn("online play", r.stderr)


class Table(unittest.TestCase):
	def test_shipped_edits_are_well_formed(self):
		for game, files in si.PATCHES.items():
			for rel, pairs, edits in files:
				with self.subTest(game=game, file=rel):
					self.assertTrue(pairs)
					for orig, new in pairs:
						self.assertRegex(orig, "^[0-9a-f]{64}$")
						self.assertRegex(new, "^[0-9a-f]{64}$")
						self.assertNotEqual(orig, new)
					spans = sorted((off, off + len(old) // 2) for off, old, _ in edits)
					self.assertTrue(all(a[1] <= b[0] for a, b in itertools.pairwise(spans)), "edits overlap")
					for _, old, new_hex in edits:
						self.assertEqual(len(old), len(new_hex))
						self.assertNotEqual(old, new_hex)


if __name__ == "__main__":
	unittest.main()
