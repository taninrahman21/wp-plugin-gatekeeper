# Contributing

The most useful thing you can share is a real answer from the WordPress.org review team.

- **WordPress.org rejected something Gatekeeper missed:** open a "Missed problem" issue.
- **Gatekeeper reported something that is fine:** open a "False alarm" issue.

Remove names, email addresses, licence keys and private code before you post.

## Changing the scanner

1. Add an example of the problem to `skills/audit/kit/selftest/bad-fixture/`, and the finding you expect to `expected.txt`.
2. Change `skills/audit/kit/scan.py`.
3. Run both tests. GitHub also runs them on every pull request.

```
bash skills/audit/kit/selftest/run.sh
python3 -I skills/audit/kit/selftest/edge-cases.py
```

The files in `bad-fixture/` are broken on purpose. Please don't fix them.
