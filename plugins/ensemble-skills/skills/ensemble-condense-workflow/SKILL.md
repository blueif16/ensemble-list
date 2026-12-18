---
name: ensemble-condense-workflow
description: Condense a job this chat has done into a workflow in Ensemble, so the same kind of job is done the best way next time without being explained again. Read the chat's own record (`ensemble show . --work --json`), turn what worked into steps, and write them with the workflow commands (`ensemble workflow new`, `add-step`, `check`) that the skill `ensemble-workflows` explains. Use when the person says "keep this as a workflow", "save what we did", "condense this", "make this repeatable", when they answer yes to the card "Condense this chat into a workflow?", and when the chat's menu put "Condense into a workflow" on the message box. To keep the chat as an agent instead, read the sibling skill `ensemble-condense-agent`.
---

# Condensing this chat into a workflow

A workflow made here is the same kind of workflow as one composed from a request: the same commands write it and the same check passes
it. What differs is where the steps come from: this chat already did the job once, so you take the steps from what worked. The commands,
the step's fields and the rules for where the person comes in are in the skill `ensemble-workflows` (its sections 4, 5 and 8). Read
those parts before you write the first step.

Its sibling, `ensemble-condense-agent`, keeps the same chat as an agent instead. Both start from the same record. When the person hasn't
said which they want, a workflow fits work that goes through stages and stops for them; an agent fits one kind of job that needs know-how
more than stages. Ask in one line when it isn't clear.

## 1. Read what this chat did

```
ensemble show . --work --json          what this chat did, from the app's own record (another chat: its name or id instead of .). It writes nothing
```

It also holds what has left your context. Its fields:

| Field | What it is | What you make of it |
|---|---|---|
| `asked` | every message the person wrote, in order | the first is the demand: the workflow's `--about`. Each later one is a correction, an answer or an approval |
| `did` | what was done, numbered; `after` is the message it followed | the stages: a new step begins where something was left on disk for the next stage, or where the person was shown something or asked |
| `tools`, `commands` | each tool with its connector (`server`), each program, how often, how often it failed | a step's `--plugins`; lines of a step's guide |
| `files`, `left` | files edited or shown, and what changed in the folder since the chat began | each step's `--output`, and the next step's `--input` |
| `run` | set when this chat already ran a workflow | then don't make a second one: change that one (`ensemble-workflows`, section 5) |

## 2. Turn it into steps

Make it a workflow for **the next job of this kind**, not a replay of this one:

1. **One step for each stage,** in the order that worked, not the order things were tried. A dead end is no step; if it cost time, it is
   one line in the guide of the step it belongs to ("X doesn't work here because …").
2. **Every correction lands somewhere,** so the person needn't say it again: a `--check` line on the step it was about, a line in that
   step's guide, or, when they had to look to know, a stop for them there (`--ask`).
3. **Where the person approved or chose in the chat, the workflow stops for them** (`--ask approve|choose`, with `--view`).
4. **Who does each step:** the agents that exist first (`ensemble agent list`), as `ensemble-workflows` section 6 says: one that fits
   the step does it; else the workflow's own agent, the chat's, does it; make a new agent only when the work will come back in other
   workflows.
5. **Take this job out of it.** No subject, title or name from this job in a label, a guide or a path. Name files by what they are, with
   `*` where a version or a name varies.
6. **Each guide is written from what worked:** the actions in order with the real commands and tools, what it leaves, what to check.

**Ask the person** only when the chat did two different jobs and you can't tell which one they mean, or when a correction could be a
rule for every time or only for this job. One message, each question with the answer you would take.

## 3. Say it back, write it, check it

1. Say the steps back in a few lines, each with who does it and what it leaves, and wait for the person's yes.
2. Write it with `ensemble workflow new` and `ensemble workflow add-step` (`ensemble-workflows`, section 4), a guide for each step.
3. Run `ensemble workflow check` and fix what it says until it exits 0.
4. Tell the person its name, the steps in a line each, what you left out and why, and that it is under Yours on the Workflows page.

**Done when** all of this holds; check each before you say it is done:

- every message in `asked` after the first is a check, a stop for the person, a line of a guide, or named to the person as left out;
- every file the job was for is some step's `--output`;
- the person agreed to the steps;
- `ensemble workflow check` exits 0.

A workflow whose steps retell this chat ("Make the bee film", "Fix the second cut") fails. One that someone could run on the next job of
the same kind, with the person's corrections built in, passes.

## 4. Never

- Edit `workflow.json` or `progress.json` with your own tools: the step commands write them.
- Copy a key, a password or this job's own content (its names, its texts) into a step.
- Do the job again while you condense it.
- Make a workflow the person didn't ask for or say yes to. To offer one, see `ensemble-workflows` section 9 (`ensemble offer workflow`).
