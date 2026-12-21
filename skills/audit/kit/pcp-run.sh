#!/bin/bash
# pcp-run.sh — run the WordPress.org review tooling on a COPY of a plugin, in a local sandbox.
#
#   bash audit-kit/pcp-run.sh <plugin-folder> <out-dir> [extra,prefixes]
#
# Steps (each writes one file in <out-dir>):
#   1. pcp.json / pcp.txt     Official Plugin Check (wpc plugin check), every category incl. experimental.
#                             Since 2024-10-01 any ERROR in the Plugin Repo category blocks a new submission,
#                             and since 2025-10-27 WordPress.org runs it on every update.
#   2. phpcs-strict.txt       Plugin Check's own PHPCS ruleset plus the security/prefix sniffs, run with
#                             --ignore-annotations: a phpcs:ignore comment does not hide anything (precedent C6).
#   2b. phpcs-vendor.txt      The same strict ruleset on bundled framework / vendor PHP (Codestar, Freemius,
#                             vendor/*), security sniffs only. Step 2 and Plugin Check skip any path containing
#                             "vendor", but reviewers read bundled code too (added 2026-12-21).
#   3. runtime.txt            Activates the plugin with WP_DEBUG on, opens every admin page it adds and the
#                             front page while logged in, and records PHP notices/errors, HTTP errors and EVERY
#                             server-side remote request (blocked, logged with the page that made it) — the
#                             "phoning home on page load" test (precedent C4).
#
# The plugin folder is never written to: it is copied (rsync) into the sandbox.
# Sandbox: $AUDIT_SANDBOX (default ~/.cache/wporg-audit-kit/wp): WordPress (latest) on SQLite + Plugin Check.
# Needs: php, wp (wp-cli), curl, rsync, unzip, python3. Network only to set up / update the sandbox.
set -uo pipefail
SRC="${1:?plugin folder}"; OUT="${2:?out dir}"; EXTRA_PREFIXES="${3:-}"
SRC="$(cd "$SRC" && pwd)"; SLUG="$(basename "$SRC")"
# Plugin Check takes the slug from the folder name. An SVN checkout's trunk/ or tags/<ver>/ folder would be
# audited as slug "trunk" or "1.2.0" (dozens of false TextDomainMismatch errors): use the plugin's folder name.
# AUDIT_SLUG overrides it (e.g. a folder not named after the WordPress.org slug). Added 2026-12-21.
case "$SLUG" in trunk) SLUG="$(basename "$(dirname "$SRC")")";; esac
case "$(basename "$(dirname "$SRC")")" in tags|branches) SLUG="$(basename "$(dirname "$(dirname "$SRC")")")";; esac
SLUG="${AUDIT_SLUG:-$SLUG}"
KIT="$(cd "$(dirname "$0")" && pwd)"
W="${AUDIT_SANDBOX:-$HOME/.cache/wporg-audit-kit/wp}"
PORT="${AUDIT_PORT:-8899}"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
WPBIN="$(command -v wp)"
# wp-cli under new PHP versions prints deprecation notices on STDOUT; run it with notices on stderr, filtered.
wpc() { php -d error_reporting='E_ALL&~E_DEPRECATED&~E_STRICT' -d display_errors=stderr -d memory_limit=1G "$WPBIN" "$@" 2> >(grep -v -e 'Deprecated' -e '^$' >&2); }
wpq() { wpc --path="$W" --skip-themes "$@"; }

