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

## Release 1.1.0

Open **My forum activity** for watched discussions, first unread links, moderation history and administrator readiness checks. Run the database updater before opening the forum.

## Activity, upgrades and moderation

For SQLite, run `python3 maintenance/rehearse.py /path/to/wiki-backup.sqlite`
before updating. If needed, add `--prefix wiki_`. The command checks a disposable
copy for missing parent threads and rehearses the new activity schema. It leaves
your input unchanged. For other database engines use a separate test wiki.

Run the MediaWiki database updater to add the activity table. On an isolated
copy of an existing wiki, run it twice, sign in as a forum administrator and
open **My forum activity**. Verify schema and permissions under **Upgrade
readiness**, follow its sample reply permalink and try the moderation workflow
before applying the upgrade on the original. Echo is optional.

Watch a thread to see a private, on-demand digest. The thread link jumps to
the first unread reply. Mark all replies read after catching up. Readers may
report a thread or reply with a reason. Moderators can resolve or reopen
reports and review prior decisions without altering the post. Report reasons
remain in the moderator history. No email is sent.
