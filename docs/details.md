# Details

`svz` starts the community rebuilds of Samurai vs Zombies Defense 1 and 2 and two mods of 1. `svz sync` copies their saves between computers and a phone.

## Get the games

| Game                         | `svz` name   | Folder       | Project                                                                                                             |
|------------------------------|--------------|--------------|---------------------------------------------------------------------------------------------------------------------|
| Samurai vs Zombies Defense   | `1`          | `svz1`       | [Decomp-And-Recomp/Samurai-Vs-Zombies](https://github.com/Decomp-And-Recomp/Samurai-Vs-Zombies)                     |
| Samurai vs Zombies Defense 2 | `2`          | `svz2`       | [Decomp-And-Recomp/Samurai-Vs-Zombies-2](https://github.com/Decomp-And-Recomp/Samurai-Vs-Zombies-2)                 |
| Rebalanced Edition, mod of 1 | `rebalanced` | `rebalanced` | [ESAT586/SVZ1-4.0-Rebalanced-Edition](https://github.com/ESAT586/SVZ1-4.0-Rebalanced-Edition)                       |
| Extra Edition, mod of 1      | `extra`      | `extra`      | [survivaler049/Samurai-Vs-Zombies-Extra-Edition](https://github.com/survivaler049/Samurai-Vs-Zombies-Extra-Edition) |

1. Download the Windows build from the releases page of each project that you want.
2. Unpack it into its folder in `~/games/samurai-vs-zombies`. The `.exe` can be in that folder or one level below.
3. Run `svz`. It lists the games that it found.

Set `SVZ_ROOT` to use a different game folder. The Extra Edition is closed source and has online parts.

## How the games run

- The first start makes a Wine prefix in the game folder, as `prefix`. All four games use it.
- The prefix has no `Z:` drive and no links into the home folder. Drive `G:` is the game folder.
- Wine is not a sandbox, so each game runs in firejail. The game does not see your home folder, the `/tmp` of other programs, your ssh-agent or your keyring. It can still read files outside your home folder that your user can read.
- `SVZ_NO_JAIL=1 svz GAME` starts a game without firejail, for a game that does not run in it. The game can then read all your files.
- Game 1 and Rebalanced have no network. The Extra Edition keeps it for online play. Game 2 keeps it too, but its multiplayer servers no longer exist. Both can also reach your local network.
- Before each start of game 1, 2 or the Extra Edition, `svz` runs [`svz net`](#dead-servers-svz-net). If that fails, the game starts without network, and `SVZ_NO_JAIL=1` does not start it.
- In fullscreen the game sees only the X server of gamescope. With `-w` it sees your desktop's X server: it can read the screen and type into a terminal, which runs outside the jail. Use `-w` only for a build that you trust.
- One game runs at a time, because each jail has its own Wine server.
- `svz GAME` starts the game fullscreen through gamescope, at the size of the primary monitor. Without gamescope, Wine treats several monitors as one screen and the game covers them all.
- `svz -w GAME` starts the game in a window, without gamescope.
- Games 1 and 2 open a small start dialog first. Press `Play!`.
- `svz NAME ARGS` runs the command `svz-NAME` when it is on `PATH`. `svz sync`, `svz coins`, `svz iap` and `svz net` work this way.

## Saves

The first three computer folders are in `prefix/drive_c/users/$USER/AppData/LocalLow`. The phone folders are in `/sdcard/Android/data`.

| Game         | Computer                                 | Phone                                       | Files                                             |
|--------------|------------------------------------------|---------------------------------------------|---------------------------------------------------|
| `1`          | `Zweronz/Samurai Vs Zombies`             | `port.svz1/files`                           | `save.data`, `prevsave.data`                      |
| `2`          | `Decomp And Recomp/SvZ Defense 2`        | `com.decomprecomp.svz2/files`               | `local`, `local.bak`                              |
| `extra`      | `KingWorld/Samurai-Vs-Zombies-Extra`     | `com.KingWorld.SamuraiVsZombiesExtra/files` | `save.data`, `prevsave.data`                      |
| `rebalanced` | `rebalanced/SaveData` in the game folder | `com.esat586.svz1rebalanced/files/SaveData` | `save.data`, `prevsave.data`, `save.data.backup1` |

The official Android packages are 32-bit. A phone that runs only 64-bit apps needs an arm64 build: for game 2, the one from [PhilippM7/Samurai-Vs-Zombies-2](https://github.com/PhilippM7/Samurai-Vs-Zombies-2); for the mods, the packages from their projects. Game 1 has no public arm64 build: `svz sync` expects your own one under the package name `port.svz1`.

## Save sync

```sh
svz sync                    # every save: game, place, time, size
svz sync GAME from PLACE    # replace the save on this computer with the save at PLACE
svz sync GAME to PLACE      # replace the save at PLACE with the save on this computer
```

`PLACE` is `phone`, or a computer named in `SVZ_PEERS`.

### Another computer

1. Install this repository and the games on the other computer too.
2. Make sure that `ssh NAME` reaches it without a password prompt.
3. Put `NAME` in `SVZ_PEERS`.

### A phone

1. Install `adb` on the computer. Turn on USB debugging or wireless debugging on the phone and accept the computer there.
2. Start each game once on the phone. The command writes into the save files that exist. A file that adb makes belongs to the shell user, and the game cannot read it.

When the adb of this computer does not see the phone, the command uses the adb of a peer. If the command started the adb server, it stops the server when it ends.

### Settings

The settings come from the environment, then from `KEY=VALUE` lines in `~/.config/svz/config`. The file is read as text and never run. A value can start with `~/`.

| Key         | Meaning                                                      | Default                      |
|-------------|--------------------------------------------------------------|------------------------------|
| `SVZ_ROOT`  | the game folder                                              | `~/games/samurai-vs-zombies` |
| `SVZ_PEERS` | the other computers, by their ssh names, with spaces between | none                         |
| `SVZ_RSH`   | the program that runs a command line on a peer               | `ssh`                        |
| `ADB`       | the adb program                                              | `adb`                        |

```
SVZ_PEERS=laptop
ADB=~/android-sdk/platform-tools/adb
```

### What the command guards

- It refuses to replace a save while the game runs on that computer. On the phone it stops the game first.
- It keeps each save that it replaces, in `save-backups/GAME/TIME-PLACE` in the game folder. A phone save goes to the computer that ran the command. A computer save stays on its own computer.
- It refuses an incoming save that has no main save file.

### What is tested

- The files arrive unchanged from a phone to a computer, between two computers, and from a computer to a phone. On the phone the file keeps its owner.
- The Windows build of game 2 loaded a save from the phone build.
- Not tested: the phone build of game 2 with a save that the Windows build wrote.
- Not tested: the mods with a save from the other platform.

## Glu coins

```sh
svz coins GAME [AMOUNT] [PLACE]    # add AMOUNT (default 1000, may be negative) Glu coins
svz coins GAME --show [PLACE]      # print the currencies of that save
svz coins GAME --currency coins 500    # the ordinary coins instead
```

`GAME` is `1`, `2` or `rebalanced`. `PLACE` is `here` (the default), `phone`, or a computer named in `SVZ_PEERS`.

The command fetches the save with `svz sync`, changes it and sends it back. So the same guards apply: it refuses while the game runs on a computer, it stops the game on a phone, and it keeps the replaced save in `save-backups`. The game's spare copies of the save get the same amount. It needs Python 3 and `openssl`.

The Extra Edition is refused: that build signs its currencies and has online play.

### The save formats

Every save is a text tree of `key = value` lines. The Glu coins are `gems`, the ordinary coins are `coins`, and the games keep both between 0 and 999999999.

| Game                 | Container                                                                               | Check                                                         |
|----------------------|-----------------------------------------------------------------------------------------|---------------------------------------------------------------|
| `1` and `rebalanced` | AES-256-CBC; the key comes from a password that is fixed in the game's source           | the length and SHA-256 of the text, stored inside             |
| `2`                  | a 14-byte header, then gzip of one row for each device that used the save, and the text | a salted CRC-32 in the header, mixed with a Unity random draw |

The editor refuses a file whose own check fails, and it keeps the device rows of game 2 byte for byte.

### What is tested

- The Windows builds of games 1, 2 and Rebalanced showed the new amount and kept it in the save they wrote after a wave.
- The checksum of game 2 matches saves from the Windows build and from the arm64 Android build.
- The arm64 Android build of game 2 loaded a save with 1000 more Glu coins and wrote that amount back.
- A change went to a save on a phone and to a save on another computer, and back. The files on the phone kept their owner and mode.
- Not tested: the Android build of Rebalanced with an edited save. It has the same format as on a computer.

## Free store

```sh
svz iap                 # show which installed games have the free store
svz iap GAME            # switch it on: 1, 2 or rebalanced
svz iap GAME --undo     # put the original game files back
```

With the free store on, every pack in the game's store completes at once, without payment, and lands in the save. That covers Glu coins, coins, and in game 2 the hero and ally bundles. The change takes effect at the next start of the game.

The command changes a fixed set of bytes in one build of each game, on this computer only. It checks the SHA-256 of every file before it writes one, and it leaves a file with another checksum alone. `--undo` writes the original bytes back, so no copy of the old files is kept. It needs Python 3.

| Game         | What changes                                                                                                                              |
|--------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| `1`          | The bank lists its packs again, and a purchase takes the game's own instant branch.                                                       |
| `rebalanced` | The same, and the five "not enough currency" notes of this mod open the bank again.                                                       |
| `2`          | A purchase grants the pack and saves. The bank button, its packs in the "need more" window, and that window's title at the top come back. |

The Extra Edition is refused: it has online play. The phone builds are native code that this command does not change. To get a purchase there, buy it on a computer and copy the save with `svz sync GAME to phone`.

### What is tested

- Game 1: the bank opened from the booster packs, listed coins and Glu coins, and two purchases in a row went into the save.
- Rebalanced: the bank opened from the booster packs and from a shop item, and the item came back after the purchase. The revive, pachinko and legion cooldown notes use the same change but were not opened.
- Game 2: two Glu coin packs, a coin pack from the "need more" window and the Daimyo bundle went into the save, and the Daimyo hero arrived at level 5.
- `--undo` gave back files with the original checksums.

## Desktop UI patch (`svz ui`)

```sh
svz ui                  # show which installed PC builds have the desktop UI patch
svz ui 1                # patch game 1 (snapping menus, mouse wheel, enlarged corner buttons)
svz ui 2                # patch game 2 (240 FPS wheel/tween snapping, enlarged unclipped corner buttons)
svz ui 2 --undo         # restore original UI bytes
```

`svz ui` composes cleanly with `svz iap` in either order (zero overlapping bytes, checked by SHA-256).

## Dead servers (`svz net`)

```sh
svz net                 # show which installed games are clean
svz net GAME            # clean a game: 1, 2 or extra (svz does this before each start)
svz net GAME --undo     # put the original files back
```

`--undo` does not last: the next `svz GAME` cleans the files again, and no setting stops that. It is there to give you the original files, for example to compare or to copy them.

The publisher closed the servers of these games, but the builds still ask them. The answers are gone for good, so `svz net` ends the calls.

| Game         | What it asked                                                                                       | What changes                                                                |
|--------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------|
| `1`          | The newest version, in the main menu and after a pause.                                             | Both checks end at once. The old names become names in `.invalid`.          |
| `2`          | New game data, at the start and in the store. It also sent the log of its last run to a log server. | Both calls end at once. The old names, also of multiplayer, get `.invalid`. |
| `extra`      | The newest version of the original game, as in game 1.                                              | Both checks end at once. Its own online servers stay as they are.           |
| `rebalanced` | Nothing.                                                                                            | Nothing.                                                                    |

No host in `.invalid` can ever exist. `svz net` works with `svz iap` and `svz ui` in any order, and it checks the SHA-256 of each file as they do. A build with another checksum, such as a new release of the Extra Edition, stays as it is and starts without network until `svz net` knows it.

Only addresses that the game calls or opens change. The texts that it shows, such as the terms on the About page, stay as they are: they are in data files that `svz net` does not touch.

These calls stay: Unity's statistics in all builds, public time servers in game 2, and the pages that a button of game 2 or the Extra Edition opens in the browser.

### What is tested

- The host names that Wine looks up, before and after, from the start to a level (games 1 and 2) or to the main menu (Extra). Before, each game asked a dead server. After, none did. The log server of game 2 did not show up in the test: that call was found in the code.
- Game 2 with the change: a level, the store, and multiplayer, which shows "Login failed" and goes back.
- The Extra Edition was tested without network, so its online play was not tested with the changed file.
- All eight combinations of `svz net`, `svz iap` and `svz ui`, in every order, and each `--undo`.

## Android multiplayer touch-freeze patch (`svz mp-patch`)

```sh
svz mp-patch SvZ2-arm64.apk SvZ2-arm64-mp-fixed.apk
```

In `PhilippM7/Samurai-Vs-Zombies-2` (`v1.1-arm64`), `GluiProcessBase.OnProcessDone()` invokes `Event_ProcessDone(this)` before setting `Event_ProcessDone = null`. Entering Multiplayer with `OfflineBackend` triggers a synchronous re-entrant `ALERT_CLEAR` that re-subscribes `Event_ProcessDone` for the exit phase, which the outer call then wipes to `null`. `Machine_Alerts` remains stuck at exclusive layer 2 and `InputExcluder` drops all touch input.

`svz mp-patch` verifies the SHA-256 of both `lib/arm64-v8a/libil2cpp.so` and `lib/armeabi-v7a/libil2cpp.so`, reorders the null store ahead of `bl ProcessDoneHandler::Invoke` in `GluiProcessBase::ProcessDone` and `GluiProcessBase::OnProcessDone`, 16 KB-aligns with `zipalign -P 16 4`, and signs with a persistent keystore in `~/.local/share/samurai-vs-zombies-tools/svz2-mp-fix.jks`. Back up your phone save (`svz sync 2 from phone`) before uninstalling the upstream-signed APK once.
