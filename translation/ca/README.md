# Metroid: Zero Mission en català

A Catalan fan translation built from this decompilation. Catalan replaces the German slot
(`LANGUAGE_GERMAN`, the 2nd entry of the language selector) of the EU build; Spanish, English,
French and Italian stay exactly as in vanilla. Releases are `.bps` patches against the vanilla EU
ROM (SHA1 `0fd107445a42e6f3a3e5ce8c865f412583179903`, also in `mzm_eu.sha1`). Everything about
the translation lives under `translation/ca/`. The ROM is never committed or distributed.

The Catalan was first laid out in the Spanish slot, and the vanilla Spanish stays its model:
the linter compares the text's control codes and layout with the Spanish (`catext.REFERENCE`),
the graphics are composed on the Spanish sheets, and the ending sprites are the Spanish ones,
all written to the German slot (`catext.SLOT`).

## Layout

```
text/<category>.txt   the Catalan text: message, location, description, story, file_screen
font/glyphs/XXXX.png  edited glyphs (char ID in hex), drawn over the extracted EU font
font/widths.txt       sCharacterWidths overrides for those glyphs
gfx/<asset>.png       edited graphics; <asset> is the path under data/ without .gfx.lz
screens/<name>.png    graphics drawn as they show on screen, where only Catalan replaces a
                      graphic every language shares (the game over title)
identical.txt         IDs whose Catalan is meant to equal the English
glossary.md           terminology (APPROVED / PROPOSED), STYLE.md, notes/translator-notes.md
RELEASE_CHECKLIST.md  what a release needs
ca.mk                 the LANG_CA build, included from the top-level Makefile
include/ca/layout.h   per-language layout constants
credits.txt           the Catalan translators, added to the staff credits
translations.csv      every string in English, Spanish and Catalan, for playtesting (generated)
tools/                generators, linter, GAP tool, graphics and font tools, CI
reference/            your private references (e.g. am2r-glossary.csv); gitignored
build/, dist/         generated files and CI outputs; gitignored
```

Upstream files touched: `Makefile` (one `include`); `linker.ld` (the transfer ROM kept at its
vanilla address, see "GBARunner3" below); `#ifdef LANG_CA` wraps around vanilla code
in `src/data/text_data.c` (the German blocks), the EU half of `sCharacterWidths` in
`src/data/menus/pause_screen_data.c`, the German helmet position and the generated Catalan title
in `src/data/menus/game_over_data.c` (loaded by `ca/game_over.h`, included by
`src/menus/game_over.c`, in a line added to `GameOverInit`), the EU `sCredits`, the German ending sprites
(`sFullLinesGermanOam_0` to `sEndingImageOam_NewRecordGerman`) and tables
(`sEndingImageOam_{FullLines,ClearTime,Collecting}_German`) in
`src/data/ending_and_gallery_data.c`, the German "Mission accomplished" frame in
`src/data/chozodia_escape_data.c`, the generated Catalan intro text in `src/data/intro_data.c`
(selected by `ca/intro.h`, included by `src/intro.c`), and the sizes of
`sEraseSramMenu{Question,Confirm}GermanGfx`, `sEndingImageTextGermanGfx` and
`sEndingImageNumbersMiscGermanGfx` in `src/data/menus/erase_sram_data.c`,
`src/data/ending_and_gallery_data.c` and their headers (unsized for LANG_CA, where the Catalan
graphics compress bigger); in `include/data/ending_and_gallery_data.h`, the sizes of the German
typed-letter tables (`ca/layout.h`) and, in `include/data/chozodia_escape_data.h`, of the German
"Mission accomplished" frame; the `CA_PREVIEW` hook in `src/in_game.c`; and
`.github/workflows/catalan.yml`. No Spanish data is touched.

## Building

```sh
make extract REGION=eu                       # once, from your base ROM (below)
make eu                                      # vanilla: still matches mzm_eu.sha1
make eu LANG_CA=1                            # mzm_eu_ca.gba, Catalan in the German slot
make eu LANG_CA=1 CA_SELFTEST=1              # plumbing self-test: byte-identical to vanilla
translation/ca/tools/ci.sh                   # everything CI runs, plus the .bps in dist/
```

Switching between these is safe: objects that depend on the mode are rebuilt automatically.
Tools need python3 with Pillow, cpp, libpng-dev (gbagfx) and, for the emulator tools, libmgba-dev.

## Translating text

