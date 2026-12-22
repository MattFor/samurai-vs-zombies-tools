# Samurai vs Zombies Tools

[![CI](https://github.com/MattFor/samurai-vs-zombies-tools/actions/workflows/ci.yml/badge.svg)](https://github.com/MattFor/samurai-vs-zombies-tools/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Launcher and save sync for the community builds of Samurai vs Zombies Defense 1 and 2 on Linux and Android.

![Four game windows: the title screen of Samurai vs Zombies Defense, the shop of its Rebalanced mod, a fight on Hard in its Extra mod, and a katana slash in Samurai vs Zombies Defense 2](docs/images/samurai-vs-zombies-tools.png)

## Features

- Play Samurai vs Zombies Defense 1 and 2 and two mods of 1 on Linux. `svz` runs the community Windows builds under Wine.
- The builds are unsigned programs, so each game runs in firejail: none of your home folder, a `/tmp` of its own, and no network for game 1 and Rebalanced.
- The old builds still ask servers that their publisher gave up. `svz` cuts these calls before each start, or it starts the game without network.
- Take your progress to another computer or an Android phone. `svz sync` copies a save over ssh or adb.
- `svz sync` keeps each save that it replaces, and it refuses while the game runs on that computer.
- Add Glu coins, the premium currency, to a save on any of them. `svz coins` edits the save and keeps the old one.
- Make every purchase in the store of the PC builds free. `svz iap` changes a few known bytes of each game, and `--undo` puts them back.
- Fix desktop menus and corner buttons in PC builds of games 1 and 2 (`svz ui`, composable with `svz iap`, reversible with `--undo`).
- Fix the multiplayer touch-input freeze in the ARM64 Android build of game 2 (`svz mp-patch`).
- The repository holds no game files. The guide links to the community builds to download.

## Requirements

- Linux with `bash` and the GNU tools
- `wine`, `firejail` and `flock`, and for fullscreen `gamescope` and `xrandr`
- Save sync: `ssh` for another computer, `adb` for a phone
- Python 3, and for `svz coins` also `openssl`
- The game builds, from the projects that [docs/details.md](docs/details.md) links to

## Install

```sh
git clone https://github.com/MattFor/samurai-vs-zombies-tools
cd samurai-vs-zombies-tools
./install
```

`./install` links `svz`, `svz-sync`, `svz-coins`, `svz-iap`, `svz-ui`, `svz-net` and `svz-mp-patch` into `~/.local/bin` and writes menu entries for games 1 and 2. Run it again after you add a mod: Extra and Rebalanced then get an entry too. Keep the clone: the links point into it. Then put the games in place as the guide says.

## Usage

```sh
svz                      # list the installed games
svz 2                    # start Samurai vs Zombies Defense 2, fullscreen through gamescope
svz -w rebalanced        # start the Rebalanced mod in a window
svz sync                 # list every save: game, place, time, size
svz sync 2 from phone    # replace the save on this computer with the save on the phone
svz sync 2 to laptop     # replace the save on the computer that ssh knows as "laptop"
svz coins 2              # add 1000 Glu coins to the save of game 2 on this computer
svz coins 2 5000 phone   # add 5000 to the save of game 2 on the phone
svz iap 2                # make every purchase in the store of game 2 free
svz ui 1                 # fix snapping menus and corner buttons on desktop
svz mp-patch SvZ2-arm64.apk SvZ2-arm64-fixed.apk   # fix Android multiplayer touch freeze
```

[docs/details.md](docs/details.md) has the game folders, the save locations, the sync settings, the save formats, the free store, the dead servers and what is tested.

## Removal

```sh
./install --remove
```

This removes the links and the menu entries. The games and their saves stay.

## License

MIT, see [LICENSE](LICENSE). By [MattFor](https://github.com/MattFor).
