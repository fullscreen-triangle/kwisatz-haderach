#!/usr/bin/env bash
#
# The public portfolio on server-2: static files built hourly from public data, served by
# Caddy with no reverse_proxy, so the public address has no route to the desk. Idempotent.
#
# From the laptop:
#     scp tools/portfolio/{build.py,site.toml,style.css} olduvai:/root/portfolio-upload/
#     ssh olduvai 'bash -s' < deploy/server2-portfolio.sh
#
# Isolation, deliberately:
#   - the builder runs as its own user `portfolio` (not smith); systemd also makes the desk's
#     state and code, /root and /etc/caddy inaccessible to it.
#   - it reads GitHub anonymously (build.py ignores every git config and credential helper),
#     so it can only ever see what is already public.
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

for f in build.py site.toml style.css; do [ -f "$UP/$f" ] || { echo "missing $UP/$f" >&2; exit 1; }; done
id "$U" >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin $U
install -d -m 755 -o root -g root "$APP"
install -m 644 -o root -g root "$UP/build.py" "$UP/site.toml" "$UP/style.css" "$APP/"
install -d -m 755 -o $U -g $U "$WWW"
install -d -m 700 -o $U -g $U "$STATE"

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
say "first build (the first clone takes a minute or two)"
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
	header {
		Content-Security-Policy "default-src 'none'; style-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
		X-Content-Type-Options nosniff
		Referrer-Policy no-referrer
		-Server
	}
	@feed path /feed.xml
	header @feed Content-Type "application/atom+xml; charset=utf-8"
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
