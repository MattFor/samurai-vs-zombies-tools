# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 02:29 CET 22-12-2026

### Added

- `svz ui` fixes the menus and the corner buttons of the PC builds of games 1 and 2, and adds the mouse wheel to game 1. `--undo` puts the original files back.
- `svz net` stops games 1, 2 and the Extra Edition from asking servers that their publisher gave up. `svz` runs it before each start, and a build that it does not know starts without network. `--undo` puts the original files back.
- `svz sync` knows an ARM64 build of game 1 (`port.svz1`) on the phone.
- `svz mp-patch` fixes the touch freeze in the multiplayer of the ARM64 Android build of game 2.
- `SVZ_NO_JAIL=1` starts a game without the jail.
- `install` writes menu entries for the Extra and Rebalanced mods when their folder is there.

### Changed

- Each game runs in firejail, without your home folder, ssh-agent and keyring. Game 1 and Rebalanced also run without network. `svz` now needs `firejail` and `flock`.
- One game runs at a time.
- A new signing key is readable by your user alone.

### Fixed

- `svz sync GAME to phone` said that the save was replaced when the write to the phone had failed.

## [1.0.0] - 21:47 CET 19-12-2026

### Added

- `svz` runs the community Windows builds of Samurai vs Zombies Defense 1 and 2 and two mods of 1 under Wine, fullscreen on one monitor or in a window.
- The games share one Wine prefix that has no `Z:` drive and no links into the home folder.
- `svz sync` copies a save between computers over ssh and to an Android phone over adb. It keeps each save that it replaces.
- `svz coins` adds Glu coins, the premium currency, to a save of game 1, game 2 or the Rebalanced mod.
- `svz iap` makes every purchase in the store of the PC builds of game 1, game 2 and the Rebalanced mod free, and `--undo` turns it off.
- POSIX `install` script.

[1.1.0]: https://github.com/MattFor/samurai-vs-zombies-tools/releases/tag/v1.1.0
[1.0.0]: https://github.com/MattFor/samurai-vs-zombies-tools/releases/tag/v1.0.0
