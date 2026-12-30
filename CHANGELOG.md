# Changelog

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

## Unreleased

- Add watched-thread digests, private moderation reports with review history
  and an administrator upgrade readiness report.
