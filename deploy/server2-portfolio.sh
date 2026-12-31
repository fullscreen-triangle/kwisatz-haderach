#!/usr/bin/env bash
#
# groupbench.com on server-2: static files built hourly from public data, served by
# Caddy with no reverse_proxy, so the public address has no route to the desk. Idempotent.
#
# From the laptop:
#     tar czf - -C tools/portfolio $(cat tools/portfolio/SHIPPED) #       | ssh olduvai 'rm -rf /root/portfolio-upload && mkdir -p /root/portfolio-upload && tar xzf - -C /root/portfolio-upload'
#     ssh olduvai 'bash -s' < deploy/server2-portfolio.sh
# Installers offered for download (never in git) go beside the upload first:
#     scp -r <file or folder> olduvai:/root/portfolio-upload/downloads/   (one level of folders, e.g. folly/)
# They are kept in the state dir and published under /download/ by every build.
# A build with its manifest (latest.json) needs no upload of the site at all: `python tools/portfolio/offer.py
# <folder> --send` checks the two files against each other, puts them in the state dir and starts a build.
#
# Isolation, deliberately:
#   - the builder runs as its own user `portfolio` (not smith); systemd also makes the desk's
#     state and code, /root and /etc/caddy inaccessible to it.
#   - it reads only public data, anonymously: GitHub's public API, and for the stories, blobless
#     mirrors of the public repositories a story names (git with no system or global config and
#     no credential helper, HTTPS only), so it can only ever see what is already public.
#   - pages outside /story/ run only this site's own scripts (site.js: the search palette and a
#     product's access dialog; search-index.js: the list it searches). The book under /story/ also runs the
#     vendored runtimes in /lib/ (spectacular's WASM crossfilter in a blob worker, Temml), so its
#     policy adds 'wasm-unsafe-eval', blob workers and inline styles; still no eval, no
#     inline script and no third-party origin.
#   - Caddy serves /srv/portfolio/www as files; the site block has no proxy of any kind.

set -euo pipefail

HOST=${PORTFOLIO_HOST:-groupbench.com}
# Other names that redirect to HOST (each needs a DNS record pointing at this server).
ALIASES=${PORTFOLIO_ALIASES:-www.groupbench.com portfolio-91-98-157-147.sslip.io}
UP=/root/portfolio-upload
APP=/opt/portfolio
WWW=/srv/portfolio
STATE=/var/lib/portfolio
U=portfolio

say() { printf '\033[1;32m==>\033[0m %s\n' "$*"; }

for f in $(cat "$UP/SHIPPED"); do [ -e "$UP/$f" ] || { echo "missing $UP/$f" >&2; exit 1; }; done
id "$U" >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin $U
install -d -m 755 -o root -g root "$APP"
command -v git >/dev/null || { echo "git is needed for the stories" >&2; exit 1; }
for f in $(cat "$UP/SHIPPED"); do
  if [ -d "$UP/$f" ]; then rm -rf "$APP/$f"; cp -r "$UP/$f" "$APP/$f"; else install -m 644 "$UP/$f" "$APP/$f"; fi
done
chown -R root:root "$APP"; chmod -R a+rX,go-w "$APP"
install -d -m 755 -o $U -g $U "$WWW"
install -d -m 700 -o $U -g $U "$STATE"
install -d -m 755 -o $U -g $U "$STATE/downloads"
if [ -d "$UP/downloads" ]; then
  cp -r "$UP"/downloads/. "$STATE/downloads/"
  chown -R $U:$U "$STATE/downloads"; chmod -R a+rX,go-w "$STATE/downloads"
fi

say "systemd units (hourly build)"
cat > /etc/systemd/system/portfolio-build.service <<UNIT
[Unit]
Description=Public portfolio: rebuild static site from public repositories
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=$U
Group=$U
UMask=0022
Environment=PORTFOLIO_BASE_URL=https://$HOST
Environment=HOME=$STATE
ExecStart=/usr/bin/python3 $APP/build.py --config $APP/site.toml --state $STATE --out $WWW/www
TimeoutStartSec=20min
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ReadWritePaths=$WWW $STATE
InaccessiblePaths=-/var/lib/agent-smith -/srv/agent-smith -/root -/etc/caddy
UNIT
cat > /etc/systemd/system/portfolio-build.timer <<UNIT
[Unit]
Description=Rebuild the public portfolio every hour

[Timer]
OnBootSec=3min
OnUnitActiveSec=1h
Persistent=true

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable portfolio-build.timer >/dev/null 2>&1
say "first build"
systemctl start portfolio-build.service
systemctl start portfolio-build.timer
journalctl -u portfolio-build.service -n 3 --no-pager -o cat | tail -3
[ -f "$WWW/www/index.html" ] || { echo "build produced no site" >&2; exit 1; }

say "Caddy site $HOST (files only)"
cat > /etc/caddy/portfolio.caddy <<CADDY
# Public portfolio: static files only. Never add a reverse_proxy here.
$HOST {
	root * $WWW/www
	encode zstd gzip
	@book path /story/* /lib/*
	@site not path /story/* /lib/*
	header @site Content-Security-Policy "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
	header @book Content-Security-Policy "default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
	header {
		X-Content-Type-Options nosniff
		Referrer-Policy no-referrer
		# The site is rebuilt hourly: a browser must ask again (a 304 when nothing changed),
		# never show a page it kept from an earlier build.
		Cache-Control no-cache
		-Server
	}
	try_files {path} {path}.html {path}/index.html
	file_server
}
CADDY
if [ -n "$ALIASES" ]; then
  cat >> /etc/caddy/portfolio.caddy <<CADDY

$(echo $ALIASES | sed 's/ /, /g') {
	redir https://$HOST{uri} permanent
}
CADDY
fi
chmod 644 /etc/caddy/portfolio.caddy
cp -a /etc/caddy/Caddyfile "/etc/caddy/Caddyfile.bak-portfolio-$(date +%Y%m%d%H%M%S)"
grep -qx 'import portfolio.caddy' /etc/caddy/Caddyfile || printf '\nimport portfolio.caddy\n' >> /etc/caddy/Caddyfile
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile >/dev/null 2>&1 \
  || { echo "caddy validate failed; nothing reloaded. Its message is not printed (it can quote" >&2
       echo "agent-smith.caddy, which holds the desk login). Restore the backup or inspect on the server." >&2; exit 1; }
systemctl reload caddy
say "live: https://$HOST/"
