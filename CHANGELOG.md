# Changelog

## 1.1.0 - 2026-12-30

- Watch discussions, jump to the first unread reply and mark the thread as read in a private, on-demand digest.
- Report a post, review its context and reopen a resolved report with a recorded reason.
- Rehearse the activity schema against a disposable SQLite backup and check the installed schema and permissions. Update glob to 15.0.5 for the frontend tools.

Run the MediaWiki updater on an isolated copy first. The new activity table stores watch positions and moderation decisions. The digest sends no mail.

## 1.0.2 - 2026-12-16

- Patch glob, minimatch and semver in the frontend tools. Check scripts, translations and styles alongside the MediaWiki installation test.

## 1.0.1

- Add [permanent links to individual replies](https://phabricator.wikimedia.org/T145992). Reply search results also link directly to the correct reply page.
- Keep navigation compact on long discussions and mark the current page for assistive technology.
- Fix topic edits rejecting valid one-character titles or text. Clamp out-of-range board and reply pages to the last page.
- Open a newly submitted reply on the page where it was saved.
- Cover pagination, saved replies and anonymous permalink access in the disposable SQLite smoke test.

## 1.0.0

Initial Logan Pendragon Forge release candidate based on WikiForum 2.9.0. It carries forward discussion boards, threads, replies, and wiki-managed permissions. Adds fresh SQLite installation support and an automated test that signs in, creates forum content, and verifies persistent thread and reply content through HTTP.
