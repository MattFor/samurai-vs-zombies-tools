import gzip
import importlib.machinery
import importlib.util
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BIN = os.environ.get("SVZ_COINS") or str(Path(__file__).resolve().parent / "svz-coins")
if not os.path.exists(BIN):
	BIN = str(Path(__file__).resolve().parent.parent / "bin" / "svz-coins")
loader = importlib.machinery.SourceFileLoader("svz_coins", BIN)
spec = importlib.util.spec_from_loader("svz_coins", loader)
assert spec
sc = importlib.util.module_from_spec(spec)
loader.exec_module(sc)

TEXT = b"coins = 100\r\ngems = 5\r\nwavetobeat = 1\r\n[waves]\r\n\tw1 = 1\r\n"
NO_GEMS = b"wavetobeat = 1\n[waves]\n\tw1 = 1\n"


def svz2(text, packed=True):
	header = b"SAVE" + bytes([14, 0]) + sc.CRC_SALT + bytes([packed, 1]) + b"\r\n"
	body = struct.pack("<i", 2) + (sc.ROW_START + b"\x0c\x02device" + sc.ROW_END) * 2 + text
	return sc.svz2_pack(header, gzip.compress(body) if packed else body)


def make(game, text):
	return svz2(text) if game == "2" else sc.crypt_write(game, text)


