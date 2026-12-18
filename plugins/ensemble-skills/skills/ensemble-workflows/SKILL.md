---
name: ensemble-workflows
description: Make and change workflows in Ensemble, the desktop app this chat runs in. A workflow is how one kind of work gets done again, step by step - which agent does each step, what each step takes and leaves, what it must pass, where the person approves, chooses or answers, and where their notes send the work back. Two ways to get one - compose it from what the person asks for, or condense it from a job this chat has just done (`ensemble workflow condense`) - and one way to write it - `ensemble workflow new`, `add-step`, `set-step`, `move-step`, `remove-step`, `check`. Covers both ways, giving a step to an agent, the person's checkpoints and loops, finding the plugins a step needs, and changing the steps of a run in progress without losing what the person approved. Use whenever the person asks for a new workflow, a template, a pipeline or a process, asks to keep, save or condense what was just done as a workflow, asks to change one ("add a step", "let me approve X first", "have a different agent do Y", "skip Z"), and when `ensemble workflow check` reports problems. Also covers keeping the work of a chat as an agent to start chats from ("keep this as an agent", "make an agent out of this session", "I want to start from this next time").
---

# Making and changing workflows

A workflow is a folder: `workflow.json` holds its steps, and `workflow/` holds a page for each step (its guide). A **run** (a project) is
one go through a workflow in a folder of its own: it began as a copy, and its `progress.json` holds the same steps with where each one is.
Ensemble draws both from those files and draws them again when they change.

**You write steps with commands, never by editing those files.** The commands keep the fields in one form, write a run under its lock
(so nothing the person approved is lost), and check the result each time. Nobody clicks a step together either: the person tells you
what they want, you write it.

## 1. One way to make a workflow, two places it starts

There is one way: find out the steps, say them back, write them with section 4's commands, check. Only where you start differs.

| | From a demand | From experience |
|---|---|---|
| It starts | in a new chat (New workflow on the Workflows page), or with "make me a workflow for …" | in the chat that did the job: "keep this as a workflow", "condense what we did" |
| You start from | nothing: you find the work out (section 2) | this chat's own record (section 3) |
| You write it with | section 4's commands | the same commands |

Either way, before you write: say the steps back in a few lines, each with who does it and what it leaves, and wait for the person's
yes. Both end the same: a workflow that `ensemble workflow check` has nothing to say about, named to the person in a line or two.

## 2. From a demand

Gather these before you write a step. Look up what can be looked up; a thin workflow comes from skipping this.

1. **What is made:** the thing on disk at the end, and what the person would call good. It becomes the workflow's `--about` and the last
   step's `--output` and `--check` lines.
2. **The stages of the work:** how this kind of work is really done, from the person's words, the files in this folder, earlier runs
   (`ensemble plugins memory --json`) and the web. For each stage: what it starts from, what it leaves, what goes wrong in it.
3. **Who does each stage:** `ensemble agent list`. Take an agent that is there before you make one (section 6).
4. **What a stage needs that an agent can't do alone:** `ensemble plugins find "the need in plain words" --json` (section 7).
5. **Where the person comes in:** section 8's rules.

**Ask the person only** what you can't look up and what is expensive to guess wrong: what the finished thing is, when their words leave
it open; which of two really different ways to go; where they want to decide. Ask it all in one message, each question with the answer
you would take. Everything else, decide, and say what you assumed when you show the result.

Then write it (section 4), check it (section 5), and offer to start it: `ensemble workflow run ID "first words"`.

## 3. From experience: a job this chat did

```
ensemble workflow condense --json          what this chat did (another chat: condense CHAT). It writes nothing
```

It answers with the app's own record, which also holds what has left your context:

| Field | What it is | What you make of it |
|---|---|---|
| `asked` | every message the person wrote, in order | the first is the demand: the workflow's `--about`. Each later one is a correction, an answer or an approval |
| `did` | what was done, numbered; `after` is the message it followed | the stages: a new step begins where something was left on disk for the next stage, or where the person was shown something or asked |
| `tools`, `commands` | each tool with its connector (`server`), each program, how often, how often it failed | a step's `--plugins`; lines of a step's guide |
| `files`, `left` | files edited or shown, and what changed in the folder since the chat began | each step's `--output`, and the next step's `--input` |
| `run` | set when this chat already ran a workflow | then don't make a second one: tune that one (section 5) |

Make it a workflow for **the next job of this kind**, not a replay of this one:

1. **One step for each stage,** in the order that worked, not the order things were tried. A dead end is no step; if it cost time, it is
   one line in the guide of the step it belongs to ("X doesn't work here because …").
