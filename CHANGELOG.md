# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 21:47 CET 19-12-2026

### Added

- `svz` runs the community Windows builds of Samurai vs Zombies Defense 1 and 2 and two mods of 1 under Wine, fullscreen on one monitor or in a window.
- The games share one Wine prefix that has no `Z:` drive and no links into the home folder.
- `svz sync` copies a save between computers over ssh and to an Android phone over adb. It keeps each save that it replaces.
- `svz coins` adds Glu coins, the premium currency, to a save of game 1, game 2 or the Rebalanced mod.
- `svz iap` makes every purchase in the store of the PC builds of game 1, game 2 and the Rebalanced mod free, and `--undo` turns it off.
- POSIX `install` script.

[1.0.0]: https://github.com/MattFor/samurai-vs-zombies-tools/releases/tag/v1.0.0
