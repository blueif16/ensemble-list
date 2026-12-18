# Making a new format

A format is a page you write that shows one kind of file in the app, as the app's own views do. It's found while the app runs: no build and
no restart. Save a file of the format and the open tab loads it again.

## Before you write one

Only when the sentence "With the app's views, and with a board of these files, they still can't ___" has a real ending (SKILL.md, part 2). Then answer:

1. **Which file?** One type, one file for each thing the person judges. Take a type that exists (`.csv`, `.json`, `.srt`) and write down its
   fields. If it's JSON, give it a double ending that says what it is: `film.mix.json`.
   - **The result has to be made from it.** If a script already holds the values (the levels in a `mix.sh`), move them into the file and let
     the script read them there. Otherwise the person corrects the view and the film stays as it was.
   - **It names other files, it doesn't hold them.** When the view needs subtitles and the voice too, the file that opens names them by
     relative path, and the page reads them ("Files beside it").
2. **What do they do with it?** Name the one thing: compare two takes, find a bad cut, see where two things collide. Everything in the page
   serves that. What it doesn't need stays out.
3. **What can be pointed at?** Every part a person would talk about needs a place in the file's own terms: a row, a key, a second, an
   id. You get that place with their words and have to find the spot in the file with it.
4. **What do they see first?** In a tab 400 pixels wide, and later as a still on a board, the main thing has to be there without a click.

## The folder

```
ensemble format new subtitles --opens srt --name "Subtitles"
```

makes the folder where the app looks for it and prints where it is. In it are a page that already shows its files line by line and an example. `ensemble format
list` names all there are, with their folders. Your own are in `.ensemble/formats/` in the person's home, on the machine the app runs on: from
WSL that's the Windows home, not your `~`.

```
subtitles/
  format.json     what it is and which files it opens
  page.html       draws the file
  guide.md        for agents: how to write its files, with an example
```

A script that every file of the format needs, such as one that measures, lies in the folder too, and the guide says how to run it. What makes
the project's result stays in the project: the format's folder doesn't go along when the project moves to another computer.

| Field of `format.json` | |
|---|---|
| `id` | small letters, digits and dashes, beginning with a letter, at most 40. Not one of the app's own: `canvas`, `images`, `storyboard`, `docs`, `document`, `video`, `browser`, `html`, `chat`, `format` |
| `name` | what the person reads on the tab |
| `opens` | the ends of the file names it shows. The longest match wins, so `mix.json` beats a format that opens `json` |
| `size` | the box a file of it gets when the person drops it on a board, width and height: `[480, 270]` for a deck, `[452, 640]` for a page of a document, `[480, 180]` for a sound. Left out, the box is small and shows the file's name until it's made larger |

**When it opens:**

- by itself, for a file whose name ends that way;
- where it's asked for by its id: `ensemble present 'film.json?open=mix#music'`, a workflow's step with `"view": "mix"`, and a double-click on
  a board where the box has `"customData": { "ensemble": { "open": "mix" } }`. That is also the only way to see a type the app's own views have
  (`.md`, `.png`, `.mp4`) in a format: they keep those;
- an own format with the id of one that ships takes its place. Do that only when the person wants theirs changed.

## The smallest one that works

Three files. Write over what `ensemble format new` made, and change what is yours.

`format.json`

```json
{ "id": "subtitles", "name": "Subtitles", "opens": ["srt"] }
```

`page.html`

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>Subtitles</title>
<style>
  body { padding: 12px; }
  p { display: flex; gap: 16px; margin: 0; padding: 6px 8px; border-radius: var(--border-radius-sm); white-space: pre-line; }
  time { flex: none; color: var(--color-text-tertiary); font-variant-numeric: tabular-nums; }
  #wrong { position: sticky; top: 0; padding: 6px 8px; background: var(--color-background-secondary); color: var(--color-text-danger); }
  #wrong:empty { display: none; }