2. **Every correction lands somewhere,** so the person needn't say it again: a `--check` line on the step it was about, a line in that
   step's guide, or, when they had to look to know, a stop for them there (`--ask`).
3. **Where the person approved or chose in the chat, the workflow stops for them** (`--ask approve|choose`, with `--view`).
4. **Take this job out of it.** No subject, title or name from this job in a label, a guide or a path. Name files by what they are, with
   `*` where a version or a name varies.
5. **Each guide is written from what worked:** the actions in order with the real commands and tools, what it leaves, what to check.

**Ask the person** when the chat did two different jobs and you can't tell which one they mean, or when a correction could be a rule
for every time or only for this job. One message. Then write it (section 4), check it (section 5), and tell them the steps, what you
left out and why.

The same record serves when the person wants this chat kept as an agent instead (section 6): `asked`, `tools`, `commands` and `files` are
what its instructions and its bundle are gathered from.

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

Each of the four step commands works on the run this folder is in, else on the `workflow.json` here; `--in WORKFLOW` names another (its
id from `ensemble workflow list`, or its folder, also one outside the person's own). Each prints what it did and what `check` now says; `--json` gives the same as one
object (`did`, `step`, `status`, `steps`, `says`, `problems`, `findings`).

| Field | What it says |
|---|---|
| `ID` | the step's own short name: lower-case letters, digits and `-`. A run names the step with it, so it never changes |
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
`beside`, `plugins`, `guide`). No command sets a step's `status`: `ensemble step ID doing|waiting|done|skipped` does, in a run.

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

## 5. Check it, and change it later

Before you tell the person it is ready, every line here holds:

- `ensemble workflow check ID` exits 0, and you have read its notes and fixed those that are right.
- Every step has a label, a guide, and an `--output` (or an `--ask`, for a step that only stops for the person).
- Every `--by` is an id from `ensemble agent list`; every `--plugins` id came from `ensemble plugins find` or `memory`.
- Every `--input` is left by a step before it, or the person brings it.
- The person comes in where section 8 says, and nowhere else.
- `ensemble workflow show ID` reads as the work really goes.

**Changing one** is the same commands: add, set, move, remove, check. Tell the person in a line or two what changed.

**A run in progress** is changed the same way, from its folder, also while its steps are being worked through:

| The step is | What your edit does | What you do |
|---|---|---|
| ahead (`todo`) | it is changed, moved or removed | nothing more |
| being done (`doing`) | changed in place; it stays `doing` | read its guide again before you go on |
| waiting for the person | changed in place; what it showed them stays | if the change makes what they look at wrong, show it again |
| finished (`done`, `skipped`) | changed in place; it stays finished, with what the person answered | it is never done again by itself: ask the person first, then `ensemble step ID doing` |

A step that has run can't be removed from its run: `ensemble step ID skipped` leaves it out from here on. A new step in a run is `todo`.
The command's `says` lines tell you which of these applied. An edit in a run changes that run only: to keep it for next time, run the
same command again with `--in WORKFLOW`, or save the run as a new workflow (`ensemble workflow save "NAME"`). Ask the person which, once,
when the run is done.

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

Take an agent that exists before you make one: `list` says what each is for. Make one when no agent does the work the step needs, and the
work will come back in other workflows. Its file is Markdown, as Claude Code's subagents are: `name`, `description`, and where it runs
(`provider`: `claude`, `codex` or `antigravity`, and `model`) between two `---` lines, then its instructions. `agent new` makes the file in
`~/.ensemble/agents/`; write the instructions into it, then `ensemble agent check ID`. Good instructions say how it works in any step it is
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

**Who marks a step: the chat's agent, always.** Every `ensemble step` line in a guide is run by the chat's agent, whoever does the
work, because the person's answer comes back to the chat and not to the agent the step was handed to. So when you hand a step over:
`ensemble step ID doing` before; the step's agent does the guide's other actions, leaves the output, says what it made, and neither
sets a status nor stops for the person; when its result reaches you, you run the guide's last line (`ensemble step ID waiting --show …`
and the end of your turn, or `ensemble step ID done`). Write guides so that this holds: the `ensemble step` lines stand first and last,
never between two actions of the work.

### Setting this chat up as an agent

