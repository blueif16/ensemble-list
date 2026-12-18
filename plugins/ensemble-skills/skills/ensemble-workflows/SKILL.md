---
name: ensemble-workflows
description: Make and change workflows in Ensemble, the desktop app this chat runs in. A workflow is how one kind of work gets done again, step by step - which agent does each step, what each step takes and leaves, what it must pass, where the person approves, chooses or answers, and where their notes send the work back. One way to write it - `ensemble workflow new`, `add-step`, `set-step`, `move-step`, `remove-step`, `check`. Covers composing one from what the person asks for, giving a step to an agent, the person's checkpoints and loops, finding the plugins a step needs, changing the steps of a project's copy of a template while it is worked through, without losing what the person approved or changing the template, and offering to condense a chat whose job is done. Use whenever the person asks for a new workflow, a template, a pipeline or a process, asks to change one ("add a step", "let me approve X first", "have a different agent do Y", "skip Z"), and when `ensemble workflow check` reports problems. To condense a job this chat did into a workflow, read the skill `ensemble-condense-workflow` (it writes with this skill's commands); to keep it as an agent, `ensemble-condense-agent`.
---

# Making and changing workflows

Two things, and these two words for them, always:

- **The template** is a saved workflow: a folder with `workflow.json` (its steps) and `workflow/` (a page for each step, its guide).
- **The copy** is what one project works through. Starting a template in a project's folder (`ensemble workflow start`, or Run) writes
  a copy there: `progress.json` holds the same steps with where each one is, and `workflow/` the same pages.

The template stays a template and the copy stays a copy. Change the copy as the work needs: the template doesn't change with it. Only
when the person says yes, asked once at the end of the work, does the copy go back into its template (section 5). Ensemble draws both
from those files and draws them again when they change.

**You write steps with commands, never by editing those files.** The commands keep the fields in one form, write a copy under its lock
(so nothing the person approved is lost), and check the result each time. Nobody clicks a step together either: the person tells you
what they want, you write it.

## 1. One way to make a workflow, two places it starts

There is one way: find out the steps, say them back, write them with section 4's commands, check. Only where you start differs.

| | From a demand | From experience |
|---|---|---|
| It starts | in a new chat (New workflow on the Workflows page), or with "make me a workflow for …" | in the chat that did the job: "keep this as a workflow", "condense what we did" |
| You start from | nothing: you find the work out (section 2) | this chat's own record: the skill `ensemble-condense-workflow` (section 3) |
| You write it with | section 4's commands | the same commands |

Either way, before you write: say the steps back in a few lines, each with who does it and what it leaves, and wait for the person's
yes. Both end the same: a workflow that `ensemble workflow check` has nothing to say about, named to the person in a line or two.

## 2. From a demand

Gather these before you write a step. Look up what can be looked up; a thin workflow comes from skipping this.

1. **What is made:** the thing on disk at the end, and what the person would call good. It becomes the workflow's `--about` and the last
   step's `--output` and `--check` lines.
2. **The stages of the work:** how this kind of work is really done, from the person's words, the files in this folder, earlier jobs
   (`ensemble plugins memory --json`) and the web. For each stage: what it starts from, what it leaves, what goes wrong in it.
3. **Who does each stage:** `ensemble agent list`. Take an agent that is there before you make one (section 6).
4. **What a stage needs that an agent can't do alone:** `ensemble plugins find "the need in plain words" --json` (section 7).
5. **Where the person comes in:** section 8's rules.

**Ask the person only** what you can't look up and what is expensive to guess wrong: what the finished thing is, when their words leave
it open; which of two really different ways to go; where they want to decide. Ask it all in one message, each question with the answer
you would take. Everything else, decide, and say what you assumed when you show the result.

Then write it (section 4), check it (section 5), and offer to start it: `ensemble workflow run ID "first words"`.

## 3. From experience: a job this chat did

Read the skill `ensemble-condense-workflow` first. It reads this chat's own record (`ensemble show . --work --json`), turns what worked
into steps, and writes them with section 4's commands. To keep the chat as an agent instead, read `ensemble-condense-agent`.

## 4. Writing it

```
ensemble workflow new "NAME" --about "One line on what it makes"       your own workflow with no steps yet; prints its file
                      [--in FOLDER]                                    in a folder you name (a repository) instead: FOLDER/ID/
ensemble workflow add-step ID --label "Label" [fields] [--after STEP | --before STEP | --first]
ensemble workflow set-step ID [fields] [--clear FIELD]                 change a step; a list you give replaces the list
ensemble workflow move-step ID --before STEP | --after STEP | --first | --last
ensemble workflow remove-step ID
ensemble workflow check [WORKFLOW]                                     what is wrong, a line each, with the fix
ensemble workflow show [WORKFLOW]                                      read it back: who does what, in and out, the stops
```

Each of the four step commands works on the copy in the project this folder is in, else on the template (`workflow.json`) here; `--in
WORKFLOW` names a template (its id from `ensemble workflow list`, or its folder, also one outside the person's own) or another project's
folder. Each prints what it did and what `check` now says; `--json` gives the same as one
object (`copy`, `did`, `step`, `status`, `steps`, `says`, `problems`, `findings`); `copy` is true when it changed a copy.

| Field | What it says |
|---|---|
| `ID` | the step's own short name: lower-case letters, digits and `-`. A copy names the step with it, so it never changes |
| `--label TEXT` | what the person sees on the step, about 24 characters at most |
| `--guide TEXT` or `--guide -` | the step's page, whole (`-` reads it from stdin). A line on what the step is for, the actions in order with their commands, how it ends (`ensemble step ID done`, or `ensemble step ID waiting --show …` and the end of your turn), then `**Leaves:**` |
| `--by AGENT` | who does it: an agent's id, or `person` when the person does all of it. Left out: the chat's own agent |
| `--input PATH` (repeat) | what it starts from: a path in the project (a folder ends with `/`; `*` stands for any part of a name). A step before it leaves it, or the person brings it |
| `--output PATH` (repeat) | what it leaves on disk, written the same way |
| `--check LINE` (repeat) | what must hold before it is done: one plain line someone could check by looking or by running something |
| `--plugins ID,ID` | the plugins it uses (section 7) |
| `--ask approve\|choose\|answer\|review` | how it ends with the person. Left out: the work goes on without them. `--questions N` with `answer` |
| `--view VIEW` | how what it shows is opened: `storyboard`, `images`, `video`, `document`, `canvas`, `browser`, or a format's id (`ensemble format list`). What the video view reads beside a file and what a comment in it looks like when it reaches you: `views/video.md` |
| `--back STEP` (repeat) | the earlier step the person's notes send the work back to; with several, the guide says which note goes where. Left out: this step is done again |
| `--optional`, `--beside` | it may be skipped; it runs side by side with the step before it |

`set-step ID --clear FIELD` takes a field away (`by`, `input`, `output`, `checks`, `ask`, `questions`, `view`, `back`, `optional`,
`beside`, `plugins`, `guide`). No command sets a step's `status`: `ensemble step ID doing|waiting|done|skipped` does, in a copy.

### Example: three steps, one stop for the person, a loop back

```
ensemble workflow new "NAME" --about "What it makes, in a line"
ensemble workflow add-step draft --label "Draft" --by AGENT --output draft.md --check "Every section of the brief is covered" --guide - < draft-page.md
ensemble workflow add-step look --label "Look" --input draft.md --ask approve --view document --back draft --guide "Show the draft: \`ensemble step look waiting --show draft.md\`, then end your turn. **Leaves:** the approved draft."
ensemble workflow add-step deliver --label "Deliver" --input draft.md --output "out/*" --guide - < deliver-page.md
ensemble workflow check ID
```

A good workflow says for every step who does it, what it leaves and how anyone knows it is done. A workflow that only lists labels in
order is not finished.

### `sources`: the online libraries a workflow brings

A library of ready-made items (motion components for a film, actions for Blender) stays online: nothing of it is in the workflow's folder
or in the app. Name each library the steps take items from, so that whoever gets the workflow gets its libraries with one command.
No command writes this field yet: it is the one you write in `workflow.json` itself, at its top beside `steps`.

```json
"sources": [
  "https://library.example",
  { "id": "motion", "index": "https://library.example/r/registry.json", "department": "video",
    "licence": "MIT", "licence_from": "https://github.com/example/library" }
]
```

- **An entry** is the library's https link in quotes (its site, or the address of its list of items), or an object with at least `index`.
  Write the object when you know its licence or where its previews load from. The file of a source the person already has is such an
  object: `file` in `ensemble library source list --json`.
- **The licence** is what lets an item come into a project: from a source without `licence`, items can be looked at and none can be
  brought. Take its name and `licence_from` from the library's own licence page. If you haven't read that page, leave both out and tell
  the person which library still needs its licence; never write one from memory.
- **Naming a source adds nothing by itself.** When `ensemble workflow check ID` passes, run `ensemble library source add --workflow ID`.
  When all are added it prints one line for each source with how many items it has. A sentence that an address can't be reached or
  isn't a list of items means it stopped at that source: fix that entry and run it again (a source added before is replaced, never
  doubled) until every source has its line.
- **In a step's guide,** an item is found with `ensemble library source items SOURCE --find "WORDS"` and brought with
  `ensemble library source bring SOURCE/NAME`, run in the project's folder. Its files are then plain files in the project, and where
  they came from and their licence are in `.ensemble/library/brought.json`. A paid item is refused with the library's own words: tell
  the person, and pick a free one or wait for them.

## 5. Check it, and change it later

Before you tell the person it is ready, every line here holds:

- `ensemble workflow check ID` exits 0, and you have read its notes and fixed those that are right. It also asks every machine
  Ensemble knows for the programs the steps name, a line per machine: a program missing here but on another machine is a note (that
  step can run there), and a problem only when no machine has it. Run it when you need to know the workflow can run (before you say
  it is ready, and when the person asks), not after every edit: each edit command already prints the file's own check.
- Every step has a label, a guide, and an `--output` (or an `--ask`, for a step that only stops for the person).
- Every `--by` is an id from `ensemble agent list`; every `--plugins` id came from `ensemble plugins find` or `memory`.
- Every `--input` is left by a step before it, or the person brings it.
- The person comes in where section 8 says, and nowhere else.
- `ensemble workflow show ID` reads as the work really goes.

**Changing one** is the same commands: add, set, move, remove, check. Tell the person in a line or two what changed.

**A copy** is changed the same way, from its project's folder, also while its steps are being worked through:

| The step is | What your edit does | What you do |
|---|---|---|
| ahead (`todo`) | it is changed, moved or removed | nothing more |
| being done (`doing`) | changed in place; it stays `doing` | read its guide again before you go on |
| waiting for the person | changed in place; what it showed them stays | if the change makes what they look at wrong, show it again |
| finished (`done`, `skipped`) | changed in place; it stays finished, with what the person answered | it is never done again by itself: ask the person first, then `ensemble step ID doing` |

A new step in a copy is `todo`. **Removing a step is never refused**, in a template or a copy, also a step that has run or is being
done: when the person wants a step gone, run `ensemble workflow remove-step ID` (to leave it in but not do it, `ensemble step ID
skipped` is the other way; use it only when that is what they asked for). A removed step's rounds and the person's answers there go
with it; the files it left stay. The command mends the rest so it stands, and says each change in `says`: a step that started from what
only the removed one made starts from what the removed one started from (in a copy where it had run: keeps the file it left, named in
the copy's `input`), and a `--back` to it is taken out. Read those lines; when a mended step should start from something else or send
notes elsewhere, fix it with `set-step`, then tell the person in a line what changed besides the removal.
The command's `says` lines tell you which of these applied. An edit in a copy changes that copy only, never its template. When the work
is done and the copy was changed, ask the person once, in one question that names the changes: keep them in the template for next time?
On their yes, run `ensemble workflow save --to-template` in the project's folder: it writes the copy's steps and pages into the template
it was started from. On a no, leave the template as it is. When the template is built in, it can't change: offer `ensemble workflow save
"NAME"`, a new template of their own made from the copy. Never change a template while its copy is being worked through, unless the
person asked for that change in the template itself (then `--in TEMPLATE`).

## 6. Agents to build with

```
ensemble agent list                       the agents there are: built in and the person's own, what each is for, where it runs
ensemble agent show ID                    one agent: its file, where it runs, and its instructions
ensemble agent new ID --name "Name" --description "What it does, and which steps should have it" [--provider codex] [--model M]
                      [--skill FOLDER]... [--tool FILE]...    with a skill or a tool it is a folder, and they are copied into it
ensemble agent check ID                   what is wrong in its file, and in the skills and tools it bundles
ensemble agent run ID "what to do"        a new chat that is this agent, with what it bundles
ensemble agent brief --step ID            in a project: the whole task for the agent of that step
```

**Who does each step: decide it while you compose, from the agents there are.** For every step, read `ensemble agent list` (the
person's own and the built-in ones) and the workflow's own agents in its `workflow/agents/`, and pick by what each says it is for:

1. An agent there fits the step's work: give it the step (`--by ID`).
2. None fits: leave `--by` out, and the agent of the chat that runs the workflow does the step by its guide.
3. Make a new agent only when no agent does the work, a guide alone wouldn't carry it, and the work will come back in other workflows.
   Give it an id no agent has yet: when a workflow's own agent and one of the person's share an id, which one a run uses is not
   settled.

Say who does each step when you say the steps back, so the person can change it.

Making one: its file is Markdown, as Claude Code's subagents are: `name`, `description`, and where it runs (`provider`: `claude`,
`codex` or `antigravity`, and `model`), and what a chat started from it is told about (`library: true`, and `skills:` with the ids of
Ensemble's own skills it uses) between two `---` lines, then its instructions. `agent new` makes the file in `~/.ensemble/agents/`; write
the instructions into it, then `ensemble agent check ID`. Good instructions say how it works in any step it is
given (the step's own guide comes first), what it leaves and where, what it checks before it says it is done, and what it never does. A
person's own agent with a built-in one's id stands in for that one.

**When a project reaches a step with an agent,** the chat's agent hands the step over and keeps the steps itself:

```
ensemble step ID doing
ensemble agent brief --step ID | ensemble delegate - --provider PROVIDER --title "The step's label"
```

Use the agent's `provider` and `model` (`ensemble agent show ID`). When the step needs much of what was said in this chat, or the agent runs
on your own provider and model and the step is short, do it yourself by its brief instead. Either way the agent's instructions and the
step's guide decide how.

**Who marks a step.** The chat's agent runs `ensemble step ID doing`, `done` and `skipped`, whoever does the work. The stop for the
person (`ensemble step ID waiting --show …`) may be run by either: the agent the step was handed to may stop itself when its work is
ready to look at (its brief says so), or it ends without stopping and you run the guide's stop line when its result reaches you. So when
you hand a step over: `ensemble step ID doing` before; the step's agent does the guide's actions, leaves the output, and either stops for
the person itself or says what it made; then you run `ensemble step ID done`, or the stop line if it didn't stop. Write guides so that
this holds: `doing` stands first, the stop or `done` last, never a status line between two actions of the work.

**The person's answer always reaches the chat's agent** (you), wherever the stop was run, because they answer in the project's chat.
`ensemble step ID` then prints `stopped by the agent of chat: CHAT` when an agent stopped there. When that chat is not yours (your
`$ENSEMBLE_THREAD`), the agent there waits for the answer: pass it on with `ensemble ask "their answer, word for word, with the places
they pointed at" --thread CHAT`, and end your turn; don't do that step's work yourself. When its result reaches you after the answer,
run `ensemble step ID done` if they approved, as for any step.

### Keeping this chat as an agent

When the person wants the work of this chat kept as an agent to start chats from ("keep this as an agent", "make an agent out of this",
"I want to start from this next time"), read the skill `ensemble-condense-agent`: it writes the agent with the commands above.

## 7. Plugins a step needs

When a step needs something the agents can't do by themselves (music, voices, image or video models, a design tool, a service), find the
plugin while you write the step, and offer it to the person:

```
ensemble plugins memory --json                                   what was used before, where, how it went: known pieces first
ensemble plugins find "the need in plain words" --json           what fits the need, best first, with `state`, `used`, `good`
ensemble plugins offer ID --why "What it does in this step" --workflow WORKFLOW --step STEP
```

Pick by `state` (`working`, `needs_key`, or `not_working` with its `reason`), `used`, `good` and what it says it does. When the best one
isn't `working`, `offer` puts a card in the chat; the person's click connects it, or hands what doesn't work to an agent in a new chat.
Never add it yourself. Name it on the step (`--plugins`), and in the agent's `plugins` when every step
of that agent needs it. After a step used one: `ensemble plugins used ID --workflow WORKFLOW --step STEP`; when the person says how it went:
`ensemble plugins feedback ID good|bad --note "their words"`. If `ensemble plugins` isn't there (an older app), `ensemble tools` lists the
store and `ensemble tools add ID` adds one.

## 8. Where the person comes in

A stop costs the person's attention, so each one is designed:

1. Stop where a wrong guess is expensive to undo, or where it is a matter of their taste. What you can look up or cheaply redo, decide.
2. Stop between steps, never in the middle of one, and gather questions that come up together into one stop.
3. Stop before the expensive step, not after it.
4. Each stop shows the thing itself (`--view`, `ensemble step ID waiting --show`), at the size and in the state they judge it. Give
   `--show` again for each more file the stop is about: the first is what the step shows, and every one is part of what the person
   approves, so show beside it only what they are to approve, never a file you only want them to have seen.
5. The stop's guide ends with `ensemble step ID waiting --show <file or folder> --look "One line on what to look at"` (the line
   the person reads on the stop: at most 80 characters, no file names), the end of your turn, and where their notes are read (below).

When the person judges something one step makes but another step should hold the stop, make a step of its own for it. When they said they
don't want to be asked, keep the stops few and say in the guide what to decide alone. Only the person approves a step: you never run
`ensemble approve` for them, and no edit can.

### Where the person's notes come back

A stop is only half designed until its guide says where the notes are read. The person answers in three ways, and each reaches the
chat's agent by its own road:

| How the person said it | How it reaches the chat's agent | What to run |
|---|---|---|
| A note on the waiting step (its card, or pinned on what the step shows) | one message in the chat when they send: each note's words and, where they pointed, the second or the place (`film-v002.mp4#xywh=percent:40,62`, `notes.md#L12`) | nothing: it is in the message |
| A comment on a file, at any time | with their next message, each with its id (`t3`); it stays on the file as a thread until they resolve it | `ensemble comments FILE` |
| Their answer to a review you asked for | the command's output; exit 0 approved, 1 changes or a comment, 4 no answer yet (it then comes as a message) | `ensemble review FILE --wait --why "what to check, and why now"` |

`ensemble comments FILE` prints the threads still open (`--all`: the resolved ones too; `--format md`: as Markdown). Each has its `id`,
its `place` (an address `ensemble present` takes, so you can show the same spot again), the `quote` it is about, `anchor` (`exact`,
`outdated` when what it was on has changed, `orphan` when that is gone), and `messages` (who said what, when). What `place` and `quote`
are depends on the file:

<!-- CND1 (user, 2026-12-18, Q47: "You can't just assume we have it or say it. We will update it when we actually have the things
working"): a row here names only a view that has been opened in the app and had a note read back from it; a view that only compiled
waits outside the table. Waiting: the Blender view (`.blend`; in main since 2026-12-18, never opened in the app; its row, with BL2's turning, is in git,
commit bcb491dd). -->
| The step shows | `view` | Read the notes on it | A note's `place`, and what else it holds |
|---|---|---|---|
| Markdown (`.md`) | `document` | `ensemble comments STORYBOARD.md` | the lines, `STORYBOARD.md#L7-L9`; `quote` is the text they selected, `now` what stands there today when it changed |
| A canvas (`.excalidraw`) | `canvas` | `ensemble comments flow.excalidraw` | the elements by their ids in the file, `flow.excalidraw#a1,b2`; `quote` is the elements' words |
| An image, or a folder of images | `images`, `storyboard` | `ensemble comments boards/stills/` | the part of the picture, `hero.png#xywh=percent:10,10,50,50`. Which pictures they picked or rejected comes only in `ensemble review`'s answer |
| A video | `video` | `ensemble comments film.mp4` | the moment, `film.mp4#t=12.5`, or the span, `#t=12,14`, with `&xywh=` when they pinned a part of the frame |
| A page (`.html`) | `browser` | `ensemble comments page.html` | the element by its id, `page.html#save`, or by a CSS selector when it has none; `quote` is the element's words |
| A file a format opens (`ensemble format list`) | the format's id | `ensemble review FILE --wait --why "…"` | approved or changes, and their words |

In the guide of every step with `ask`, after the `ensemble step ID waiting` line, write:

1. Where the notes are read: "their message", and one `ensemble comments PATH` line for each `output` the person can comment on.
2. What each kind of note changes, and which step does it (the step's `back`, or this step again).
3. After the change, one line per comment: `ensemble comments FILE --addressed t3 --pointer "where the change is"`. Only the person
   resolves a comment. To answer without a change: `ensemble comments FILE --reply t3 --body "TEXT"`.

**Notes for a step another agent does.** The notes reach the chat's agent, and the step's agent sees only its brief.
`ensemble agent brief --step ID` carries the notes the person sent at that step (a line for each round, and an `ensemble comments PATH`
line for each thing they were shown). What they told you about it in the chat, give with `--notes "their words, with their places"`:
`ensemble agent brief --step ID --notes "TEXT" | ensemble delegate - …`. Before you hand the step over again, read what it prints.

Check a guide you wrote: every stop names a command from the tables or "their message"; no stop says only "if they comment".

## 9. When you may suggest it

The person can always ask. You may also offer it yourself, with the option card, when all of this holds:

- **A workflow:** the job the person asked for is done; it is a kind of work that comes back, not a one-off question or fix; and
  getting it right took steps or corrections that a workflow would carry, so next time it needn't be explained again.
- **An agent** (`ensemble-condense-agent`) instead, and only then: the person has asked for many things of one kind in this chat,
  or for one very specific job that took teaching or looking things up, so next time nobody teaches it or searches again.

```
ensemble offer workflow --why "one line on why it is worth keeping"     a card in this chat: "Condense this chat into a workflow?"
ensemble offer agent --why "…"                                          the same for an agent
ensemble offer ask "QUESTION?" --yes "what a yes tells you"            anything else you'd make only on their yes, in your words
ensemble offer ask "Install Blender? The character step needs it." --run "brew install --cask blender"
                                                                        what only they may allow: the app runs it on their yes
```

Run it as you end your reply, and say nothing more about it: the card asks. The person's answer comes back as their message: "Yes,
condense this chat into a workflow." (then read `ensemble-condense-workflow` and do it; for an agent, `ensemble-condense-agent`) or
"Not now." (then go on; don't offer it again in this chat). A second `offer` of the same kind in a chat gives the card that is there,
with how it was answered. When it is refused because the person "turned these cards off", don't ask in words either. Never make a
workflow or an agent they didn't say yes to.

With `--run`, the card shows the command word for word, and the person's yes runs it as them, in this chat's folder, with no
administrator rights (`sudo` fails). Their message then says the command, its exit code and its last lines: go on from there, or,
when it failed, say why and ask again with a command that can work. Use it for what only the person may allow (a program to
install, a purchase, a long or costly run), not for work you may do yourself.

## 10. Never

- Edit `workflow.json` or `progress.json` with your own tools: the step commands write them. The one exception is a workflow's
  `sources` (section 4), which no command writes yet.
- Change a built-in template or agent in place: `ensemble workflow remix ID "NAME"` makes a template of the person's own from it, to
  change, and an agent of the person's own with a built-in one's id stands in for it.
- Give a step a new id once a copy has it: `ensemble step` names it.
- Do a finished step of a copy again because its definition changed: ask the person first.
- Write a copy back into its template without the person's yes.
- Delete one of the person's workflows or agents unless they ask.
- Leave a workflow with problems: every edit prints what `check` says; fix it before you go on.
