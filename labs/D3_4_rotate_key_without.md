---
course: "Software Engineering and Integration for AI Services"
code: "AE-204"
version: "2027.7.0"
lab: "3.4"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-204/labs/D3_4_rotate_key_without.html"
---

# Lab 3.4 · Rotate the key without a restart

Change a timeout and rotate the model key while the service runs; count failed calls and leaked secrets, then read settings and the key at run time and redact them, and run it again.

Day 3 · Session 4: Configuration and secrets at run time

### Goal

During an incident the on-call engineer lowers a timeout and the security engineer rotates the model key, both while the booking assistant runs. Make both changes take effect without a restart, keep the key out of the repository, the log and every error body, and measure failed calls and leaked copies of the key before and after.

## What you need

- The workspace; the lab starts from `start/3.4`: the booking service with the booking assistant, which reads `assist.json` once (`settings.current`) and builds its model client with the key from that file (`app.build`)
- The secret store in `src/booking/assist/secret_store.py`: one file per secret, in the folder named by `BOOKING_SECRETS_DIR`, or `.secrets/`, which git ignores
- The measurement works on copies: it changes the timeout from 5 to 1.5 seconds while the service runs, rotates the key from A to B with both valid, revokes A, and counts failed calls and copies of a key in the log and the error bodies
- AI policy: full. The keys in this lab are synthetic; never paste a real key into a prompt or a transcript

### Run the rotation scenario and read the failures 4 min

```bash
# file: terminal
uv run ../lab.py start 3.4
uv run python tools/measure.py 3.4
```

Read the table: the timeout after the file changed, failed calls while both keys work and after the old key is revoked, copies of a key, and whether `assist.json` holds a key. Then find in the code where the key is read, and the two places in `client.py` where it is written out.

### Re-read the settings when their file changes 6 min

Change `current` in `settings.py` so that it remembers the modification time of the file it read, and loads the file again when that time changes. Keep `forget` working: the measurement calls it when it points the service at its own copy of the file. Measure again: the timeout should now be 1.5 seconds.

### Read the key from the secret store at each use 6 min

In `app.build`, give `ModelClient` a function that asks a `SecretStore` for `"model_key"`, instead of the key itself: the client calls that function for each request. Remove `model_key` from `assist.json`. For your own runs, put a synthetic key in the store and check that git ignores it:

```bash
# file: terminal
echo standin-key-A > .secrets/model_key
git check-ignore .secrets/model_key
git status --short
```

Measure again: no failed call after the revoke, and no key in `assist.json`.

### Redact the key in the log and the error body 5 min

In `ModelClient.post`, log the headers with the value of `Authorization` replaced by a fixed mask, and let the message of `ModelRejected` name the status only. Measure again: 0 copies of a key.

### Measure again, check and commit 4 min

```bash
# file: terminal
uv run python tools/measure.py 3.4
git grep standin-key- -- src tests assist.json
uv run pytest
git add -A
git commit -m "Booking assistant: settings follow the file, the key comes from the store and is never logged"
uv run ../lab.py check 3.4
```

`git grep` should print nothing, and `git status` should not list `.secrets/model_key`.

### ✱ Stretch

The key is still in the history of `assist.json` (`git log -p -- assist.json`). Work on a copy of the repository, remove it from the history with a tool such as git filter-repo, and write two sentences on why the key must still be rotated and revoked.

## Check yourself

1. Which settings of the booking assistant would you still read only at start, and why?
2. Why must the old key stay valid for a while after the new one is in the store, and how would you know when nothing uses it any more?
3. A teammate suggests a higher log level instead of masking the header. What happens at the next incident?
