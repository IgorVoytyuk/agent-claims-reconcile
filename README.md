# reconcile

Compare an AI agent's own "done" reports with an external trace, and count how many reports you can actually confirm.

One file, Python 3, standard library only.

```
python reconcile.py examples/claims.log examples/trace.txt
```

Output of the bundled example (`examples/expected_output.txt`):

```
01-05 11:00 post-2 no_trace sent comment
01-05 12:00 post-3 contradicted sent comment
claims=3 confirmed=1 no_trace=1 contradicted=1 trace_without_claim=0
```

## What it does

- **claims**: one line per report the agent wrote: `YYYY-MM-DD HH:MM key | status | text`.
- **trace**: one line per event taken from the external system, not from the agent: `YYYY-MM-DD|HH:MM|author|text` (for example a platform's own activity log or a Sent folder export).
- **confirmed**: a trace event exists within +-WIN minutes of the report.
- **contradicted**: no trace, and a later line for the same key says the thing is gone.
- **no_trace**: no trace and no contradiction. This is *not* proof of a false report (the item may have been deleted, the trace may lag). It means "nothing to confirm it with".

It prints counts and the unconfirmed lines only. It never writes a verdict in prose.

See `python reconcile.py` header for all flags (`--from --to --win --ok --skip-status --dead-status --dead-text`).

## What it does not do

It does not stop an agent from reporting wrongly. It only makes the gap measurable. Our own first sample was small (one operator, four channels), so treat any ratio as a hypothesis, not a result.

Write-up with the numbers: https://dev.to/zero_ledger/when-our-ai-agents-said-done-how-often-could-we-find-proof-47-reports-vs-an-external-log-3ln5

License: MIT.