class SvzCoins(unittest.TestCase):
	def setUp(self):
		self.dir = tempfile.TemporaryDirectory()
		self.addCleanup(self.dir.cleanup)

	def save(self, name, data):
		path = Path(self.dir.name) / name
		path.write_bytes(data)
		return path

	def run_tool(self, *args):
		return subprocess.run([sys.executable, BIN, *map(str, args)], check=False, capture_output=True, text=True)

	def text(self, game, path):
		return sc.read(game, path.read_bytes())[0]

	def test_round_trip_every_game(self):
		for game in ("1", "rebalanced", "2"):
			with self.subTest(game=game):
				path = self.save(f"save-{game}", make(game, TEXT))
				r = self.run_tool("--game", game, "--add", "1000", path)
				self.assertEqual(r.returncode, 0, r.stderr)
				self.assertIn("gems 5 -> 1005", r.stdout)
				self.assertEqual(self.text(game, path), TEXT.replace(b"gems = 5", b"gems = 1005"))
				r = self.run_tool("--game", game, "--show", path)
				self.assertIn("gems 1005, coins 100", r.stdout)

	def test_default_amount_and_other_currency(self):
		path = self.save("save.data", make("1", TEXT))
		self.assertEqual(self.run_tool("--game", "1", "--currency", "coins", path).returncode, 0)
		self.assertEqual(sc.get(self.text("1", path), "coins"), 1100)
		self.assertEqual(sc.get(self.text("1", path), "gems"), 5)

	def test_missing_line_is_added_before_the_sections(self):
		path = self.save("save.data", make("1", NO_GEMS))
		self.assertEqual(self.run_tool("--game", "1", path).returncode, 0)
		self.assertEqual(self.text("1", path), b"wavetobeat = 1\ngems = 1000\n[waves]\n\tw1 = 1\n")

	def test_unpacked_game_2_save_and_kept_rows(self):
		path = self.save("local", svz2(TEXT, packed=False))
		self.assertEqual(self.run_tool("--game", "2", path).returncode, 0)
		data = path.read_bytes()
		self.assertEqual(data[14:].count(sc.ROW_START), 2)
		self.assertEqual(sc.get(self.text("2", path), "gems"), 1005)

	def test_copies_agree(self):
		main = self.save("local", svz2(TEXT))
		backup = self.save("local.bak", svz2(TEXT.replace(b"gems = 5", b"gems = 70")))
		self.assertEqual(self.run_tool("--game", "2", "--add", "10", main, backup).returncode, 0)
		self.assertEqual(sc.get(self.text("2", main), "gems"), 15)
		self.assertEqual(sc.get(self.text("2", backup), "gems"), 15)

	def test_clamps(self):
		path = self.save("save.data", make("1", TEXT))
		self.assertEqual(self.run_tool("--game", "1", "--add", "-50", path).returncode, 0)
		self.assertEqual(sc.get(self.text("1", path), "gems"), 0)
		self.assertEqual(self.run_tool("--game", "1", "--add", str(10**12), path).returncode, 0)
		self.assertEqual(sc.get(self.text("1", path), "gems"), sc.CAP)

	def test_corrupt_file_changes_nothing(self):
		for game in ("1", "2"):
			with self.subTest(game=game):
				good = self.save(f"good-{game}", make(game, TEXT))
				data = bytearray(make(game, TEXT))
				data[-3] ^= 1
				bad = self.save(f"bad-{game}", bytes(data))
				before = good.read_bytes(), bad.read_bytes()
				r = self.run_tool("--game", game, good, bad)
				self.assertNotEqual(r.returncode, 0)
				self.assertIn("nothing changed", r.stderr)
				self.assertEqual((good.read_bytes(), bad.read_bytes()), before)
				self.assertEqual(list(Path(self.dir.name).glob("*.tmp")), [])

	def test_wrong_game_is_refused(self):
		path = self.save("local", svz2(TEXT))
		self.assertNotEqual(self.run_tool("--game", "1", path).returncode, 0)
		path = self.save("save.data", make("1", TEXT))
		self.assertNotEqual(self.run_tool("--game", "rebalanced", "--show", self.save("x", b"short")).returncode, 0)
		self.assertNotEqual(self.run_tool("--game", "2", path).returncode, 0)

	def test_unknown_game(self):
		r = self.run_tool("--game", "3", self.save("save.data", make("1", TEXT)))
		self.assertEqual(r.returncode, 2)
		self.assertIn("invalid choice", r.stderr)

	def test_extra_is_refused(self):
		path = self.save("save.data", make("1", TEXT))
		before = path.read_bytes()
		for args in (("--game", "extra", path), ("--game", "extra", "--show", path), ("extra",)):
			r = self.run_tool(*args)
			self.assertNotEqual(r.returncode, 0)
			self.assertIn("not supported", r.stderr)
		self.assertEqual(path.read_bytes(), before)

	def test_save_at_a_place_goes_through_svz_sync(self):
		# a stand-in svz-sync beside a copy of the tool: export and import are a tar of one folder
		place = Path(self.dir.name) / "place"
		place.mkdir()
		(place / "local").write_bytes(make("2", TEXT))
		(place / "local.bak").write_bytes(make("2", TEXT))
		tool = self.save("svz-coins", Path(BIN).read_bytes())
		fake = self.save("svz-sync", b"")
		fake.write_text(
			'#!/bin/sh\n[ "$2 $3" = "2 phone" ] || exit 9\n'
			f'case $1 in export) tar -C "{place}" -cf - . ;; import) tar -C "{place}" -xf - ;; esac\n'
		)
		fake.chmod(0o755)
		r = subprocess.run([sys.executable, tool, "2", "250", "phone"], check=False, capture_output=True, text=True)
		self.assertEqual(r.returncode, 0, r.stderr)
		self.assertIn("phone local: gems 5 -> 255", r.stdout)
		for name in ("local", "local.bak"):
			self.assertIn(b"gems = 255", self.text("2", place / name))
		r = subprocess.run([sys.executable, tool, "2", "--show", "phone"], check=False, capture_output=True, text=True)
		self.assertIn("phone local: gems 255, coins 100", r.stdout)
		# a save that cannot go back: no claim that it changed
		fake.write_text(f'#!/bin/sh\ncase $1 in export) tar -C "{place}" -cf - . ;; import) exit 3 ;; esac\n')
		r = subprocess.run([sys.executable, tool, "2", "phone"], check=False, capture_output=True, text=True)
		self.assertEqual((r.returncode, r.stdout), (3, ""))
		self.assertIn(b"gems = 255", self.text("2", place / "local"))

	def test_keeps_inode_and_mode(self):
		path = self.save("save.data", make("1", TEXT))
		path.chmod(0o640)
		inode = path.stat().st_ino
		self.assertEqual(self.run_tool("--game", "1", path).returncode, 0)
		self.assertEqual((path.stat().st_ino, path.stat().st_mode & 0o777), (inode, 0o640))


if __name__ == "__main__":
	unittest.main()
