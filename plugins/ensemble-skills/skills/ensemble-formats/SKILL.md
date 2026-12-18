---
name: ensemble-formats
description: Decide how work is shown to the person in Ensemble, the desktop app this chat runs in, and build the view when none fits. Covers choosing between the app's own views, a board (canvas) with real files on it and a new format of your own; writing a board; showing files and asking for an answer with the ensemble command; and making a format (format.json, page.html, guide.md). Use when you're about to show somebody screens, pictures, a film, a document, a flow, options to choose from or a set of files; when asked for a board, canvas, gallery, storyboard, preview, editor or visualisation inside Ensemble; when designing a new workflow's steps for the person; and before you write any page whose only job is to show your files.
---

# Showing work in Ensemble

You write ordinary files with your own tools. Ensemble shows them beside the chat and shows them again when they change. What the person
clicks, picks or comments on reaches you as a message that names the file and the place in it. Your part is to decide what they
should see and when, and to leave files that can be seen that way.

## 1. Start from the person

Answer these before you choose how to show anything. A few words each are enough.

- **What do they decide?** Approve it, pick one of several, change a part, put things in order. If the answer is "nothing", don't
  stop them: go on working.
- **What must they see to decide it?** The thing itself, at the size and in the state they'll judge it. If they judge something that happens
  in time (a cut, the pace, a movement, a sound), stills can't show it: render a short film of it, or let them use the page.
- **Next to what?** Alone, beside others of its kind, or between what comes before it and after it.
- **At which moment?** Before the expensive step, and where it's a matter of their taste. Anything you can look up or cheaply redo,
  decide yourself. Questions that come up at the same moment go into one stop, numbered, the one the others depend on first.

Example, "design me an app for repair evenings":

| Moment | They decide | They must see | So |
|---|---|---|---|
| after the screens, before anything is made from them | are the flow and the look right? | every screen at phone size, in the order they're used | a board with the five screens, arrows between them |
| icon | which of four | the four pictures, large | the folder of pictures; they pick |
| the app itself | does it work? | the running app | the browser |
| backend, tests, clean-up | nothing | | you don't stop them |

## 2. Take the first of these that fits

**a. One of the app's views shows it.** It works at once, the person knows it, and comments, picking and showing a place are already there.
The type has to fit what they decide, so if the file you have isn't it, first make the one that is (a film from stills, a `.png` from an
`.svg`).

| They need to | Give them | View |
|---|---|---|
| read and comment on text | `.md`, `.mdx`, `.txt` | Docs |
| pick, reject or compare pictures | a folder of `.png`, `.jpg`, `.gif`, `.webp`, `.svg`, `.bmp`, `.ico`, `.tif`, `.psd` | Images |
| watch, and point at a moment | `.mp4`, `.mov`, `.webm`, `.mkv`, `.avi` | Video |
| listen, and point at a moment | `.mp3`, `.wav`, `.m4a`, `.aac`, `.flac`, `.ogg`, `.opus` | Sound |
| see how things lie, follow or belong together | `.excalidraw` | Canvas |
| use a page or an app | `.html`, `http://localhost:…` | the in-app browser |
| look through rows of data | `.csv`, `.tsv` | Table |

No view opens an `.svg` by itself yet.

**b. Views combined.** A board with your files on it, or a workflow whose steps each show one file. This is data and no code, so any
agent can change it later. Read [references/boards.md](references/boards.md).

**c. A new format:** a small page you write that draws one kind of file. It's code that somebody has to keep working, so first finish this
sentence: *"With the app's views, and with a board of these files, they still can't ___."* Then read [references/new-format.md](references/new-format.md).

- Good: "…see at which second the music covers the voice, and point at it." Sound shows one file, not two against each other, so write a format
  for `*.mix.json`.
- Poor: "…see the app's screens in a nice gallery." A board shows them, and there each one can be opened, moved and commented on.
- Poor: "…get a page with screenshots of everything I made." Those are copies. They're out of date after the next edit, and a comment
  on one points at a picture instead of the file you would change.

