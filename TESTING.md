# Testing

The GitHub validation workflow installs MediaWiki 1.43 with SQLite, enables the extension, runs the database updater twice, and exercises the forum over HTTP. It uses an isolated database and fixture user.

To repeat the test against your own disposable fixture, install `requests` and `beautifulsoup4`, export `WIKIFORUM_TEST_PASSWORD`, and run `python tests/smoke_forum.py http://127.0.0.1:8873 ForumAdmin`. Run PHP syntax checks on files under `includes` and `maintenance`.

To provision and tear down the fixture automatically on Linux, install PHP CLI with SQLite, mbstring, intl and XML support, install the Python dependencies above, and run `bash tests/install-and-smoke.sh`. Set `WIKIFORUM_TEST_PORT` to an unused loopback port when running alongside another fixture.

This test covers the SQLite install, category and board creation, thread and reply posting, readback, page bounds and anonymous access through a later-page reply permalink. Hosted wiki-farm compatibility and upgrades from legacy databases require separate verification.

## Frontend checks

Use an updated Node.js 22 (22.22.2 or later). Run `npm ci --ignore-scripts`, `npm test` and `npm audit --audit-level=high` from the extension root. Grunt checks JavaScript, message files and styles. Keep ESLint 9 with grunt-eslint 26 until the Wikimedia configuration and plugins support a newer major. Review package overrides when updating the lockfile.

The disposable fixture checks watched threads, unread counts, reply navigation,
administrator readiness, report context, private history and reversal. Rehearse
an upgrade on a separate copy with outbound delivery disabled. Compare known
reply permalinks before and after both update passes.
