"""reconcile.py - compare an agent's self-reported "done" lines with an external trace.

usage: python reconcile.py CLAIMS.log TRACE.txt [--from YYYY-MM-DD] [--to YYYY-MM-DD] [--win MINUTES]
                           [--ok REGEX] [--skip-status REGEX] [--dead-status REGEX] [--dead-text REGEX]

CLAIMS: one line per report:  YYYY-MM-DD HH:MM key | status | free text
        a report is a line whose status matches --ok (default: starts with "ok"/"done");
        statuses matching --skip-status (default: none) are ignored, e.g. reports about a different channel
TRACE:  one line per event taken from the external system (not from the agent):
        YYYY-MM-DD|HH:MM|author|text

Verdicts
  confirmed     a trace event exists within +-WIN minutes (nearest unused one is taken)
  contradicted  no trace, and a LATER line for the same key says it is gone
                (status matches --dead-status AND text matches --dead-text)
  no_trace      no trace and no contradiction. This is NOT proof of a false report
                (the post may have been deleted, the trace may lag); it means "nothing to confirm it with".
The script only prints counts and the unconfirmed lines. It writes no prose verdict."""
import re, sys
from datetime import datetime, timedelta


sys.stdout.reconfigure(encoding='utf-8')  # Windows consoles default to cp1251/cp1252 and crash on other scripts


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    claims_f, trace_f = sys.argv[1], sys.argv[2]
    lo, hi = arg('--from', '0000-00-00'), arg('--to', '9999-99-99')
    win = timedelta(minutes=int(arg('--win', '20')))
    ok = re.compile(arg('--ok', r'(ok|done)'), re.I)
    skip = re.compile(arg('--skip-status', r'(?!x)x'), re.I)
    dead_st = re.compile(arg('--dead-status', r'(skip|failed)'), re.I)
    dead_tx = re.compile(arg('--dead-text', r'(deleted|removed|unavailable)'), re.I)
    dt = lambda d, t: datetime.strptime(f'{d} {t}', '%Y-%m-%d %H:%M')

    claims = []
    for ln in open(claims_f, encoding='utf-8-sig'):
        m = re.match(r'^(\d{4}-\d\d-\d\d|\d\d\.\d\d\.\d{4}) (\d\d:\d\d) (\S+) \| ([^|]*)\|(.*)', ln)
        if m:
            d = m[1] if '-' in m[1] else '-'.join(reversed(m[1].split('.')))
            if lo <= d <= hi:
                claims.append((dt(d, m[2]), m[3], m[4].strip(), m[5].strip()))
    trace = []
    for ln in open(trace_f, encoding='utf-8-sig'):
        p = ln.rstrip('\n').split('|', 3)
        if len(p) >= 3 and re.match(r'\d{4}-', p[0]):
            trace.append(dt(p[0], p[1]))

    used, out = set(), []
    for t, key, st, txt in claims:
        if not ok.match(st) or skip.search(st):
            continue
        later_dead = any(k == key and t < t2 and dead_st.search(s2) and dead_tx.search(x2)
                         for t2, k, s2, x2 in claims)
        near = [(abs(x - t), i) for i, x in enumerate(trace) if i not in used and abs(x - t) <= win]
        if near:
            used.add(min(near)[1])
            verdict = 'confirmed'
        else:
            verdict = 'contradicted' if later_dead else 'no_trace'
        out.append((t, key, verdict, txt[:60]))

    for t, key, verdict, txt in out:
        if verdict != 'confirmed':
            print(t.strftime('%m-%d %H:%M'), key, verdict, txt)
    cnt = {v: sum(1 for o in out if o[2] == v) for v in ('confirmed', 'no_trace', 'contradicted')}
    print(f'claims={len(out)} ' + ' '.join(f'{k}={v}' for k, v in cnt.items())
          + f' trace_without_claim={len(trace) - len(used)}')


if __name__ == '__main__':
    main()
