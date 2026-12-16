# MediaWiki Forum

MediaWiki Forum is a Logan Pendragon Forge project based on [WikiForum](https://www.mediawiki.org/wiki/Extension:WikiForum). It adds discussion boards through `Special:WikiForum`. Michael Chlebek, Jack Phoenix, Adam Carter, and the upstream contributors built WikiForum. Their source history and [GPL-3.0-or-later license](COPYING) are retained.

See the [Forge changelog](CHANGELOG.md), [development notes](DEVELOPMENT.md), and [test guide](TESTING.md).

## Install

1. Check out this repository as `extensions/WikiForum` in MediaWiki 1.43 or later.
2. Add `wfLoadExtension( 'WikiForum' );` to `LocalSettings.php`.
3. Run `php maintenance/run.php update --quick` from the wiki root.
4. Open `Special:WikiForum` as a wiki administrator to create a category and board.

This branch adds a schema for fresh SQLite installations. The existing MySQL and PostgreSQL schema paths remain available. Legacy database migrations and hosted wiki-farm acceptance are pending verification for this fork.

## Test

Use a disposable MediaWiki instance with a blank SQLite database and a fixture administrator. The HTTP smoke test creates forum content. Install Python's `requests` and `beautifulsoup4`, set `WIKIFORUM_TEST_PASSWORD` to the fixture account's password, then run:

```sh
python tests/smoke_forum.py http://127.0.0.1:8873 ForumAdmin
```

On Linux, `bash tests/install-and-smoke.sh` provisions the disposable wiki, runs the same test and removes the fixture when it exits. The smoke test checks posting, readback and anonymous access to a reply permalink on another page.

## Release 1.0.2

Patch glob, minimatch and semver in the frontend tools. Check scripts, translations and styles alongside the MediaWiki installation test.
