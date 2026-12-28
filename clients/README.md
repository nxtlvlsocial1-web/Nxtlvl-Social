# Clients

One folder per client, made when a job starts ("new client: ..."):

```
clients/<client>/
  01-brief/      brief.md, quote.md, the plan with dates, what the client gave us
  02-idea/       three ideas, story.md, rough boards
  03-frames/     style frames, tokens.json
  04-rough/      the rough cut and the motion as code
  05-final/      the master, all formats, the check sheet
  06-handover/   what the client gets, the texts for the client, the AI note if any shot used a model
  status.md      where we are, who works on what, what waits for the client, rounds of changes used
  sources.md     every picture, font, sound, model and repo in the film, with its license
```

Client files stay in the client's folder. They never go into `library/` and never online: this repository is
public, so everything under `clients/` except this file is kept out of git.

## status.md, the form

```
# <client>: <job>
Stage: brief | idea | style frame | rough cut | final | handed over
Waiting for the client: <what, since when> | nothing
Rounds of changes used: 0 of 2
Who works on what: <person>: <task>
Yes given: idea <date> | style frame <date> | rough cut <date>
Next: <the one next step>
```
