# Capstone: one feature through the whole cycle

You deliver one feature to one repository through specify, plan, execute and verify, with a
coding agent, and you defend it live: eight minutes, then four minutes of questions. You own
every merged line.

## Choose a repository and a feature

Three repositories of Sahat Digital Services Unit are supplied. Each has three feature
requests in the product owner's words, in its `REQUESTS.md`. Choose one request. An approved
open-source project is the fourth option: agree the issue with your trainer before you start.

| Repository | What it is | Where |
|---|---|---|
| Hajz | The venue-booking service of the labs, about 2,000 lines with its tests | the `main` branch of your lab workspace; requests in [`hajz-REQUESTS.md`](hajz-REQUESTS.md) |
| Mawqif | Parking permits for venue visitors: fees and validity, one module | [`mawqif/`](mawqif/) |
| Dawr | Queue tickets for the unit's service counter: issue, call, priority, one module | [`dawr/`](dawr/) |

Copy the repository you chose into a new folder of your own, run `git init`, and make your
first commit before you change anything. Your submission is a public repository, or a pull
request to the approved project.

    cd mawqif        # or dawr
    uv run pytest    # the tests pass before you start

None of the three has a context file, a skill, a pipeline or a specification. That is your work.

## What the repository must hold

| Part | File or evidence | Rubric |
|---|---|---|
| Specification and plan | `specs/<feature>.md` with acceptance criteria; `plans/<feature>.md`, each step with a check | 20 |
| Agent configuration and permissions | a context file under 100 lines, one skill, the agent's permission settings, and a transcript in which the agent runs the tests before it proposes a change | 15 |
| Tests and mutation score | unit tests, at least two property tests, the mutation score before and after, each surviving mutant explained | 25 |
| Review and security findings | your review of the agent's changes by risk tier, the scanner and audit results, what you rejected | 20 |
| Pipeline and change note | a pipeline with tests, type checks, a security scan and a dependency audit, its results, a pull request description and a change note | 20 |

Use [`TEMPLATE_README.md`](TEMPLATE_README.md) for the README of your repository. Keep every
agent transcript: with the commit history and the pipeline logs they show whose work is whose.

## The defence

- Eight minutes: the feature, one design decision you took against the agent's first proposal,
  the mutation score before and after, one finding of your review.
- Four minutes of questions. The assessor selects a diff from your history and asks you to
  explain it, and shows you a test and asks what its failure will report. No assistant.

## Rules

- No secret, no personal data and no data above the level your organisation allows for hosted
  services goes to a model. The three repositories hold synthetic data only.
- A hosted model is optional. A free hosted open-weight model is enough; say in the README
  which model and which agent you used.
- An agent may write code and tests. It does not merge, and it does not edit the tests that
  are your acceptance contract.
