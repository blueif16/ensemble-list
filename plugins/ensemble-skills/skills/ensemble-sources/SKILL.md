---
name: ensemble-sources
description: Find and use one item from an online library (HDRIs and other 3D lighting, 3D models and Blender assets, fonts, icons, sound effects, music) in a piece of work in Ensemble, without anything being downloaded ahead. Covers each source Ensemble can read, how to search it, how to bring one item into the project with its licence recorded, how to take another size or weight, and what credit its licence asks for. Read when the work needs an HDRI, a font, an icon, a sound or a piece of music the person doesn't already have.
---

# Items from open libraries

Nothing of these libraries is in the app or on this computer. Each is read online at the moment the work needs an item, and only
that item's files come into the project. Ensemble keeps each library's list for a day, so asking again the same day costs nothing.

## The way for every source

1. **Is it added?** `ensemble library source list` shows the sources the person has. If the one you need is missing, add it: from
   the file in the `sources/` folder beside this skill (`ensemble library source add <that folder>/sources/ID.json`), or by its link
   where its paragraph below says so. Adding reads its list once.
2. **Search.** `ensemble library source items ID --find "WORDS"` (every word must be in the name, title, words or kind; `--kind`
   narrows to one kind; `--json` gives every field). Pick by the item's `says` and `kind`; its `preview.still` or `preview.page` is
   what to show the person when they choose.
3. **Bring one.** `ensemble library source bring ID/NAME`, run in the project's folder (`--into FOLDER` puts it under a folder of
   yours). Its files are then plain files in the project, and its source, licence and address are recorded in
   `.ensemble/library/brought.json`. Use the file from there in the work.
4. **Licence.** `bring` refuses an item with no licence recorded. Never write a licence from memory. When an item's licence asks
   for credit (any `BY` or `Attribution`), put its credit line where the work names its credits, and tell the person.
5. **A source that needs a key** (Freesound, Sketchfab, BlenderKit) is added and listed like any other, but until the person has
   given its key, `list` shows it with "needs a key". Freesound can't even be searched without it; Sketchfab and BlenderKit can, and
   only `bring` waits. What waits answers with one sentence: why, the page where the key is made, and the command that gives it. When you get that sentence, stop using that source and tell the person
   exactly that: they make the key on that page, then paste it into the source in the Library (it asks when they open the source),
   or run `ensemble library source key ID` in their own terminal, which asks for it without showing it. Never ask for the key in the
   chat, never put it in a file, a command line or a URL, and never call the service yourself with `curl` or a script: Ensemble keeps
   the key and adds it only to requests to that service. Once it is given, every source of that service works the same day.

Never fetch a whole library, or files for items nobody picked. Larger sizes and other forms are fetched only when the work needs
them, as each paragraph says.

## The sources

**Poly Haven HDRIs** (`polyhaven-hdris`, for lighting a 3D scene). Add: `sources/polyhaven-hdris.json`. Search by place or light:
`--find "indoor"`, `--kind "Abandoned & Ruins"`. `bring` takes the 1k `.hdr` to `hdris/NAME_1k.hdr`. For a larger size, read
`https://api.polyhaven.com/files/NAME`: `hdri.2k.hdr.url` (sizes `1k` to `16k`, forms `hdr` and `exr`) is the address to fetch
into the same folder. Licence: CC0, no credit needed.

**ambientCG HDRIs** (`ambientcg-hdris`, more HDRIs, the most popular 100). Add: `sources/ambientcg-hdris.json`. Search:
`--find "sky"`, `--find "night"`. `bring` takes the item's 1K zip to `hdri/NAME_1K.zip`; unpack it in the project and use what
it holds. A larger size is `https://ambientcg.com/get?file=NAME_2K.zip` (`4K`, `8K`, `12K`, `16K` likewise). Licence: CC0 1.0,
no credit needed.

**Fontsource** (`fontsource`, 2381 open fonts). Add: `sources/fontsource.json`. Search by family or style: `--find "mono"`,
`--kind serif` (kinds: `sans-serif`, `serif`, `slab-serif`, `display`, `handwriting`, `monospace`, `icons`, `other`). `bring` takes weight 400, normal style,
the font's own subset, as `fonts/NAME/latin-400-normal.woff2`. Another weight, style, subset or form: read
`https://api.fontsource.org/v1/fonts/NAME`; `variants.700.italic.latin.url.woff2` (or `.woff`, `.ttf`) is the address. Licence:
each font's own, in its `licence` (most `OFL-1.1`, some `Apache-2.0`); no credit line needed in the work.

