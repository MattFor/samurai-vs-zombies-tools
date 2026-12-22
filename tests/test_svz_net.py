import importlib.machinery
import importlib.util
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin"


def load(name):
	loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(BIN / name))
	spec = importlib.util.spec_from_loader(loader.name, loader)
	assert spec
	module = importlib.util.module_from_spec(spec)
	loader.exec_module(module)
	return module


iap, ui, net = load("svz-iap"), load("svz-ui"), load("svz-net")


class SvzNet(unittest.TestCase):
	def test_all_three_tools_know_every_state_of_a_file(self):
		for game in ("1", "2"):
			rel, pairs, _ = net.PATCHES[game]
			tables = [pairs] + [row[1] for tool in (iap, ui) for row in tool.PATCHES[game] if row[0] == rel]
			states = [{sha for pair in table for sha in pair} for table in tables]
			with self.subTest(game=game):
				self.assertEqual([len(s) for s in states], [8, 8, 8])
				self.assertTrue(states[0] == states[1] == states[2])

	def test_edits_keep_the_length(self):
		for game, (_, _, edits) in net.PATCHES.items():
			for off, old, new in edits:
				with self.subTest(game=game, offset=hex(off)):
					self.assertEqual(len(old), len(new))
					self.assertNotEqual(old, new)
		for old, new in net.HOSTS:
			self.assertEqual(len(old), len(new))
			self.assertTrue(new.endswith(".invalid"))

	def test_change_and_undo(self):
		names = "http://x.s3.amazonaws.com/ http://a.gamespy.com http://www.glu.com/legal https://d.cloudfront.net/"
		data = bytes(4) + names.encode("utf-16le")
		out = net.change(data, ((1, "0000", "162a"),), False)
		self.assertEqual(out[:4], b"\x00\x16\x2a\x00")
		text = out[4:].decode("utf-16le")
		self.assertEqual(
			text, "http://x.s3.aws-x.invalid/ http://a.gam.invalid http://www.invalid/legal https://d.cdn-xx.invalid/"
		)
		self.assertEqual(net.change(out, ((1, "0000", "162a"),), True), data)


if __name__ == "__main__":
	unittest.main()
