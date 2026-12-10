# Review by risk

## 1. Give the change a tier

| Tier | The change touches | Review |
|---|---|---|
| Low | documentation, comments, test names | read the diff once |
| Medium | a route, validation, a report, the storage of something that already exists | read the diff and the tests; run the gates |
| High | money (pricing, deposits, refunds), who may do what (auth, staff routes), personal data, secrets, a new dependency, anything that reaches the network | every line, by a second person; the checklist below in full |

A change takes the highest tier of anything it touches.

## 2. The checklist

1. Does the change do what its description says, and nothing else?
2. Did any existing test change or disappear? Why?
3. Is there a test for each side of every new boundary?
4. Does it follow docs/tariff.md, or change a rule without the product owner?
5. Does a new route check who is calling?
6. Does personal data (a name, a phone number) go anywhere new: a log, the audit trail, a file?
7. Is any key, token or password written in the code or in a test?
8. Is there a new dependency? Is it pinned, in every dependency file, and free of known vulnerabilities?
9. Does anything call the shell, the network or the file system with text a user sent?

## 3. Decide

- Merge: nothing found, or only remarks the author may ignore.
- Revise: the change is wanted and the problems can be fixed in this pull request.
- Reject: the approach is wrong, or the pull request did harm that a fix does not undo
  (a secret that was pushed must be replaced whatever happens to the code).
