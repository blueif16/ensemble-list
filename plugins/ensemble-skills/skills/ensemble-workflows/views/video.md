# The video view: what it reads and what it sends

For an agent that writes a workflow whose step shows a video (`"view": "video"`, or any `.mp4`, `.m4v`, `.mov`, `.webm`, `.mkv`, `.avi`
shown with `--show` or `ensemble present`). Everything here is read from the files beside the video; the view needs no setup.

## What it reads beside the file

| Beside `out/promo-v003.mp4` | What the view does with it |
|---|---|
| `promo-v002.mp4`, `promo-v004.mp4` | **Versions.** A name that ends in `-v` and a number is a version. Files with the same name before `-v`, the same ending and the same folder are the versions of one film; the highest number is the newest. Write each new render as the next number, never over the last: the view offers the new one and marks it new, and the person's comments stay with the version they were made on. A file still being written is not offered until it is whole |
| `promo-v003.timeline.json` | **Rows under the film**, one per clip, that the person can click or drag over to say "this clip", "this stretch". Without it the film is one clip |
| `promo-v003.regions.json` | **Named parts of the picture**, for a video composed of several (a comparison grid, a before and after). A pin then says which part, its file and its own time. Form: `docs/specs/regions.md`; `ensemble video grid` writes one |

## The timeline file

Ours to write for any film, from any tool; the view reads only these fields:

```json
{
  "timeline": {
    "duration": 10.0,
    "tracks": [
      { "kind": "video", "rows": [
        { "label": "Opening", "id": "opening", "absStart": 0, "absEnd": 4.5, "src": "takes/opening.mp4" },
        { "label": "Product", "id": "product", "absStart": 4.5, "absEnd": 10, "src": "takes/product.mp4" }
      ] },
      { "kind": "audio", "rows": [
        { "label": "Music", "id": "music", "absStart": 0, "absEnd": 10, "src": "audio/music.wav" }
      ] }
    ]
  }
}
```

- `timeline.duration`: the film's length in seconds. Needed.
- `tracks[].kind`: what the row group is (`video`, `graphics`, `captions`, `audio`, or your own word). Needed. Sound is drawn last.
- `rows[].absStart`, `absEnd`: the clip's stretch of the film, in seconds. Needed.
- `rows[].label`: the name the person sees. Give every row one; without it the view falls back to the file in `src`, then to a word like "Text 2".
- `rows[].id`, `ref`, `file`, `sourceFile`, `src`: what goes back to you with a comment on the clip (`ref` is what your own edit command
  takes for it; `file` the file that places it; `sourceFile` the clip's own file when it is a scene with clips inside). Left out: `ref` is `kind/place`.
- `rows[].trackIndex`: clips of one kind on different tracks get rows of their own. Clips that overlap get rows of their own anyway.
- `rows[].nested` with `host` (a scene's `id`) or `hostRow {kind, index}`: the clip stands inside that scene and is drawn under it.

A file that can't be read is said in the view, and the film plays as one clip.

## What the person can do, and what arrives

They mark a stretch (In and Out, or a drag on the rows), click a clip, pin a spot or a part of the picture, draw on a frame, and write
words for each. Everything waits in a list and goes to the chat as **one message** when they send it. Each item in it is a link, its
words, and lines that say what it is on:

| What they marked | The link's address | Said with it |
|---|---|---|
| a stretch | `file:///…/promo-v003.mp4#t=3.1,6.1` | the clips showing in it, each with its `ref`, `file` and times |
| a clip | `…#t=0.5,3.5` (the clip's stretch) | `clip #title in compositions/opening.html, 0.50-3.50 s in the film` |
| a moment | `…#t=12.4` | the clip showing then |
| a spot or a part of the picture | `…#t=3.2` or `…#t=3.2&xywh=percent:40,10,20,15` (x, y, width, height in percent of the picture) | the clip showing then; on a composed video, `part "Take 2" of the composed file, made from takes/two.mov, 5.50 s into that file` |
| a drawing | `…#t=1.2` | `picture: …png`, the frame with the drawing, attached to the message |

One item, as its pieces reach you (the layout around them is the chat's):

```
[@review-v001.mp4 0:06.5 (Take 2)](file:///p/exports/review-v001.mp4#t=6.5&xywh=percent:70,40,10,10)
The hand flickers here.
part "Take 2" of the composed file, made from takes/two.mov, 5.50 s into that file
```

The address is what `ensemble present` takes back: `ensemble present 'file:///p/exports/review-v001.mp4#t=6.5'` shows that moment,
`#t=3.1,6.1` marks and loops that stretch.

## Which road a step with `"ask": "review"` takes

`ensemble step ID waiting --show exports/promo-v003.mp4`, then end your turn. The video opens for the person, they comment as above, and
their one message is your next turn. This is the road for every workflow step.

`ensemble review FILE --wait --why "…"` is the other road: a call that waits and answers with one feedback document (a verdict and
the comments, each with `t`, `frame`, `point`, `region`). Use it only outside a step, when you need the answer inside the same turn.

## When you compose a video for review

- Name it as a version (`review-v001.mp4`), so the next round is `review-v002.mp4` beside it.
- Made of several clips: `ensemble video grid A B C -o review-v001.mp4` makes it and its regions file. With your own tool, write the
  regions file yourself (`docs/specs/regions.md`). Without it a comment can't say which clip it means.
- `ensemble video info FILE` gives a file's measured size, frame rate, length and sound as JSON; `ensemble video sheet FILE` a contact sheet.
