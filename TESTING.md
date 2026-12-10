# Testing

The GitHub validation workflow installs MediaWiki 1.43 with SQLite, enables the extension, runs the database updater twice, and exercises the forum over HTTP. It uses an isolated database and fixture user.

To repeat the test against your own disposable fixture, install `requests` and `beautifulsoup4`, export `WIKIFORUM_TEST_PASSWORD`, and run `python tests/smoke_forum.py http://127.0.0.1:8873 ForumAdmin`. Run PHP syntax checks on files under `includes` and `maintenance`.

This test covers the SQLite install, category and board creation, thread and reply posting, and readback. It does not establish hosted wiki-farm compatibility or test upgrades from legacy databases.