**Iconify icons** (one icon set per source, about 290 sets). Pick a set from `https://api.iconify.design/collections` (each key is
a set's prefix, with `name`, `total`, `license.spdx`, `samples`). Add it by its link, with `&info=true`, which carries the licence:
`ensemble library source add "https://api.iconify.design/collection?prefix=PREFIX&info=true" --id icons-PREFIX --department type`
(`sources/iconify-mdi.json` is Material Design Icons). Search: `ensemble library source items icons-PREFIX --find "arrow"`.
`bring` takes one SVG to `icons/PREFIX/NAME.svg`. Licence: the set's, on each icon: most sets `MIT` (157 of 292) or `Apache-2.0`;
about 70 are `CC-BY` and need a credit (the set's name and author, from `collections`); a few are GPL or `NC`: pick another set for
paid work.

**Openverse sounds** (sound effects and music from Freesound, Jamendo and others). It can only be searched, and without a key it
allows 10 searches a day, so each search is a source of its own: `ensemble library source add
"https://api.openverse.org/v1/audio/?q=WORDS&page_size=20" --id sound-WORDS --department sound` (words joined with `+`). Then
`ensemble library source items sound-WORDS`. `bring` takes the sound file to `sounds/…`. Licence: each sound's own (`CC BY 4.0`,
…); its `says` is the credit line, written out: copy it into the work's credits. A licence with `NC` is not for paid work, and one
with `ND` may not be changed (cut, mixed).

**Incompetech** (`incompetech`, 1443 pieces of music by Kevin MacLeod). Add: `sources/incompetech.json`. Search by mood, tempo or
instrument, which are in each piece's words: `--find "calm piano"`, `--find "120 bpm"`, `--kind Action`. `bring` takes the mp3 to
`music/TITLE.mp3`. Licence: CC BY 4.0. The credit line, as the licence page writes it:
`"TITLE" Kevin MacLeod (incompetech.com) / Licensed under Creative Commons: By Attribution 4.0 / http://creativecommons.org/licenses/by/4.0/`.

**ccMixter** (music and samples by many artists, by tag). Add: `sources/ccmixter-instrumental.json` (50 instrumentals), or
another tag by its link: `ensemble library source add "https://ccmixter.org/api/query?f=json&limit=50&tags=TAG" --id music-TAG
--department music`. Search: `--find "piano"`. `bring` takes the upload's first sound file to `music/…`. Licence: each upload's
own (`Attribution (4.0)`, …), with the artist in its `says` ("By NAME."): credit the artist and the title. A licence that says
Noncommercial is not for paid work.

**Freesound** (sound effects and field recordings, searched; needs a key). Each search is a source of its own:
`ensemble library source add "https://freesound.org/apiv2/search/?query=WORDS&fields=id,name,tags,description,username,license,url,previews,images&page_size=50" --id freesound-WORDS --department sound`
(words joined with `+`; `sources/freesound-rain.json` is rain). Keep `fields` as written: without it the answer has no preview to
bring. Then `ensemble library source items freesound-WORDS --find "WORD"`. `bring` takes the sound's high-quality mp3 preview to
`sounds/NAME-ID.mp3`; the original file needs the person's Freesound sign-in through OAuth2, which Ensemble doesn't do, so offer the
preview and say it is the preview. Licence: each sound's own, `CC0-1.0`, `CC BY` or `CC BY-NC`, with the sound's page as where it
was read; for `CC BY` credit the sound's name and its author (in `says`), and `CC BY-NC` is not for paid work. Key: free, made at
https://freesound.org/apiv2/apply.

**Sketchfab** (3D models, glTF; needs a key). Add `sources/sketchfab-downloadable.json` (downloadable models, most liked first), or
a search by its link: `ensemble library source add "https://api.sketchfab.com/v3/search?q=WORDS" --id sketchfab-WORDS --department
blender`. Search: `--find "chair"`, `--kind "Furniture & Home"`. A model with no file in `--json` can't be downloaded: pick another.
`bring` asks the model's download, which names a temporary address, and takes the glTF archive from there to `models/NAME-UID.zip`;
unpack it in the project and import the `.gltf` (Blender: File > Import > glTF 2.0). Licence: each model's own, as Sketchfab's slug
(`cc-by-4.0`, …), read from the model's page; for any `by` licence credit the model's name and its author (in `says`), and
one with `nc` is not for paid work. Key: the person's API token, on https://sketchfab.com/settings/password.

**BlenderKit** (Blender models, materials, HDRIs, scenes and brushes, as `.blend`; its site is now blendkit.com; needs a key). Add
`sources/blenderkit-models.json` (the newest models), or a search by its link:
`ensemble library source add "https://www.blendkit.com/api/v1/search/?query=WORDS+asset_type:TYPE&dict_parameters=1&page_size=40" --id blenderkit-TYPE-WORDS --department blender`
(`TYPE` is `model`, `material`, `hdr`, `scene` or `brush`). The kind is the asset's type and the sub its category: `--kind model`.
`bring` takes the asset's `.blend` to `blender/TYPEs/NAME-ID.blend`; append or link from it in Blender (File > Append). An asset
whose `says` ends "For BlenderKit's paid plan." only comes to an account with that plan; BlenderKit refuses it otherwise, and the
refusal is the answer. Licence: `CC0-1.0`, or BlenderKit Royalty Free, a commercial licence whose terms are on the
asset's page (`preview.page`): send the person there before paid work. Key: the person's API key, on their profile at https://www.blendkit.com/profile.

## Not readable here

Tell the person, and use one of the sources above instead: Quaternius has no list, only a page; Khronos's glTF sample models state
each model's licence in a file of its own, not in their list.
