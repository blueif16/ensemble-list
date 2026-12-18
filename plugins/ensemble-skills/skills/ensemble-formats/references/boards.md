# Writing a board with files on it

A board is an Excalidraw file (`.excalidraw`, JSON). Everything you know about that format holds. Ensemble adds one thing: an `embeddable`
element whose `link` is a file shows that file.

## A file on the board

```json
{ "id": "today", "type": "embeddable", "x": 0, "y": 0, "width": 390, "height": 844, "link": "screens/today.html" }
```

That's all it needs. Two choices go in `customData.ensemble`, and only when you want something else than the usual:

```json
"customData": { "ensemble": { "open": "table", "show": "still" } }
```

| Field | Meaning | Left out |
|---|---|---|
| `link` | the file, with the place in it that is shown: `film.mp4#t=3.2`, `plan.md#goals` | an empty box |
| `open` | the format a double-click opens the file with, by its id | the usual one for that type of file |
| `show` | `still` or `live`. `live` isn't there yet and is drawn as a still | `still` |

- **`link` is the plain path from the board's folder, with `/` and not percent-encoded:** `screens/my page.html`, not
  `screens/my%20page.html`. Only the place after `#` is unescaped. A file with `#` or `?` in its own name needs its `file:` address, so
  don't name files that way. A relative link lets the folder be moved or sent to somebody.
- **Never invent an element type.** Excalidraw deletes types it doesn't know; it keeps extra fields and `customData`.
- **The box of a page has the page's own size in pixels:** the page is laid out at the box's width and height, so a phone screen gets 390 by
  844 and a title for a 1280 by 720 film gets that. A smaller box cuts it off or lays it out anew. Pictures and films can have any size, in
  their own proportions.
- **A file of a format** (a deck, a PDF, a sound, a table, or one an agent made) shows its format's still: the slide, the page, the
  waveform, the rows, without controls. The place in `link` is what is shown: `deck.pptx#slide=3`, `report.pdf#page=4`,
  `song.mp3#t=14,17.5`. Give the box the format's own proportions: 480 by 270 for a slide, 452 by 640 for a page, 480 by 180 for a sound.
- **One file may be on the board several times,** each box with its own id (`stop-after-neon`, `stop-after-quiet`).
- In Excalidraw itself the box has a thick black outline, unless it has `"strokeColor": "#ced4da", "strokeWidth": 1, "roughness": 0`.
- **Not `image` elements.** They keep a copy of the picture inside the board.

## Ids

Give every element a short id that says what it is: `today`, `today-name`, `today-to-report`. When the person points at something you get
`design.excalidraw?element=today`, and you can point back with `design.excalidraw#today`. Comments hang on ids, so never change one.

## Laying it out

- Work out positions with arithmetic, in a script when there are more than about six things. For a row: `x = i * (width + gap)`.
- **Sizes follow from the whole board,** because the person first sees all of it, fitted to about 1200 pixels. With `W` the board's width:
  names have font size `W / 110`, headings `W / 65`, words on arrows `W / 130`. A board 3100 wide gets 28, 48 and 24. Smaller can't be
  read there.
- **If a name then is larger than about a tenth of its file's height, the board is too big.** Show fewer things, or make one board for each
  decision.
- A name stands above its file, about twice its font size higher; a heading about 3.5 times its own above the files. Aim for an area about
  one and a half times as wide as it is high.
- **Gaps carry meaning.** Things that are one unit (a title and the shot it cuts to) nearly touch: 0 to 20. Things in a row: about a fifth of
  their width. With arrows and words between them: 240 to 260. Between areas, clearly more than inside them.
- The same things get the same size and sit on one line. Order goes left to right.
- No frames or coloured boxes to decorate, and no `groupIds` to hold a pair together: a click then means the group and no longer the file.
  Distance groups things. A frame that lines things up (below) is not decoration.

### Let the board line things up