**Ask before you make one.** A format is offered, never made unasked. When the work in this chat meets a kind of file that no view shows
and the person has to judge or point at its parts (the sentence above has a real ending), ask them on a card, once, as you end a reply:

```
ensemble offer format --why "Blender scenes (.blend)"      the card asks "Make a view for this kind of file?" with your line under it
```

Their answer comes back as their message. "Yes, make a view for this kind of file." means: read
[references/new-format.md](references/new-format.md) and make it. "Not now." means: show the file the best way there is (a, b) and
don't ask again in this chat. The person can also ask for a format themselves at any time; then you make it without a card.

## 3. When the canvas is the base

Use a board when **position says something**: an order, a flow, what belongs together, before and after, true sizes side by side. Arrows and
distance then tell what a list of files can't.

Don't use one

- to choose one of several pictures by themselves: Images shows them large, and the answer comes back as picks and rejects. When the choice
  depends on what stands next to it (a place after its title), it's a board, and you ask with `ensemble review` on the board;
- for reading: Docs;
- for one thing that is judged alone: open that file;
- for more than about thirty files, or rows of data: at the size where all of it fits, nothing can be judged. Split it by the decision.

A board is also the base for mixed things that belong to one job, such as a brief, five screens and an icon. Give each kind its own area with
a heading.

## 4. Rules that always hold

1. **Show the real file, never a copy or a screenshot of it.** One edit then shows everywhere, and a click names the file you will edit. A
   film or a picture that is made from your files is a result and not a copy; make it again when they change.
2. **A variation is a second file,** made on purpose and named for what is different (`today-calm.html`, not `today2.html`). Both can then
   be seen side by side, and "the calm one" means one file.
3. **One thing the person can point at, one file;** the parts inside it have ids that say what they are (`id="book"`). "Make this bigger"
   then reaches you as `tables.html#book`. Five screens in one HTML file make every comment a comment on "the page".
4. **One live thing at a time.** Things on a board are still pictures, and one is opened to use it. Several things moving at once can't be
   judged, and each costs the person's machine.
5. **Content stays in a type agents already know** (HTML, Markdown, CSV, JSON, pictures). The next agent can change it without reading how
   your view works, and the person can use it elsewhere.
6. **Read the guide before you change a format's file.** For a type that opens in a format, `guide.md` in the format's folder says how it's
   written and what its places mean. `ensemble format list` names the types and the folders.
7. **Look at it yourself first,** rendered and not as code: nothing cut off, nothing overlapping, text readable, light and dark. The person
   checks whether it's right, not whether it's broken. If you can't tell two options apart, don't show them yet: say what is missing.
8. **Don't explain the view inside the view.** Names on things, yes. What to look at goes in one line with it (`--note`, `--why`).

## 5. Show it and ask

```
ensemble present design.excalidraw --note "The booking flow is new"                  show it and go on working
ensemble review icons/ --wait --why "Pick the app icon; the store pictures use it"   show it and wait for the answer
```

Places in a file, what an answer looks like and how to deal with comments: [references/showing.md](references/showing.md).

## 6. What this version can do

Ensemble is growing. For commands, `ensemble --help` is the truth: if one isn't there, the app is older than this page, so use what is.

| | |
|---|---|
| The views, `present`, `review`, `comments`, workflow steps | there |
| Files on a board | a box shows the file itself when this version can draw its type, else only its name; a double-click opens it either way. Pictures, films, documents, other boards and HTML, and on Windows the files of a format (decks, PDFs, sounds, tables), at the place in their link. Write every box the same way. If the person sees only names where they have to judge, show them those files with `ensemble present` |
| A format's page | on Windows first; elsewhere the tab says that it can't. What a page may ask of the app depends on the version, and the app's first answer to it says what is there ([references/new-format.md](references/new-format.md)) |
| `ensemble format new`, `check`, `list` | there |
| `"show": "live"` on a board | not there yet: the file keeps it, and it's drawn as a still |
| Rows and grids that arrange themselves | not there yet: work out the positions yourself |
