# Secure Scuttlebutt (go-ssb) over Yggdrasil

This guide is for connecting **peer-to-peer** Secure Scuttlebutt nodes using **go-ssb**
over **Yggdrasil IPv6**, without any rooms/pubs.

You need:
- a working Yggdrasil IP (IPv6)
- `go-sbot` running
- `sbotcli` installed

---

## 1) Install go-ssb

```sh
git clone https://github.com/ssbc/go-ssb
cd go-ssb
go install ./cmd/go-sbot
go install ./cmd/sbotcli
````

Verify:

```sh
which go-sbot sbotcli
```

---

## 2) First run: create identity + config

Start your node:

```sh
go-sbot
```

Leave it running.

On first run it should create:

* `~/.ssb-go/config.toml`
* `~/.ssb-go/secret`
* `~/.ssb-go/socket`

Check:

```sh
ls -la ~/.ssb-go/
```

---

## 3) IMPORTANT: Fix `~` paths in sbotcli config (common problem)

If `sbotcli whoami` or `sbotcli log` produce an error like

```
level=warn client="unix-path based init failed" err="ssbClient: failed to open unix path \"~/.ssb-go/socket\""
level=error run-failure="open ~/.ssb-go/secret: no such file or directory"
```

then Go did not expand the config option that contains tilde.

At least my build today did **NOT expand `~`** inside `~/.ssb-go/config.toml`.

Edit:

```sh
nano ~/.ssb-go/config.toml
```

Find the `[sbotcli]` section and set **absolute paths**:

```toml
[sbotcli]
key = "/home/YOURUSER/.ssb-go/secret"
unixsock = "/home/YOURUSER/.ssb-go/socket"
```

(Replace `YOURUSER` with your username.)

If you needed this fix, stop `go-sbot` and restart it.

Now test:

```sh
sbotcli call whoami
```

It should output your feed ID, like:

`@BASE64...=.ed25519`

If it still fails, check:

```sh
ls -la /home/YOURUSER/.ssb-go/
```

---

## 4) Make go-sbot listen on your Yggdrasil IP (recommended)

By default `go-sbot` often listens on all interfaces (`:8008`).

It is better to bind only to your Yggdrasil IPv6.

First find your Yggdrasil IPv6:

```sh
ip -6 addr show dev rat0
```

Edit config:

```sh
nano ~/.ssb-go/config.toml
```

In `[go-sbot]` set:

```toml
lis = "[YOUR_YGG_IPV6]:8008"
```

Restart `go-sbot` afterwards.

Check it listens:

```sh
netstat -anp | grep 8008
```

---

## 5) Exchange info with your friend

Each peer should run:

```sh
sbotcli call whoami
```

Share **two things** with each other:

1. Your **Yggdrasil IPv6**
2. Your **SSB feed ID**, like:
   `@BASE64...=.ed25519`

---

## 6) Add your friend (connect + follow)

IMPORTANT:

* **Connect** makes a network connection.
* **Follow** (contact publish) makes you "want" their feed and allows proper replication/auth.
* If you can connect but you see `access denied` in go-sbot logs, it usually means the other side has not followed you yet.

### 6.1 Connect

You need a *multiserver address*:

Format:

```
net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_SHS_KEY
```

Where:

* FRIEND_YGG_IPV6 = your friend's Yggdrasil IPv6
* port = 8008 (or whatever they used in `lis`)
* FRIEND_SHS_KEY = the base64 key part of their feed id
  (remove leading `@` and remove `.ed25519`)

Example:

Friend feed id:
`@abcDEF123...=.ed25519`

Then FRIEND_SHS_KEY is:
`abcDEF123...=`

Connect:

```sh
sbotcli connect "net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_SHS_KEY"
```

Example:

```sh
sbotcli connect "net:[200:aaaa:bbbb:cccc::1]:8008~shs:abcDEF123...="
```

### 6.2 Follow

Replace FRIEND_FEED_ID with your friend's id:

```sh
sbotcli publish contact --following FRIEND_FEED_ID
```

Example:

```sh
sbotcli publish contact --following @abcDEF123...=.ed25519
```

### 6.3 Tell your friend to follow YOU back (very important)

If you only follow them, but they do not follow you back, you might see errors in go-sbot like:

```
err="nope - access denied"
```

So send them your info and make sure they do:

```sh
sbotcli connect "net:[YOUR_YGG_IPV6]:8008~shs:YOUR_BASE64_KEY="
sbotcli publish contact --following YOUR_FEED_ID
```

---

## 7) Publish a message

```sh
sbotcli publish post "hello from yggdrasil"
```

Tip: include time for testing:

```sh
sbotcli publish post "test post at $(date -Is)"
```

---

## 8) Read your local log / timeline

This prints what you have stored locally (can be big output):

```sh
sbotcli log
```

Tip:

```sh
sbotcli log | less
```

Or quickly show last lines:

```sh
sbotcli log | tail -n 200
```

---

## 9) Read "who wrote what" (simple timeline tools)

go-ssb does not yet provide a nice "social timeline" view in sbotcli like GUI clients,
but you can still inspect the log with basic CLI tools.

### 9.1 Show your own messages only

```sh
MYID="$(sbotcli call whoami | sed -n 's/.*"id":[[:space:]]*"\([^"]*\)".*/\1/p')"
sbotcli log | grep -F "$MYID" | less
```

### 9.2 Show messages from a specific friend

Replace FRIEND_ID:

```sh
FRIEND_ID='@abcDEF123...=.ed25519'
sbotcli log | grep -F "$FRIEND_ID" | tail -n 100
```

### 9.3 Show last "authors" you received (quick view)

This tries to extract feed IDs from your log output and list them:

```sh
sbotcli log \
  | grep -oE '@[A-Za-z0-9+/=]+\.ed25519' \
  | tail -n 200 \
  | sort | uniq -c | sort -nr
```

This gives a rough idea of who is appearing in your local log recently.

---

## 10) Post images (blobs) and share them

In SSB you usually share images as **blobs**.
A blob is addressed by a hash reference that looks like:

```
&BASE64...=.sha256
```

### 10.1 Add an image as a blob

Example:

```sh
sbotcli blobs add ./photo.jpg
```

It should print a blob reference (`&...=.sha256`).

Save it into a variable:

```sh
BLOB="$(sbotcli blobs add ./photo.jpg | tail -n1)"
echo "$BLOB"
```

### 10.2 Publish a post with the image attached

The clean way is to publish a **raw** message that includes a `mentions` field.

#### JPEG example

```sh
BLOB="$(sbotcli blobs add ./photo.jpg | tail -n1)"

cat <<EOF | sbotcli publish raw
{
  "type": "post",
  "text": "photo.jpg",
  "mentions": [
    {
      "link": "$BLOB",
      "name": "photo.jpg",
      "type": "image/jpeg"
    }
  ]
}
EOF
```

#### PNG example

```sh
BLOB="$(sbotcli blobs add ./image.png | tail -n1)"

cat <<EOF | sbotcli publish raw
{
  "type": "post",
  "text": "image.png",
  "mentions": [
    {
      "link": "$BLOB",
      "name": "image.png",
      "type": "image/png"
    }
  ]
}
EOF
```

### 10.3 Find blob references in your log (images or other files)

```sh
sbotcli log | grep -oE '&[A-Za-z0-9+/=]+\.sha256' | tail -n 50
```

### 10.4 Download a blob by reference

Replace `&THE_BLOB_REF=.sha256`:

```sh
sbotcli blobs get '&THE_BLOB_REF=.sha256' > out.bin
```

For an image you can save it as `.jpg` or `.png`, for example:

```sh
sbotcli blobs get '&THE_BLOB_REF=.sha256' > out.jpg
```

---

## 11) Script: generate commands to give to the other party

This script prints the exact commands your friend should run
to **connect to you** and **follow you**.

It automatically:

* reads your Yggdrasil IPv6 from an interface (set `YGG_IFACE`)
* reads your feed ID from `sbotcli call whoami`
* prints `sbotcli connect ...` and `sbotcli publish contact --following ...`

Save as: `gen-my-ssb-commands.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail

# ---- config ----
YGG_IFACE="rat0"      # <-- set your yggdrasil interface name here
PORT="8008"           # go-sbot listen port
# ----------------

die() { echo "error: $*" >&2; exit 1; }

need_cmd() { command -v "$1" >/dev/null 2>&1 || die "missing command: $1"; }

need_cmd sbotcli
need_cmd ip

# 1) Get global IPv6 from the Yggdrasil interface
YGG_IP="$(ip -6 -o addr show dev "$YGG_IFACE" scope global \
  | awk '{print $4}' | head -n1 | cut -d/ -f1)"

[[ -n "${YGG_IP:-}" ]] || die "could not find a global IPv6 on interface '$YGG_IFACE'"

# 2) Get our feed ID from sbotcli (JSON output)
WHOAMI_JSON="$(sbotcli call whoami 2>/dev/null || true)"
[[ -n "${WHOAMI_JSON:-}" ]] || die "sbotcli call whoami failed (is go-sbot running and sbotcli configured?)"

# Parse the id field without requiring jq
FEED_ID="$(printf '%s\n' "$WHOAMI_JSON" \
  | tr -d '\n' \
  | sed -n 's/.*"id":[[:space:]]*"\([^"]*\)".*/\1/p')"

[[ -n "${FEED_ID:-}" ]] || die "could not parse feed id from whoami output"

# 3) Convert feed id to SHS key (strip leading @ and trailing .ed25519)
SHS_KEY="${FEED_ID#@}"
SHS_KEY="${SHS_KEY%.ed25519}"

cat <<EOF
# Give these commands to the OTHER person (run in this order):

sbotcli connect "net:[${YGG_IP}]:${PORT}~shs:${SHS_KEY}"
sbotcli publish contact --following ${FEED_ID}

# (Info)
# Your Yggdrasil IPv6: ${YGG_IP}
# Your feed ID:        ${FEED_ID}
EOF
```

Usage:

```sh
chmod +x gen-my-ssb-commands.sh
./gen-my-ssb-commands.sh
```

---

## Troubleshooting

### A) `open ~/.ssb-go/secret: no such file or directory`

Most likely `~` is NOT expanded.

Fix absolute paths in `[sbotcli]`:

```toml
key = "/home/YOURUSER/.ssb-go/secret"
unixsock = "/home/YOURUSER/.ssb-go/socket"
```

### B) Connected, but go-sbot logs show `access denied`

If you see something like:

```
conn=mkHandler err="nope - access denied"
```

Then the other side is refusing replication/auth.

Fix: make sure BOTH sides follow each other:

```sh
sbotcli publish contact --following @THE_OTHER_PERSON....ed25519
```

Then reconnect:

```sh
sbotcli connect "net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_BASE64="
```

### C) Connection works but no replication happens

go-ssb currently does not "constantly dial friends".
Replication happens when you connect (or they connect to you).

So run:

```sh
sbotcli connect "net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_SHS_KEY"
```

### D) Port not reachable

Make sure friend listens on Ygg IP:

```toml
lis = "[FRIEND_YGG_IPV6]:8008"
```

and check firewall rules.

---

## Minimal “two peer test” checklist

On BOTH peers:

1. Start sbot:

```sh
go-sbot
```

2. Fix `[sbotcli]` absolute paths (if needed)

3. Get feed id:

```sh
sbotcli call whoami
```

4. Follow each other:

```sh
sbotcli publish contact --following @FRIEND....ed25519
```

5. Connect:

```sh
sbotcli connect "net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_BASE64="
```

6. Post and verify:

```sh
sbotcli publish post "test post"
sbotcli log | tail -n 200
```

Have fun 🙂

