---
name: ensemble-condense-agent
description: Keep the work of this chat as an agent in Ensemble, so the person can start a chat from it later and nobody teaches the job or looks things up again. Read the chat's own record (`ensemble show . --work --json`), write the agent's instructions from what worked, bundle the guides and scripts it needs, and save it with the agent commands (`ensemble agent new`, `agent check`, `agent show`). Use when the person says "keep this as an agent", "make an agent out of this", "I want to start from this next time", when they answer yes to the card "Condense this chat into an agent?", and when the chat's menu put "Condense into an agent" on the message box. To keep the chat as a workflow of steps instead, read the sibling skill `ensemble-condense-workflow`.
---

# Keeping this chat as an agent

An agent is a file of instructions, with the skills and command-line tools it bundles. A chat started from it later knows nothing of this
chat: what the agent needs is in its folder, or it is lost. You write the agent; the person fills in no form.

Its sibling, `ensemble-condense-workflow`, keeps the same chat as a workflow instead. Both start from the same record. An agent fits one
kind of job that needs know-how; a workflow fits work that goes through stages and stops for the person. Ask in one line when the person
hasn't said which and it isn't clear.

## 1. Read what this chat did

```
ensemble show . --work --json          what this chat did, from the app's own record (another chat: its name or id instead of .). It writes nothing
```

It also holds what has left your context: `asked` (every message the person wrote: the first is the job, each later one a correction or
an answer), `did` (what was done, in order), `tools` and `commands` (each tool with its connector, each program, how often it failed),
and `files` and `left` (what was written and what is on disk now). The instructions and the bundle are gathered from these.

## 2. Make it

1. **Write its instructions** for an agent that has never seen this chat. They say, in this order: what the job is and when it is done;
   what to do first; the steps that worked, with the exact commands and settings that worked; what it leaves and where; what it checks
   before it says it is done; what it never does, with the reason, one line for each wrong turn this chat took and corrected. Write how
   to do this kind of work, not what happened here: no "we", no dates, nothing that is only about this one job. A list of what this chat
   did fails. A guide someone could follow on another job of the same kind passes.
2. **Gather what it brings.** For each guide the work needs again, a skill: a folder with a `SKILL.md` that starts with `name:` and
   `description:` (one line: when to read it) between two `---` lines. For each script or program the work needs again, the file. Don't
   copy Ensemble's own skills or tools installed on the computer: name the tools in the instructions, plugins by id with `--plugins`.
   A chat started from an agent is told nothing about the person's library or Ensemble's own skills unless the agent's front matter
   names them, and words in its instructions don't count: `--library` when the work uses the person's brands, characters, products,
   voices or media; `--skills` with each skill this work used, of `ensemble-formats` (showing pictures, screens, films, options or a
   board), `ensemble-connectors` (making a connector to a service's API) and `ensemble-workflows` (writing workflows or agents).
   Keep it small, because of what each part costs: the instructions are read whole at the start of every chat from this agent; a
   bundled skill costs one line until the work needs it; each of the library and Ensemble's skills costs a paragraph in every turn.
3. **Say it back** in a few lines (its name, what it does, what it brings) and ask what to change. Wait for the person's yes.
4. **Save it**, with the instructions on stdin:

   ```
   ensemble agent new ID --name "Name" --description "What it does, in a line" --instructions - --skill path/to/skill-folder --tool path/to/script
   ```

   Add `--provider P`, `--model M`, `--effort E`, `--plugins a,b`, `--library` or `--skills ensemble-formats,ensemble-workflows` when
   the job needs them. It copies the skills into `~/.ensemble/agents/ID/skills/` and the tools into `~/.ensemble/agents/ID/bin/`, and
   writes nowhere else. In the instructions, name a bundled tool as `bin/NAME` and a bundled skill by its name: the chat is told where
   the folder is. `--skill` copies a folder in; `--skills` names Ensemble's own skills, which stay where they are.
5. **Check it.** `ensemble agent check ID` until it says nothing to fix. Then `ensemble agent show ID --json` and read `told`: that is
   everything a chat started from it gets. Read it as an agent that has only that, and fix the files in the agent's folder until nothing
   it needs is missing and nothing is there that it doesn't need.
6. **Tell the person** its name, what it brings, and how to start from it: `ensemble agent run ID "what to do"`, or its card on the
   Agents tab of the Workflows page. To change it later: edit the files in its folder, then check again.

**Done when** `ensemble agent check ID` has nothing to fix, every correction in `asked` is a line of its instructions or named to the
person as left out, and the person agreed to what it is.

## 3. Never

- Put a key, a password or the person's private files into an agent's folder.
- Write over an agent they have: take another id, or ask.
- Save one they didn't ask for or say yes to. To offer one, run `ensemble offer agent --why "one line"` once, as you end a reply: the
  person answers on a card, and a yes comes back to you as their message ("Yes, condense this chat into an agent.").
