# Development

MediaWiki Forum is maintained by Logan Pendragon Forge and preserves the upstream WikiForum history and GPL-3.0-or-later license. Keep `WikiForum` as the MediaWiki extension registration and installed directory name so existing wiki configurations work.

Use a protected pull request for changes. Keep database schemas aligned across supported database engines. Test with a disposable instance and use the release workflow to build a source archive and checksum from the approved tag.

See [TESTING.md](TESTING.md) and the [upstream WikiForum project](https://www.mediawiki.org/wiki/Extension:WikiForum).

## 1.0.2 verification

Use Node 22 for npm test and npm audit. Verify the tagged WikiForum source archive against SHA256SUMS.