</style>
<body>
<div id="wrong"></div>
<main></main>
<script>
  // The talk with the app: the same in every format.
  let last = 0;
  const waiting = new Map();
  const send = (message) => window.parent.postMessage({ jsonrpc: "2.0", ...message }, "*");
  const tell = (method, params = {}) => send({ method, params });
  const ask = (method, params = {}) => new Promise((yes, no) => { waiting.set(++last, [yes, no]); send({ id: last, method, params }); });
  window.addEventListener("message", ({ data: m }) => {
    if (m?.jsonrpc !== "2.0") return;
    if (m.method === "ui/notifications/tool-result") draw(m.params.content[0]);
    else if (!m.method && waiting.has(m.id)) {
      const [yes, no] = waiting.get(m.id);
      waiting.delete(m.id);
      m.error ? no(new Error(m.error.message)) : yes(m.result);
    }
  });
  ask("ui/initialize", { protocolVersion: "2026-01-26", appInfo: { name: "Subtitles", version: "1" }, appCapabilities: {} })
    .then(() => tell("ui/notifications/initialized"));

  // The file, when it opens and each time it changes. What can't be read leaves the last good state standing.
  const main = document.querySelector("main"), wrong = document.querySelector("#wrong");
  function draw(file) {
    let cues;
    try {
      if (file.resource?.text === undefined) throw new Error("This isn't text, or it's too long.");
      cues = read(file.resource.text);
    } catch (e) {
      wrong.textContent = e.message;
      return;
    }
    wrong.textContent = "";
    main.replaceChildren(...cues.map(({ at, time, words }) => {
      const line = document.createElement("p"), when = document.createElement("time");
      line.dataset.place = `t=${at}`;
      when.textContent = time;
      line.append(when, words);
      return line;
    }));
    if (!cues.length) main.textContent = "There are no lines in this file yet.";
  }

  function read(text) {
    const lines = text.split(/\r?\n/), cues = [];
    for (let i = 0; i < lines.length; i++) {
      if (!lines[i].includes("-->")) continue;
      const t = /^\s*(\d+):(\d\d):(\d\d)[,.](\d{3})\s*-->\s*\d+:\d\d:\d\d[,.]\d{3}/.exec(lines[i]);
      if (!t) throw new Error(`Line ${i + 1} should be like 00:00:01,000 --> 00:00:02,500`);
      const words = [];
      while (lines[i + 1]?.trim()) words.push(lines[++i]);
      cues.push({ at: (+t[1] * 3600000 + +t[2] * 60000 + +t[3] * 1000 + +t[4]) / 1000, time: `${t[1]}:${t[2]}:${t[3]}`, words: words.join("\n") });
    }
    return cues;
  }
</script>
</body>
</html>
```

`guide.md`

````markdown
# Subtitles

Shows a subtitle file (`.srt`) as its lines with their times, to read through what is said and when.

```
1
00:00:01,000 --> 00:00:03,200
Bring it along.

2
00:00:03,600 --> 00:00:06,000
Somebody here can mend it.
```

- Each line has a number, its times as `hours:minutes:seconds,milliseconds`, its words, and an empty line after it.
- Keep the lines in the order of their times, and don't let two overlap.

A place is the second at which a line starts: `film.srt#t=3.6` is the second line here.
````

That is all of it: the person can click a line, select words in it, comment on it and send it to you, and `ensemble present film.srt#t=3.6` goes
to it. Two bigger ones ship with the app. From this page: `../../../formats/table/` (rows and cells, and a long file that is drawn piece by
piece) and `../../../formats/sound/` (a waveform on a `<canvas>` with places that are anywhere, and a file that is read in parts).

## What the app does with the parts

Put `data-place` on every part a person would talk about. The app then does the rest, the same way in every format: picking it with a click
(more with Shift), the menu on a right-click, selecting words, comments and their marks, sending it to you, going to the place you show, and
coming back to where the person was. So never make a comment box, a toolbar for what is selected, or a highlight for what is shown.

- **The value is the place,** in the file's own terms and without `#`: `data-place="t=3.6"`, `data-place="music@9.5-12"`. The app finds a part
  by exactly this text, so the guide says how it's written. When a place is drawn twice, the app goes to the first.
- **`data-label` is what a person calls the part.** Without it the app takes the words in the part. An empty box or a drawn shape has none, so it
  needs one.
- **Parts can lie in each other;** the innermost under the pointer counts. Buttons, links and fields in a part stay yours, and so does any click
  you call `preventDefault()` on.
- **On a drawing,** a shape in an SVG can carry a place. For a stretch that has no shape of its own, or on a `<canvas>`, lay an empty `<div>`
  with the place over it.