For a row, a column or a grid that will grow or change, use a frame instead of arithmetic. Ensemble places what is in it and sizes the frame,
and when the person drags one thing, the others make room.

```json
{ "id": "screens", "type": "frame", "name": "Screens", "x": 0, "y": 0, "customData": { "ensemble": { "arrange": "row" } } },
{ "id": "today-name", "type": "text", "frameId": "screens", "width": 215, "height": 33, "text": "This Wednesday", "fontSize": 28 },
{ "id": "today", "type": "embeddable", "frameId": "screens", "width": 390, "height": 844, "link": "screens/today.html" }
```

- `"row"`, `"column"` or `"grid"`, or with choices `{ "as": "grid", "columns": 3, "gap": 40 }`.
- Leave out `x` and `y` of what is in it: the order in the file is the order on the board. A name is a text with the same `frameId`, written
  just before its thing, or with the id `<thing>-name`.
- To add one in the middle, write it after its neighbour, without `x` and `y`. To move the whole, change only the frame's `x` and `y`.
- In a frame without `arrange` nothing is placed for you: give every thing its `x` and `y`, and move them along with the frame.
- Excalidraw shows things without `x` and `y` on top of each other until the person has changed the board once in Ensemble.

## Text and arrows

```json
{ "id": "today-name", "type": "text", "x": 0, "y": -52, "width": 215, "height": 33,
  "text": "This Wednesday", "originalText": "This Wednesday", "fontSize": 28, "fontFamily": 2, "lineHeight": 1.15,
  "textAlign": "left", "verticalAlign": "top", "containerId": null }
```

```json
{ "id": "today-to-report", "type": "arrow", "x": 402, "y": 422, "width": 236, "height": 0, "points": [[0, 0], [236, 0]],
  "startBinding": { "elementId": "today", "focus": 0, "gap": 12 }, "endBinding": { "elementId": "report", "focus": 0, "gap": 12 },
  "startArrowhead": null, "endArrowhead": "arrow", "roughness": 0 }
```

- Fields you leave out get Excalidraw's defaults. `fontFamily` 2 is the plain one, `roughness` 0 draws clean lines. Text width is
  about 0.55 times the font size for each letter; too narrow and Excalidraw cuts the last one.
- `points` count from the arrow's own `x`, `y`, and the first is `[0, 0]`. `width` and `height` are how far the points reach.
- **A binding is written on both sides.** The arrow names the two elements, and each of them lists it:
  `"boundElements": [{ "id": "today-to-report", "type": "arrow" }]`. With one side missing, the arrow stays behind when a thing is moved.
- `focus: 0` aims at the element's middle, so let the arrow start and end at the middle of a side, `gap` away from it.
- Words on an arrow are a `text` with `"containerId": "today-to-report"`, `"textAlign": "center"`, `"verticalAlign": "middle"`, and the
  arrow lists it in its `boundElements` as `"type": "text"`. Say what the person does to get there ("Book").

Around it all:

```json
{ "type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": [],
  "appState": { "viewBackgroundColor": "#ffffff" }, "files": {} }
```

Elements are drawn in the order they stand in.

## Changing a board that exists

**The person works on the board too.** Read the file again right before you write it, change only the elements you mean to, and leave every
field you don't know as it is. Don't lay the whole board out again because you added one thing: where they put something is an answer they gave
you. Put new things beside what is there.

## Check it

1. `python3 scripts/check-board.py path/to/design.excalidraw` (the script is in this skill's folder). It finds files that don't exist, ids
   used twice, bindings with one side missing, and boxes that lie on each other.
2. `python3 scripts/check-board.py path/to/design.excalidraw --look board.html` also writes a page that shows the board roughly as the person
   will see it, with the files in their places. Take a picture of that page in your headless browser at the size it prints, look at it, and
   delete it. It's for your eyes only: the person gets the board.
3. Open each file on it at the size of its box, too. The board looks only as good as they do.