# ---------- 0. sandbox ----------
if [ ! -f "$W/wp-config.php" ]; then
  echo "Setting up sandbox in $W (one time)…"
  mkdir -p "$W" && cd "$W" || exit 1
  wpc core download --path="$W" --quiet 2>/dev/null
  T="$(mktemp -d)"
  curl -sfL -o "$T/sq.zip" https://downloads.wordpress.org/plugin/sqlite-database-integration.latest-stable.zip && unzip -q "$T/sq.zip" -d "$W/wp-content/plugins/" && rm -r "$T"
  cp "$W/wp-content/plugins/sqlite-database-integration/db.copy" "$W/wp-content/db.php"
  sed -i.bak "s#{SQLITE_IMPLEMENTATION_FOLDER_PATH}#$W/wp-content/plugins/sqlite-database-integration#; s#{SQLITE_PLUGIN}#sqlite-database-integration/load.php#" "$W/wp-content/db.php" && rm -f "$W/wp-content/db.php.bak"
  wpc config create --path="$W" --dbname=wp --dbuser=x --dbpass=x --skip-check --quiet 2>/dev/null
  wpc config set --path="$W" WP_DEBUG true --raw --quiet 2>/dev/null
  wpc config set --path="$W" WP_DEBUG_LOG true --raw --quiet 2>/dev/null
  wpc config set --path="$W" WP_DEBUG_DISPLAY false --raw --quiet 2>/dev/null
  wpc config set --path="$W" WP_ENVIRONMENT_TYPE local --quiet 2>/dev/null
  wpc core install --path="$W" --url="http://localhost:$PORT" --title=Audit --admin_user=admin --admin_password=admin --admin_email=admin@example.com --skip-email --quiet 2>/dev/null
  wpc plugin install plugin-check --activate --path="$W" --quiet 2>/dev/null
  wpc theme install twentytwentyfive --activate --path="$W" --quiet 2>/dev/null
fi
# keep WordPress and Plugin Check current (at most once a day)
STAMP="$W/.last-update"
if [ ! -f "$STAMP" ] || [ -n "$(find "$STAMP" -mtime +0 2>/dev/null)" ]; then
  wpc core update --path="$W" --quiet 2>/dev/null; wpc plugin update plugin-check --path="$W" --quiet 2>/dev/null; touch "$STAMP"
fi
wpc option update home "http://localhost:$PORT" --path="$W" --quiet 2>/dev/null
wpc option update siteurl "http://localhost:$PORT" --path="$W" --quiet 2>/dev/null

# ---------- copy the plugin (read-only on the source) ----------
DEST="$W/wp-content/plugins/$SLUG"
rm -rf "$DEST"; rsync -a --exclude .svn "$SRC/" "$DEST/"
# Plugins left active by earlier audits load their own copies of shared libraries (a Codestar CSF class) and can hide
# a fatal error or change Plugin Check's result: keep only Plugin Check and SQLite active. Added 2026-12-21.
for P in $(wpq plugin list --status=active --field=name 2>/dev/null); do
  case "$P" in plugin-check|sqlite-database-integration) ;; *) wpq plugin deactivate "$P" --quiet >/dev/null 2>&1 && echo "Deactivated leftover sandbox plugin: $P";; esac
done
WPV="$(wpc core version --path="$W" 2>/dev/null | tail -1)"; PCPV="$(wpc plugin get plugin-check --field=version --path="$W" 2>/dev/null | tail -1)"
echo "WordPress $WPV · Plugin Check $PCPV · plugin $SLUG"

# ---------- 1. Plugin Check ----------
wpq plugin check "$SLUG" --format=json --include-experimental \
  --categories=plugin_repo,security,general,performance,accessibility > "$OUT/pcp.raw" 2>/dev/null
python3 -I - "$OUT/pcp.raw" "$OUT/pcp.json" "$OUT/pcp.txt" "$WPV" "$PCPV" <<'PY'
import json, sys, collections
raw = open(sys.argv[1], encoding="utf-8", errors="replace").read().splitlines()
rows, cur = [], None
for line in raw:
    if line.startswith("FILE: "):
        cur = line[6:].strip()
    elif line.startswith("["):
        try:
            for r in json.loads(line):
                r["file"] = cur; rows.append(r)
        except Exception:
            pass
json.dump(rows, open(sys.argv[2], "w"), indent=1)
c = collections.Counter(r["type"] for r in rows)
out = [f"# Plugin Check {sys.argv[5]} on WordPress {sys.argv[4]}", "",
       f"{c.get('ERROR',0)} ERROR, {c.get('WARNING',0)} WARNING. Any ERROR in the Plugin Repo category blocks a new submission (team post 2024-10-01).", ""]
for r in sorted(rows, key=lambda r: (r["type"] != "ERROR", r["file"] or "", r["line"])):
    out.append(f"- {r['type']} {r['code']} · {r['file']}:{r['line']} · {r['message'][:220]}")
