# Robobrow Git remotes and daily sync

Author GitHub: **robobrow**. This Morrowind workspace and the FF7 tactics mod are separate repos.

## Remotes (this workspace)

| Remote | URL | Role |
|--------|-----|------|
| `origin` | https://github.com/robobrow/morrowind-mods.git | Source of truth for Morrowind docs / tools / Kado patches |
| `gitlab-archive` | git@gitlab.com:clevertree/morrowind-mods.git | Read-only archive |

`main` tracks `origin/main`. Do **not** force-push local history over GitHub (histories were rewritten during migration).

FF7 live sources stay on disk under `tools/ff7/` and `docs/ff7/` but are **gitignored** here — they belong in [robobrow/ff7-pc-autobattle-mod](https://github.com/robobrow/ff7-pc-autobattle-mod).

## FF7 repo

| | |
|--|--|
| GitHub | https://github.com/robobrow/ff7-pc-autobattle-mod |
| Default local clone | `%USERPROFILE%\source\ff7-pc-autobattle-mod` |

### Track / ignore (Party Tactics)

**Track:** `kado_tactics` sources + prebuilt `KadoTactics.dll` / `inject_x86.exe`, `mods/Kado_Party_Tactics/**`, `docs/*`.

**Ignore:** `*.obj` / `*.log` / `*.pdb`, memory dumps, `%TEMP%` inject copies.

**Optional:** Phys Atk pack, Dialog POC (not required to run Support).

## Sync after a playtest session

From the Morrowind game folder:

```bat
python tools\sync_robobrow.py
python tools\sync_robobrow.py --push
```

- Default: copy workspace → FF7 clone and print status.
- `--commit`: create a commit if dirty.
- `--push`: commit (if needed) and push to GitHub.

Override clone path with `FF7_AUTO_CLONE` or `--clone`.

## Rollback

**FF7 tactics**

```bat
cd %USERPROFILE%\source\ff7-pc-autobattle-mod
git log --oneline
git checkout <good-sha> -- kado_tactics/
```

Then rebuild (`kado_tactics\build.bat`) if you restored sources only, or re-inject the restored DLL.

**Morrowind docs / patches**

```bat
cd /d C:\Games\Steam\steamapps\common\Morrowind
git log --oneline
git checkout <good-sha> -- path\to\file
```

## Cadence

Run `sync_robobrow.py --push` when you finish a session (or when you ask the agent to sync). Silent nightly auto-push is optional later via Task Scheduler.