When the person says the work of this chat is worth doing again ("keep this as an agent", "make an agent out of this", "I want to start
from this next time"), you write the agent. They fill in no form. A chat started from it later knows nothing of this chat: what the agent
needs is in its folder, or it is lost.

1. **Write its instructions** for an agent that has never seen this chat. They say, in this order: what the job is and when it is done;
   what to do first; the steps that worked, with the exact commands and settings that worked; what it leaves and where; what it checks
   before it says it is done; what it never does, with the reason, one line for each wrong turn this chat took and corrected. Write how
   to do this kind of work, not what happened here: no "we", no dates, nothing that is only about this one job. A list of what this chat
   did fails. A guide someone could follow on another job of the same kind passes.
2. **Gather what it brings.** For each guide the work needs again, a skill: a folder with a `SKILL.md` that starts with `name:` and
   `description:` (one line: when to read it) between two `---` lines. For each script or program the work needs again, the file. Leave
   out what every chat has anyway: Ensemble's own skills, and tools installed on the computer (name those in the instructions; plugins
   by id with `--plugins`). Keep it small, because of what each part costs: the instructions are read whole at the start of every chat
   from this agent; a skill costs one line until the work needs it.
3. **Save it**, with the instructions on stdin:

   ```
   ensemble agent new ID --name "Name" --description "What it does, in a line" --instructions - \
     --skill path/to/skill-folder --tool path/to/script [--provider P] [--model M] [--effort E] [--plugins a,b]
   ```

   It copies the skills into `~/.ensemble/agents/ID/skills/` and the tools into `~/.ensemble/agents/ID/bin/`, and writes nowhere else.
   In the instructions, name a bundled tool as `bin/NAME` and a bundled skill by its name: the chat is told where the folder is.
4. **Check it.** `ensemble agent check ID` until it says nothing to fix. Then `ensemble agent show ID --json` and read `told`: that is
   everything a chat started from it gets. Read it as an agent that has only that, and fix the files in the agent's folder until nothing
   it needs is missing and nothing is there that it doesn't need.
5. **Tell the person** its name, what it brings, and how to start from it: `ensemble agent run ID "what to do"`, or its card in
   Ensemble (`ensemble open agent ID`). To change it later: edit the files in its folder, then check again.

Never put a key, a password or the person's private files into an agent's folder. Never write over an agent they have: take another id,
or ask. Never save one they didn't ask for: say that the work looks worth keeping, and let them decide.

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
4. Each stop shows the thing itself (`--view`, `ensemble step ID waiting --show`), at the size and in the state they judge it.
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

| The step shows | `view` | Read the notes on it | A note's `place`, and what else it holds |
|---|---|---|---|
| Markdown (`.md`) | `document` | `ensemble comments STORYBOARD.md` | the lines, `STORYBOARD.md#L7-L9`; `quote` is the text they selected, `now` what stands there today when it changed |
| A canvas (`.excalidraw`) | `canvas` | `ensemble comments flow.excalidraw` | the elements by their ids in the file, `flow.excalidraw#a1,b2`; `quote` is the elements' words |
| An image, or a folder of images | `images`, `storyboard` | `ensemble comments boards/stills/` | the part of the picture, `hero.png#xywh=percent:10,10,50,50`. Which pictures they picked or rejected comes only in `ensemble review`'s answer |
| A video | `video` | `ensemble comments film.mp4` | the moment, `film.mp4#t=12.5`, or the span, `#t=12,14`, with `&xywh=` when they pinned a part of the frame |
| A page (`.html`) | `browser` | `ensemble comments page.html` | the element by its id, `page.html#save`, or by a CSS selector when it has none; `quote` is the element's words |
| A file a format opens (`ensemble format list`) | the format's id | `ensemble review FILE --wait --why "…"` | approved or changes, and their words |
| A Blender file (`.blend`), in a build that has the Blender view | left out | `ensemble comments hero.blend` | `hero.blend#object=Sword&view=Face&frame=24`: the object's name, the view and the frame, with what the file says about the object (kind, parent, collection, materials, action) |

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

The person can always ask. You may also offer it yourself, in one sentence at the end of a reply, when all of this holds:

- **A workflow:** the job the person asked for is done; it is a kind of work that comes back, not a one-off question or fix; and
  getting it right took steps or corrections that a workflow would carry, so next time it needn't be explained again.
- **An agent** (section 6) instead, and only then: the person has asked for many things of one kind in this chat, or for one very
  specific job that took teaching or looking things up, so next time nobody teaches it or searches again.

Offer once in a chat. If they don't take it up, never again there. Never make a workflow or an agent they didn't ask for.

## 10. Never

- Edit `workflow.json` or `progress.json` with your own tools: the step commands write them.
- Change a built-in workflow or agent in place: `ensemble workflow remix ID "NAME"` makes the person's own copy to change, and an agent
  of the person's own with a built-in one's id stands in for it.
- Give a step a new id once a run has it: `ensemble step` names it.
- Do a finished step of a run again because its definition changed: ask the person first.
- Delete one of the person's workflows or agents unless they ask.
- Leave a workflow with problems: every edit prints what `check` says; fix it before you go on.
