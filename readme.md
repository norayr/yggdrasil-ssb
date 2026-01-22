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

then go did not expand the config option that contains tilda.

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

If you needed this fix, stop `go-sbot`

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

## 4) Make go-sbot listen on your Yggdrasil IP (optional)

For me by default `go-sbot` listens on all interfaces.

Edit:

```sh
nano ~/.ssb-go/config.toml
```

In `[go-sbot]` set:

```toml
lis = "[YOUR_YGG_IPV6]:8008"
```

Example:

```toml
lis = "[200:xxxx:yyyy:....]:8008"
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

## 6) Follow your friend

Replace FRIEND_FEED_ID with your friend's id:

```sh
sbotcli publish contact --following FRIEND_FEED_ID
```

Example:

```sh
sbotcli publish contact --following @abcDEF123...=.ed25519
```

---

## 7) Connect to your friend over Yggdrasil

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

---

## 8) Publish a message

```sh
sbotcli publish post "hello from yggdrasil"
```

---

## 9) Read your local log / timeline

This prints what you have stored locally:

```sh
sbotcli log
```

Tip:

```sh
sbotcli log | less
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

### B) Connection works but no replication happens

go-ssb currently does not "constantly dial friends".
Replication happens when you connect (or they connect to you).

So run:

```sh
sbotcli connect "net:[FRIEND_YGG_IPV6]:8008~shs:FRIEND_SHS_KEY"
```

### C) Port not reachable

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
sbotcli log | less
```

Have fun 🙂

