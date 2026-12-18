# The Ensemble list

This is the list of agents, skills and connectors that come with Ensemble, put where anyone can add them. Ensemble is a desktop app
for doing creative and visual work with coding agents: it runs them and shows you what they make.

The list is a Claude Code plugin marketplace, so it works in two places. Ensemble reads it, and Claude Code can add it like any other
marketplace.

## What's in it

- `ensemble-agents`: the agents that come with Ensemble, one Markdown file each. Each one does a single job in making a film or a page,
  such as writing the brief, drawing the storyboard or checking the result.
- `ensemble-skills`: the skills that come with Ensemble. They tell an agent how to show its work in Ensemble, use connectors and run
  workflows. They call the `ensemble` command, so they're mostly useful inside Ensemble.
- `ensemble-connectors`: connectors, which turn a service's API into tools your agents can call. You give a connector your key, and
  Ensemble sends that key to that one service and nowhere else. Connectors are Ensemble's own, so Claude Code doesn't load them.

## Adding it

In Claude Code:

```
/plugin marketplace add blueif16/ensemble-list
/plugin install ensemble-agents@ensemble
```

Install `ensemble-skills` the same way if you want those too.

In Ensemble, you don't add it: Ensemble already knows this list's address. It reads it with the same code it uses for any Claude Code
marketplace, so you can add someone else's marketplace by its address and get their agents and skills the same way.

## Updates

When something here changes, Ensemble takes the new version by itself for anything you added from the list. Claude Code doesn't update
a marketplace like this one until you turn on auto-update for it, under Marketplaces in `/plugin`.

## Before you add something

Everything here is plain text: the agents and skills are Markdown and the connectors are JSON. If you want to know what a file will tell
your agent, or where a connector sends your key, read it first.