Each `text/<category>.txt` line is `ID = "text"`, with the IDs of the pointer tables in
`src/data/text_data.c` (the German ones, which the Catalan replaces; every language has the same
IDs) and the codes and escapes of the Spanish original (`{COLOR(5)}`, `{A_button}`, `\n`). IDs
left out show in English, so the game always builds.

```sh
python3 translation/ca/tools/gap.py fix      # recompute the centring GAPs
python3 translation/ca/tools/lint.py         # check everything (--release: also completeness)
python3 translation/ca/tools/render.py out.png "{GAP(88)}{COLOR(5)}Raig llarg"   # quick preview
python3 translation/ca/tools/review.py       # refresh translations.csv (CI checks it is current)
```

`translations.csv` lists every string side by side (English, Spanish, Catalan, where it shows,
status) for checking during a playthrough. Write your remarks in its `notes` column:
regenerating keeps them.

### Reviewing in Poedit

```sh
python3 translation/ca/tools/po.py export                 # translation/ca/build/mzm-cat-ca.po
python3 translation/ca/tools/po.py import FILE.po --dry-run   # show what would change
python3 translation/ca/tools/po.py import FILE.po         # write it back
```

CI also puts `mzm-cat-ca.po` in each run's artifact, so it can be downloaded without building.
In Poedit each entry is a text ID (the context): English source, Catalan translation, and in the
sidebar the Spanish, where it shows and its line limits. Line breaks are real line breaks. Keep
the game's codes (`{COLOR(5)}`, `{A_button}`, …); the `{GAP(n)}` at the start of a line is
recomputed on import, so changing a line's length needs no arithmetic. Use ” for quotation
marks (the game has no straight quote; the import refuses it). Poedit's Comment field is the
`notes` column of `translations.csv`: notes go both ways. Import writes `text/*.txt`, fixes the
GAPs, regenerates the CSV and runs the linter, which reports lines that are too wide or have
lost a code. Entries left empty keep their text; "Needs work" entries are imported and listed.
Graphics strings (menus, ending, intro) aren't in the `.po`: they are drawn by `tools/gfx_*.py`.

The linter compares each entry with the Spanish original: control codes, line count, and width
(no line may pass 224 px). `gap.py vanilla` shows the GAP rules reproduce all 545 shipped GAPs.

## Graphics and font

```sh
make ca-tools                                            # builds the vendored gbagfx
python3 translation/ca/tools/gfx.py export --all         # vanilla assets -> build/gfx/*.png
cp translation/ca/build/gfx/menus/game_over/text_prompt_german.png \
   translation/ca/gfx/menus/game_over/                   # then edit it
python3 translation/ca/tools/font.py export 357 g.png    # a glyph, to edit
```

Keep each PNG's palette and indices; the build re-encodes the PNG and refuses graphics that
overflow their VRAM space or a fixed-size C array. Never commit the vanilla exports in `build/`.
`gfx_assets.json` records each asset's palette row and VRAM limit.

A graphic that every language shares can't be overridden like that without changing the other
languages. The game over title is the one case: `screens/game_over_title.png` is its background
layer as it shows on screen (256 x 80, row 0 of `menus/game_over/palette.pal`), composed by
`tools/gfx_game_over_title.py` from the vanilla letters. `tools/gengameover.py` cuts it into
tiles and a tilemap at build time, and `include/ca/game_over.h` loads them over the vanilla
"GAME OVER" in the German slot only. Edit the PNG (keeping its palette) and rebuild; it can use
192 tiles.

## Testing in the emulator

See `TESTING.md` for playtesting in mGBA, with the preview build that shows every message.

