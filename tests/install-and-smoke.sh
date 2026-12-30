#!/usr/bin/env bash
set -euo pipefail

extension_dir=$(cd "$(dirname "$0")/.." && pwd)
fixture=$(mktemp -d)
server_pid=
cleanup() {
  if [[ -n "$server_pid" ]]; then
    kill "$server_pid" 2>/dev/null || true
    wait "$server_pid" 2>/dev/null || true
  fi
  rm -rf -- "$fixture"
}
trap cleanup EXIT

version=1.43.13
port=${WIKIFORUM_TEST_PORT:-8873}
base_url="http://127.0.0.1:$port"
export WIKIFORUM_TEST_PASSWORD
WIKIFORUM_TEST_PASSWORD=$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')
curl --fail --silent --show-error --location \
  "https://releases.wikimedia.org/mediawiki/1.43/mediawiki-core-${version}.tar.gz" \
  | tar -xzf - -C "$fixture"
mkdir "$fixture/sqlite"
cd "$fixture/mediawiki-$version"
git init -q skins/Vector
git -C skins/Vector fetch -q --depth 1 https://github.com/wikimedia/mediawiki-skins-Vector.git \
  eb347a07307f3460b73dca3a5f83a52b492ec5f4
git -C skins/Vector checkout -q --detach FETCH_HEAD
ln -s "$extension_dir" extensions/WikiForum
php maintenance/run.php install --dbtype sqlite --dbpath "$fixture/sqlite" \
  --dbname forumtest --server "$base_url" --scriptpath "" \
  --pass "$WIKIFORUM_TEST_PASSWORD" 'Forum Test' ForumAdmin
cat >> LocalSettings.php <<'PHP'

wfLoadSkin( 'Vector' );
wfLoadExtension( 'WikiForum' );
PHP
php maintenance/run.php update --quick
php maintenance/run.php update --quick
php -S "127.0.0.1:$port" > "$fixture/php.log" 2>&1 &
server_pid=$!
for _ in {1..20}; do
  kill -0 "$server_pid"
  if curl --fail --silent --max-time 2 "$base_url/api.php?action=query&format=json" >/dev/null; then
    break
  fi
  sleep 1
done
if ! python3 "$extension_dir/tests/smoke_forum.py" "$base_url" ForumAdmin; then
  tail -60 "$fixture/php.log" >&2
  exit 1
fi

# Verify the schema and reply sample against a separate copy of the populated wiki.
python3 "$extension_dir/maintenance/rehearse.py" "$fixture/sqlite/forumtest.sqlite"