- **A mark is a ring over the part and a tint behind what it holds.** The ring lies over everything, so it's seen on a picture or a filled
  shape too, and the tint never hides the part's words. Nothing in your page has to make room for either.
- **Where any spot can be a place** (a moment in a sound), lay the box when the person points, then call its `click()`: the app picks it as if
  they had clicked it. Call `preventDefault()` on the real click. Lay a box for each place in `ensemble/marks` and for the one in
  `ensemble/show` too, and the app marks it and goes to it.
- **When boxes move** without the page scrolling (the person looks closer), put them in anew with `replaceChildren`: the app then looks where
  they are now. Leave out the ones that are out of view. Make each at least 4 pixels wide, or the app's outline doesn't fit.
- **Under a head that stays at the top,** give the parts a `scroll-margin-top` of its height.
- A page inside the page (`<iframe>`) works too; give the iframe its place.

## What the page and the app say

The messages are those of [MCP Apps](https://github.com/modelcontextprotocol/ext-apps/blob/main/specification/2026-01-26/apps.mdx), JSON-RPC
with `postMessage`. What begins with `ensemble/` is the app's own.

| | Message | What it's for |
|---|---|---|
| you ask | `ui/initialize` | first of all. The answer's `hostCapabilities` says what this version of the app can do |
| you tell | `ui/notifications/initialized` | you're ready. The file comes only after it |
| you hear | `ui/notifications/tool-input` | `arguments.file` and `arguments.name`: the file's address and name |
| you hear | `ui/notifications/tool-result` | **the file**, in `content[0]`. It comes again, whole, with each change. Draw it at once, and the person stays where they were |
| you hear | `ensemble/show` | `{ place, mark, note }`: the app goes there. You need it only if the part isn't drawn yet (draw it now), or if a place can also lie between your parts: then go there yourself and call `preventDefault()` on the event. `mark: false` means going back to where they were, without marking |
| you ask | `ui/open-link` | `{ url }`. An ordinary link in the page opens the same way |
| you hear | `ui/notifications/host-context-changed` | light or dark changed. Only for what you draw on a `<canvas>`; CSS changes by itself |

`content[0]` has one of three forms:

| | |
|---|---|
| `{ type: "resource", resource: { uri, mimeType, text } }` | text in UTF-8 |
| `{ type: "resource", resource: { uri, mimeType, blob } }` | anything else, in base64 |
| `{ type: "resource_link", uri, name, mimeType, size }` | too long to hand over (text over 32 MB, anything else over 8 MB). Up to 32 MB the page still reads it whole: `resources/read` with that `uri`. Any file can be read in parts, and a picture, sound or film shown by its `uri`, at any size |

A `blob` is read with `Uint8Array.fromBase64(blob)`. `Uint8Array.from(atob(blob), ...)` takes over fifty times as long: a second for 8 MB. A
file that isn't text can still arrive as `text` when all its bytes happen to be, as in a silent `.wav`.

Ask for the following only when `hostCapabilities` names it. Otherwise it comes back as an error, and the page has to be useful without it.
Don't show a control that can't work.

| In `hostCapabilities` | You can ask |
|---|---|
| `serverResources` | `resources/read` with `{ uri }`: another file, see below |
| `experimental.ensemble.read` | `ensemble/read` with `{ uri, from, length }`, in bytes: a part of a file, the shown one or one beside it, however long that is. The answer is `{ blob, size }`, at most 8 MB at once. Ask for 1 MB at a time, so that the window stays quick |
| `experimental.ensemble.save` | `ensemble/save` with `{ text }` or `{ blob }`: the shown file's whole new content. Refused when the file has changed since you got it; you then get the new one. Your own change doesn't come back to you |
| `message` | `ui/message` with `{ role: "user", content: [{ type: "text", text }] }`: a message to the chat, only right after a click or a key |
| `updateModelContext` | `ui/update-model-context` with `{ content: [{ type: "text", text }] }`: what you should know about the page with the person's next message (which take is playing). The last one counts |

A page that draws its parts on a `<canvas>` has no elements to put places on. It tells the app itself, in pixels from the page's corner: what is
picked, `ensemble/select` `{ items: [{ place, label, quote }], rect: [x, y, w, h] }`; where commented places are, `ensemble/where`
`{ rects: { "<place>": [x, y, w, h] } }`, for those it hears in `ensemble/marks` `{ places: [{ place, on }] }`; and what is in view,
`ensemble/at` `{ place }`. Empty boxes over the canvas are less work.

### Files beside it

- **Show or play one:** `new URL("audio/voice.wav", file.resource.uri).href` in an `<img>`, `<audio>` or `<video>`. `#t=8,12` plays a part. Its
  content stays closed to the page: `fetch` is refused, and a canvas or Web Audio gets nothing from it.
- **Read one:** `resources/read`, for files in the shown file's folder or below, or in the format's own, up to 32 MB each; longer ones with
  `ensemble/read`, in parts.

  ```js
  const { contents: [srt] } = await ask("resources/read", { uri: "voice.srt" });                       // srt.text
  const { contents: [wav] } = await ask("resources/read", { uri: "audio/voice.wav" });                 // wav.blob, in base64
  const sound = await new OfflineAudioContext(1, 1, 48000).decodeAudioData(Uint8Array.fromBase64(wav.blob).buffer);
  ```

- **When one changes** that the page has read, it hears `notifications/resources/updated` `{ uri }` and reads it again. For a picture add `?v=2`
  to its address, or the old one stays; a sound is loaded again by `load()`.
- **What takes long to work out** (which words are said in an hour of sound) a script measures. It writes the numbers into a part of the shown file that
  nobody edits by hand, or into a file beside it, and the guide says when to run it again. If they're older than what they were measured from,
  the page says so.

## What it has to look like

The app puts its own look under the page: background, words, font, sizes, light and dark. Write as little style as you can and take the
colours and sizes from these names (they are the standard's):

| | |
|---|---|
| Behind things | `--color-background-primary` (the page), `-secondary` (raised), `-tertiary` (sunken), `-info` (shown or chosen), `-danger`, `-success`, `-warning` |
| Words | `--color-text-primary`, `-secondary`, `-tertiary`, `-info`, `-danger`, `-success`, `-warning` |
| Lines | `--color-border-primary`, `-secondary` (stronger), `--color-ring-primary` (focus) |
| Type | `--font-sans`; `--font-text-xs-size`, `-sm-`, `-md-`, `-lg-`, each with `-line-height`; `--font-heading-…`; `--font-weight-medium`, `-semibold` |
| Corners, shadows | `--border-radius-sm`, `-md`, `-lg`; `--shadow-sm`, `-md` |
| Six colours that only tell things apart | `--pigment-1` to `--pigment-6` for the thing, `-soft` for an area, `-ink` for words in it. The app's own names |

In dark, the coloured backgrounds (`-info`, `-danger`, `-soft` and so on) are see-through, so what lies over other words (a line that stays at the
top) gets `--color-background-secondary`. And the borders are very faint there: they separate things, but nothing that means something can
be drawn with them.

Build it for these, whatever it draws:

- **It shows the file as it is now.** You and the person both change the file while it's open. Draw again from the new content, and keep what
  the person has opened or set in the page.
- **It says when the file is wrong.** In the middle of an edit the JSON may not parse. Keep the last good state with one line about what is
  wrong and where, never an empty page.
- **Text goes in as text** (`textContent`), never as HTML put together from the file.
- **Still when nothing happens.** No animation that runs by itself, no polling, no timer. What plays, plays after a click and stops.
- **A place comes from the file,** not from the order on screen. After something is inserted, the old place should still mean the old thing.
- **Light and dark, and any width** from about 400 pixels up: it's shown beside the chat, next to other things.
- **Everything it needs lies in its folder.** Nothing from the network: the person may be offline. A module beside the page doesn't load
  (`<script type="module" src>`); a plain script does. A library that comes only as a module is read with `resources/read` and then imported from a
  `URL.createObjectURL(new Blob([text], { type: "text/javascript" }))`; a worker starts from such an address too (`../../../formats/pdf/`).
- **If it changes the file, it writes only what the person changed** and leaves the rest as it was, fields you don't know included. The file
  is the only truth: nothing is kept in the page alone.

## Its still, on a board

On a board a file of your format shows a picture of your page. The app opens the page at the box's size, in the board's light or dark, gives
it the file and the place in the box's link (`deck.pptx#slide=3`), and takes the picture once the page has drawn. A still is to recognise
the file at a glance, so it shows content and no controls: the slide, the page, the rows, the waveform.

- **The page knows it's a still:** `<html data-still>` is set before your first style runs, and `ui/initialize` answers with
  `displayMode: "inline"` (a tab says `"fullscreen"`). The app hides every button, field and `<audio>` that isn't a part. Hide the rest in CSS:

  ```css
  [data-still] :is(header, .toolbar, .error) { display: none; }
  [data-still] body { overflow: hidden; }
  ```
- **Show the place, and only it:** of `slide=3` that slide as large as it fits, of `page=4` that page, of `t=14,17.5` that stretch. Without
  a place, the start. The place comes as `ensemble/show` with `mark: false`; when your page goes there itself, call `preventDefault()` on that
  message, or the app waits for a part with that place for up to 3 seconds.
- **Say when you're still working.** The app takes the picture when the file is there, something is visible, and nothing has changed for a
  moment. If your page decodes, measures or reads more after it has the file, set `document.body.ariaBusy = "true"` and take it away
  (`null`) when everything is drawn. After 9 seconds the picture is taken whatever it shows.
- **Nothing else works there:** nobody clicks, `ui/message`, `ensemble/save` and opening links are refused, and nothing comes from the
  network. Reading the file's folder and your own folder works as in a tab.
- A page that does none of this still shows something sensible: what it shows when it opens, without its buttons. One that shows nothing
  (an error, or a file it can't read) leaves the file's name in the box.

## guide.md

Its reader is an agent that has never seen the format and is asked to change a file of it. On one page:

1. What the file is for, in a sentence.
2. A whole small example that works.
3. Every field: what it means, its unit, what happens when it's left out.
4. What a place means and exactly how it's written (`film.mix.json#music@9.5-12`), so that a click can be found in the file.
5. What to do after a change: a script to run, a result to make again.
6. What not to do: the mistakes you made while building it.

When the person points at something in such a file, the agent gets the guide's path with it. An agent that is only told "make the next one" doesn't.
If the project has an `AGENTS.md` or `CLAUDE.md`, add a line to it: "`*.mix.json`: read `<the format's folder>/guide.md` first."

## Check it

```
ensemble format check mix film.mix.json
python3 <this skill>/scripts/check-format.py <the format's folder> film.mix.json --look look.html --place music@9.5-12 --comment music@3-4 --then broken.mix.json
google-chrome --headless --virtual-time-budget=6000 --window-size=1840,1100 --screenshot=look.png "file://$PWD/look.html"
```

`ensemble format check` reads the files and says what is missing or wrong. It doesn't run the page. The script does: it writes a page that shows
the format outside the app, wide in light and 400 pixels wide in dark (`--swap` for the other two), at the right the two stills a board would
show (480 by 270 and 240 by 320), and under them everything the format said, what failed in it, and how many parts can be pointed at. A still
that shows nothing, or is still busy after 3 seconds, is said there too. `--comment` marks a place as if it had a comment. `--then` hands over a second file after a moment, as if the first had changed. Any
Chromium browser will do, Edge too.

1. A real file first, not only your small example. Then an empty one, one with a hundred times as much (make it with a few lines of script), and,
   with `--then`, one that is broken in the middle and one with a small change: the place and the mark stay. Look at each picture.
2. Then click, on the same page, with a browser you can drive (Playwright): each thing a person would point at, and what plays or opens. The
   page says which part a click picked. If it names a bigger part than you meant, a `data-place` is missing.
3. Give another agent only `guide.md` and a request ("lower the music under the second line"). If it has to ask or gets it wrong, the guide is
   incomplete. Fix the guide, not the answer. Without another agent, do it yourself on a new file, by what the guide says and nothing else.
4. In the app, show the person one real file and ask about the one thing it's for. If the tab names a fault, it has the file and the line.
   Formats need the in-app browser, which is on Windows first. Elsewhere the tab says so: show the file another way and tell them.

## Good and poor

- **Good:** `film.mix.json` holds tracks, times and levels. The page draws the levels over time and marks where the music covers the voice.
  The person points at a mark, which is `film.mix.json#music@9.5-12`. The agent changes one number, and the page shows it.
- **Poor:** `report.dashboard.json` with a list of widgets, and a page that draws any widget. It has become a program for making views, its
  guide is longer than the files, and nobody can say what it helps to decide. Write the report in Markdown.
