# (the feature, in one line)

Repository: (Hajz, Mawqif, Dawr, or the open-source project and its issue).
Agent: (which one). Model: (which one, hosted where). Author: (your name).

## The feature

Request: (link to the request). Specification: `specs/...`. Plan: `plans/...`.

| Acceptance criterion | Test that proves it | Plan step |
|---|---|---|
| AC1 | | |

## How the agent was set up

- Context file: `AGENTS.md` (how many lines)
- Skill: (name and what it packages)
- Permissions: (what the agent could read, write, run and reach; where it worked)
- Transcript in which it runs the tests before it proposes a change: (file)

## Tests and mutation score

| | Tests | Mutants | Killed | Score |
|---|---|---|---|---|
| Before | | | | |
| After | | | | |

Surviving mutants, each explained: (list)

What the original tests missed: (one paragraph)

## Review and security findings

| # | Tier | Where | Finding | Decision |
|---|---|---|---|---|

Scanner: (tool, result). Dependency audit: (tool, result). Rejected from the agent's work: (what, why).

## Pipeline

Workflow: `.github/workflows/...`. Last run: (link or log). Stages: tests, type check, security
scan, dependency audit.

## Change note

(Three lines for the people who use the service.)

## What I would do next

(One improvement, and the first acceptance criterion for it.)