open(sys.argv[3], "w").write("\n".join(out) + "\n")
print(f"Plugin Check: {c.get('ERROR',0)} ERROR, {c.get('WARNING',0)} WARNING -> {sys.argv[3]}")
PY
rm -f "$OUT/pcp.raw"

# ---------- 2. strict PHPCS (annotations ignored) ----------
PCP="$W/wp-content/plugins/plugin-check"
PFX="$(echo "$SLUG" | tr '-' '_'),$(echo "$SLUG" | tr -d '_-')"
[ -n "$EXTRA_PREFIXES" ] && PFX="$PFX,$EXTRA_PREFIXES"
# The plugin's own prefixes (4+ characters, used at least twice in define() / class / function names outside vendor),
# so PrefixAllGlobals reports names that lack them instead of every name not built from the slug. Added 2026-12-21.
AUTO="$(grep -rhoE --include='*.php' --exclude-dir=vendor --exclude-dir=node_modules \
  "define\([[:space:]]*['\"][A-Za-z][A-Za-z0-9]{3,}_|^[[:space:]]*(final |abstract )?class[[:space:]]+[A-Za-z][A-Za-z0-9]{3,}_|^[[:space:]]*function[[:space:]]+[a-z][a-z0-9]{3,}_" "$SRC" 2>/dev/null \
  | sed -E "s/.*(define\([[:space:]]*['\"]|class[[:space:]]+|function[[:space:]]+)//; s/_\$//" | tr 'A-Z' 'a-z' \
  | sort | uniq -c | awk '$1>=2{print $2}' | head -5 | paste -sd, -)"
[ -n "$AUTO" ] && PFX="$PFX,$AUTO"
TD="$(sed -n 's/^[[:space:]*#@]*Text Domain:[[:space:]]*//p' "$SRC"/*.php 2>/dev/null | head -1 | tr -d '\r ')"; TD="${TD:-$SLUG}"
RS="$(mktemp -t strict).xml"
sed "s#__PCP__#$PCP#g" "$KIT/strict-phpcs.xml" > "$RS"
php -d error_reporting='E_ALL&~E_DEPRECATED' -d memory_limit=1G "$PCP/vendor/bin/phpcs" --standard="$RS" \
  --runtime-set prefixes "$PFX" --runtime-set text_domain "$TD" --runtime-set minimum_wp_version 6.0 \
  --ignore-annotations --extensions=php --report=emacs -q \
  --ignore='*/vendor/*,*/node_modules/*,*/freemius/*,*/codestar-framework/*' "$DEST" 2>/dev/null \
  | grep -v Deprecated | sed "s#$DEST/##" > "$OUT/phpcs-strict.txt"
rm -f "$RS"
echo "Strict PHPCS (prefixes: $PFX): $(grep -c ' error - ' "$OUT/phpcs-strict.txt") errors, $(grep -c ' warning - ' "$OUT/phpcs-strict.txt") warnings -> $OUT/phpcs-strict.txt"

# ---------- 2b. strict PHPCS on bundled framework / vendor PHP (security sniffs only) ----------
# The rulesets skip any path containing "vendor", so the files are copied to a path without it (vendor -> vnd).
FW="$(cd "$(mktemp -d)" && pwd -P)"
(cd "$DEST" && find . -name '*.php' \( -path '*/vendor/*' -o -path '*/codestar-framework/*' -o -path '*/freemius/*' \) \
   -not -path './vendor/composer/*' -not -path './vendor/autoload.php' -not -path '*/node_modules/*' 2>/dev/null) | while IFS= read -r f; do
  T="$FW/$(echo "${f#./}" | sed -E 's#(^|/)vendor/#\1vnd/#g')"; mkdir -p "$(dirname "$T")"; cp "$DEST/$f" "$T"
done
if [ -n "$(ls -A "$FW" 2>/dev/null)" ]; then
  RS="$(mktemp -t strictv).xml"; sed "s#__PCP__#$PCP#g" "$KIT/strict-phpcs.xml" > "$RS"
  php -d error_reporting='E_ALL&~E_DEPRECATED' -d memory_limit=1G "$PCP/vendor/bin/phpcs" --standard="$RS" \
    --runtime-set minimum_wp_version 6.0 --ignore-annotations --extensions=php --report=emacs -q "$FW" 2>/dev/null \
    | grep -v Deprecated | grep -E '\(WordPress\.(Security|DB)|\(PluginCheck\.(Security|CodeAnalysis)|\(Generic\.PHP\.(ForbiddenFunctions|BacktickOperator)|\(Squiz\.PHP\.(Eval|DiscouragedFunctions)' \
    | sed -E "s#$FW/##; s#(^|/)vnd/#\1vendor/#g" > "$OUT/phpcs-vendor.txt"
  rm -f "$RS"
  echo "Strict PHPCS on bundled vendor/framework PHP (security only): $(grep -c ' - ' "$OUT/phpcs-vendor.txt") lines -> $OUT/phpcs-vendor.txt"
else
  echo "No bundled vendor/framework PHP." > "$OUT/phpcs-vendor.txt"
fi
rm -rf "$FW"

# ---------- 3. runtime: WP_DEBUG + remote-request log ----------
MU="$W/wp-content/mu-plugins"; mkdir -p "$MU"
LOG="$W/wp-content/audit-remote.log"; : > "$LOG"; : > "$W/wp-content/debug.log"
cat > "$MU/audit-remote-log.php" <<'PHP'
<?php
// Audit kit: log and BLOCK every server-side HTTP request, with the page and hook that made it.
add_filter( 'pre_http_request', function ( $pre, $args, $url ) {
	$host = wp_parse_url( $url, PHP_URL_HOST );
	$skip = array( 'localhost', '127.0.0.1' );
	if ( in_array( $host, $skip, true ) ) { return $pre; }
	$frames = array();
	foreach ( debug_backtrace( DEBUG_BACKTRACE_IGNORE_ARGS ) as $f ) {
		if ( ! empty( $f['file'] ) && false !== strpos( $f['file'], '/wp-content/plugins/' ) && false === strpos( $f['file'], '/plugin-check/' ) ) {
			$frames[] = preg_replace( '#^.*/wp-content/plugins/#', '', $f['file'] ) . ':' . $f['line'];
		}
	}
	if ( ! $frames ) { return $pre; } // core's own update/version checks
	$line = sprintf( "%s\t%s\t%s\t%s\t%s\n", isset( $_SERVER['REQUEST_URI'] ) ? $_SERVER['REQUEST_URI'] : 'cli', implode( '>', array_diff( (array) $GLOBALS['wp_current_filter'], array( 'pre_http_request' ) ) ) ?: '-', strtoupper( isset( $args['method'] ) ? $args['method'] : 'GET' ), $url, implode( ' < ', array_slice( $frames, 0, 3 ) ) );
	file_put_contents( WP_CONTENT_DIR . '/audit-remote.log', $line, FILE_APPEND );
	return new WP_Error( 'audit_blocked', 'Blocked by audit kit' );
}, 1, 3 );
add_filter( 'automatic_updater_disabled', '__return_true' );
PHP
wpq plugin deactivate "$SLUG" --quiet >/dev/null 2>&1
BEFORE="$(wpc eval 'wp_set_current_user(1); set_current_screen("dashboard"); require_once ABSPATH."wp-admin/includes/admin.php"; global $menu,$submenu; do_action("admin_menu"); $o=array(); foreach((array)$menu as $m){$o[]=$m[2];} foreach((array)$submenu as $p=>$s){foreach($s as $i){$o[]=$p."|".$i[2];}} echo implode("\n",$o);' --path="$W" 2>/dev/null | sort)"
ACT="$(wpq plugin activate "$SLUG" 2>&1 | tail -3)"
AFTER="$(wpc eval 'wp_set_current_user(1); set_current_screen("dashboard"); require_once ABSPATH."wp-admin/includes/admin.php"; global $menu,$submenu; do_action("admin_menu"); $o=array(); foreach((array)$menu as $m){$o[]=$m[2];} foreach((array)$submenu as $p=>$s){foreach($s as $i){$o[]=$p."|".$i[2];}} echo implode("\n",$o);' --path="$W" 2>/dev/null | sort)"
NEW="$(comm -13 <(echo "$BEFORE") <(echo "$AFTER"))"
# a page using the plugin's first block / shortcode, so front-end code runs too
BLOCK="$(python3 -I -c "import json,glob,sys
for f in glob.glob(sys.argv[1]+'/**/block.json',recursive=True):
  n=json.load(open(f)).get('name')
  if n: print(n); break" "$DEST" 2>/dev/null)"
CONTENT=""; [ -n "$BLOCK" ] && CONTENT="<!-- wp:$BLOCK /-->"
PAGE_ID="$(wpc post create --path="$W" --post_type=page --post_status=publish --post_title='Audit block page' --post_content="$CONTENT" --porcelain 2>/dev/null)"
# logged-in cookies for the admin
COOK="$(wpc eval '$e=time()+3600; echo AUTH_COOKIE."=".wp_generate_auth_cookie(1,$e,"auth")."; ".LOGGED_IN_COOKIE."=".wp_generate_auth_cookie(1,$e,"logged_in");' --path="$W" 2>/dev/null)"
( cd "$W" && exec php -d error_reporting='E_ALL&~E_DEPRECATED' -S "localhost:$PORT" -t "$W" >/dev/null 2>&1 ) & SRV=$!
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null "http://localhost:$PORT/wp-login.php" && break; sleep 0.5; done
URLS=("/wp-admin/" "/wp-admin/plugins.php" "/wp-admin/edit.php" "/wp-admin/post-new.php" "/wp-admin/post-new.php?post_type=page" "/?page_id=$PAGE_ID")
while IFS= read -r e; do
  [ -z "$e" ] && continue
  parent="${e%%|*}"; slug="${e#*|}"; [ "$parent" = "$e" ] && parent=""
  if [[ "$slug" == *.php* ]]; then URLS+=("/wp-admin/$slug");
  elif [[ "$parent" == *.php* ]]; then sep='?'; [[ "$parent" == *\?* ]] && sep='&'; URLS+=("/wp-admin/$parent${sep}page=$slug");
  else URLS+=("/wp-admin/admin.php?page=$slug"); fi
done <<< "$NEW"
{
  echo "# Runtime check: $SLUG on WordPress $WPV (WP_DEBUG on, remote requests blocked and logged)"; echo
  echo "Activation output: ${ACT:-none}"; echo
  echo "## Pages opened (HTTP status, logged in as admin)"; echo
  for u in "${URLS[@]}"; do
    code="$(curl -s -o /dev/null -m 60 -w '%{http_code}' -H "Cookie: $COOK" "http://localhost:$PORT$u")"
    echo "- $code $u"
  done
  echo; echo "## Server-side remote requests made by the plugin (page · hook chain · method · URL · plugin frames)"; echo
  echo "A request on a page load or activation, not after a click on a documented service, is A21 (precedent C4)."; echo
  if [ -s "$LOG" ]; then sort -u "$LOG" | sed 's/^/- /'; else echo "- none"; fi
  echo; echo "## PHP notices, warnings and errors (wp-content/debug.log)"; echo
  NOTES="$(grep -v -e "plugin-check" -e "sqlite-database-integration" -e "phar://" "$W/wp-content/debug.log" 2>/dev/null | sed 's/^\[[^]]*\] //' | sort | uniq -c | sort -rn | head -40)"
  if [ -n "$NOTES" ]; then echo "$NOTES" | sed 's/^/- /'; else echo "- none"; fi
} > "$OUT/runtime.txt"
kill $SRV 2>/dev/null; wait $SRV 2>/dev/null
wpq plugin deactivate "$SLUG" --quiet >/dev/null 2>&1
wpc post delete "$PAGE_ID" --force --path="$W" --quiet >/dev/null 2>&1
rm -f "$MU/audit-remote-log.php"
echo "Runtime: $(sort -u "$LOG" 2>/dev/null | grep -c . || true) distinct remote requests logged -> $OUT/runtime.txt"
echo "Note: JS requests made in the browser (fetch in React) are not seen here; scan.py's [A21 · C4] section lists them."