`make ca-emu-tools` builds `build/gbashot` (headless mGBA: scripted input, screenshots, save
states) and `build/bpscheck` (checks a patch with mGBA's own loader).

### GBARunner3

GBARunner3 (DSi, 3DS) rewrites ARM `MSR`/`MRS` instructions at addresses listed in its per-game
config, `configs/BMXP00.json` for the EU game, and with that list turns its JIT off. Eight of
those addresses are in `sTransferRom` (the multiboot image in `cable_link_data`), which the
Catalan build would push 0x10C4 bytes later: GBARunner3 then met data it can't handle there and
stopped before the boot logo. Under `LANG_CA`, `linker.ld` moves `animated_tiles_data` after the
transfer ROM and pads `cable_link_data` back to its vanilla address, 0x0876791C, with about 16 KB
to spare. If the translation grows past that, the link fails with an `ASSERT`: move more
`.rodata` after the transfer ROM. CI runs `tools/gbarunner3_check.py`, which checks that every
listed address holds the vanilla instruction.

## Releasing

A release is a `v*` tag (`v1.0.0`) on `main` plus its notes in `.github/release-notes/<tag>.md`,
in Catalan with an English summary. Go through `RELEASE_CHECKLIST.md` first.

1. Tag the release commit and push the tag: `git tag v1.0.0 && git push origin v1.0.0`. The Catalan
   workflow builds it in release mode and names the patch `mzm-cat-v1.0.0.bps`.
2. Push the notes file to `main`. `.github/workflows/release.yml` waits for the tag's build,
   then publishes the release "Metroid: Zero Mission en català 1.0.0" with that patch and nothing
   else.

Editing a released notes file and pushing it updates that release's notes. Builds that aren't
on a tag are named after the last tag and the commit (`mzm-cat-v1.0.0-3-gabc1234.bps`).

## Base ROM

Every build starts from your own EU dump. `tools/get_baserom.sh` puts it at `mzm_eu_baserom.gba`
in the repo root, and only after its SHA1 matches `mzm_eu.sha1`. It takes the ROM from, in order:

1. `mzm_eu_baserom.gba` already in the repo root (local builds; `*.gba` is gitignored),
2. `$BASEROM_DIR/mzm_eu_baserom.gba` (CI: a checkout of a private ROM repository),
3. `$BASEROM_EU_URL`, a `.gba` or a `.zip` holding exactly one `.gba` (CI: a private link).

### Local

```sh
cp /path/to/your/dump.gba mzm_eu_baserom.gba
translation/ca/tools/get_baserom.sh            # verifies the SHA1
make extract REGION=eu && make eu -j"$(nproc)" && sha1sum -c mzm_eu.sha1
```

### Base ROM in CI

`.github/workflows/catalan.yml` needs the ROM on every run. GitHub secrets are capped at 48 KB,
so the 8 MB ROM can't be a secret itself. Pick one of these.

**Option A (recommended): a private ROM repository with a read-only deploy key.** It stays
private, never expires, and is the same approach upstream metroidret/mzm uses.

1. Create a **private** repository, e.g. `GuillemRoca/mzm-roms`, and commit your dump as
   `mzm_eu_baserom.gba`, at its root or in a folder. It must never be public.
2. Make a key pair just for this (no passphrase):
   `ssh-keygen -t ed25519 -N "" -C "mzm-cat CI" -f mzm-roms-ci`
3. In **mzm-roms**: Settings → Deploy keys → Add deploy key. Paste `mzm-roms-ci.pub` and leave
   "Allow write access" **unchecked**.
4. In **mzm-cat**: Settings → Secrets and variables → Actions.
   - Secrets tab: new secret `BASEROM_REPO_KEY` = the full contents of `mzm-roms-ci` (the private key).
   - Variables tab: new variable `BASEROM_REPO` = `GuillemRoca/mzm-roms`. If the ROM is in a
     folder, also `BASEROM_REPO_PATH` = that folder (e.g. `metroid-zero-mission`): CI then
     checks out only that folder.
5. Delete both key files.

The same with the `gh` CLI:

```sh
gh repo deploy-key add mzm-roms-ci.pub -R GuillemRoca/mzm-roms -t "mzm-cat CI"
gh secret set BASEROM_REPO_KEY -R GuillemRoca/mzm-cat < mzm-roms-ci
gh variable set BASEROM_REPO -R GuillemRoca/mzm-cat --body GuillemRoca/mzm-roms
gh variable set BASEROM_REPO_PATH -R GuillemRoca/mzm-cat --body metroid-zero-mission  # if in a folder
rm mzm-roms-ci mzm-roms-ci.pub
```

**Option B: a private link.** Set the secret `BASEROM_EU_URL` to a direct download link for the
`.gba` or a `.zip` of it. Anyone with the link can download the ROM, so share it with nobody else.
Signed URLs that expire will break CI when they do.

Either way, the workflow never prints the source, uploads the ROM or caches it. Pull requests from
forks get no secrets, so their runs stop at "Get base ROM".

Upstream's own workflow (`.github/workflows/build.yml`, named "Ci") depends on upstream's private
ROM repository, so in this fork it fails whenever it triggers. That is on every pull request; its
push trigger is `master`, which this fork doesn't have. Disable it in the Actions tab rather than
editing it, so upstream merges stay clean.
