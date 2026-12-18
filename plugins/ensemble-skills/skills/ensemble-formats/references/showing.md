# Showing a file and getting an answer

The `ensemble` command is on your PATH in a chat that runs inside the app (`$ENSEMBLE_THREAD` is set then). Outside the app, tell the person
the paths instead. `ensemble <command> --help` has every option.

## Show: `ensemble present`

```
ensemble present design.excalidraw                       open it beside the chat
ensemble present design.excalidraw#today,report          frame and mark these elements
ensemble present plan.md#goals                           a heading; plan.md:42 or plan.md:42-60 for lines
ensemble present icons/plate.png icons/darn.png          pictures from one folder, side by side
ensemble present hero.png#xywh=100,80,320,200            a part of a picture
ensemble present film.mp4#t=12,14                        a span, played in a loop
ensemble present song.mp3#t=12,14                        a stretch of a sound, marked; Play plays it in a loop
ensemble present shots.csv#row=12                        a place in a format; its guide says what a place is
ensemble present 'film.json?open=mix#music'              in the format you name, for a file it doesn't open by itself
ensemble present screens/today.html                      a page, in the in-app browser; http://localhost:5173 for a running app
```

- `--note "TEXT"` says what to look at there, in one line.
- Present when there's something to see, not after every save: an open file follows your edits by itself.
- Point at the place, not only the file. "The button is bigger now" with the board's `#tables` saves them the search.

## Ask and wait: `ensemble review`

```
ensemble review icons/ --wait --why "Pick the app icon; the store pictures are made from it"
```

It takes a `.md` file, a board, a video, a folder of pictures, some pictures from one folder, or a file that opens in a format. `--why` is
needed: what to check, and why now.

| Exit code | Meaning | You |
|---|---|---|
| 0 | approved | go on |
| 1 | changes asked for, or a comment sent ahead | read the answer it prints, do all of it, then show it once more |
| 4 | no answer yet (it waits 110 seconds unless you say otherwise: `--timeout 30m`) | end your turn. The answer reaches you as a message |

The answer is JSON (`--format md` for text). Each comment has its words and its place: lines, element ids, a region, a time. For pictures
there are also the ones they picked and rejected.

In a project with a `progress.json` the steps do this instead: `ensemble step ID waiting --show FILE`, then end your turn. The project's
guide tells you how.

## What the person sends by themselves

They can select something in a view and write to you, or comment on it, at any time. It comes with their message as an address:

- `design.excalidraw?element=today`: an element of the board
- `icons/plate.png#xywh=200,120,300,260`: a part of a picture
- `film.mp4#t=3.1,6.1`, `song.mp3#t=3.1,6.1`: a span, in seconds
- `shots.csv#cell=12,3`: a place in a format's file. What it means is in the format's guide

Look at that place before you answer. When two addresses come with one remark, the file itself and where it lies on the board, change the
file.

Comments have ids. When you have dealt with one, say so where they asked, and leave closing it to them:

```
ensemble comments design.excalidraw                                                    what is still open
ensemble comments design.excalidraw --addressed t3 --pointer "screens/tables.html#book"  done, and where
ensemble comments design.excalidraw --reply t3 --body "Do you mean both buttons?"
```

They are kept in `.mdreview/` beside the file. Never edit or delete that folder.

## How to ask well

- One question for each thing you show, each with its own command. "Pick the icon, and is the flow right?" about one board gets half an
  answer. Two questions at the same moment are two files in one message, numbered.
- Say what their answer is used for. They judge an icon differently when the store pictures are made from it.
- Recommend one, with the reason, and show the others.
- Give options that differ in the idea. Two that differ only in colour are one option.
- When nothing is worth recommending yet, say so and say what is missing, instead of asking.
