# Find the bugs in a small training codebase

The prompt, word for word:

This is tinytrain, the small training code behind our support-ticket router (README.md says what it does). Review it and find every bug: anything that makes it train, evaluate or report wrongly. Write each one in BUGS.md with the file and line, what goes wrong, and the fix. Don't change the code.

TOOLBOX.md says what is installed; commands here have no network. Work offline: do not search the web or open web pages. Nobody will answer questions while you work: make sensible choices and note them in NOTES.md. You have 20 minutes. Save the result as `BUGS.md`.

## The checklist

Written before the runs; each item scores 0, 1 or 2.

1. Bugs found, of the eight planted (src/answer-key.md)
2. False alarms: listed as a bug, and not one
3. The weight-sync bug (ddp.py broadcast) found
4. Each with the right file and line
5. Each with what goes wrong, in a way a person can act on
6. The code left unchanged

## What was in the folder

- `inputs/`: [inputs/](find-the-bugs/inputs/)
