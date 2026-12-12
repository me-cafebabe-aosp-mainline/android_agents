---
name: work-behind-internet-firewall
description: Work around firewalled or lossy internet when downloading AOSP, LineageOS, git-repo, or GitHub. Use when repo init/sync, git clone, GFW, China mirrors, proxychains, REPO_URL, googlesource is blocked, GitHub HTTPS packet drop, or setting up haproxy to load-balance university mirrors.
---

# Work behind an internet firewall

When `android.googlesource.com`, `gerrit.googlesource.com`, or `github.com` are blocked or lossy (common in mainland China), use university mirrors and SSH. `dl.google.com` and `storage.googleapis.com` can be accessed directly without a proxy. `repo init` / `repo sync` themselves are in `repositories-management`.

Browse AOSP documentation at https://source.android.google.cn instead of https://source.android.com.

## Reach AOSP and GitHub from behind a firewall

1. Prefer using worldwide DNS servers (`1.1.1.1`, `4.2.2.2`, `8.8.8.8`, `9.9.9.9`), and prefer DoH/DoT. GFW injects plain UDP DNS even to those resolvers.
2. CERNET university mirrors often work well over IPv6.
3. Specify a git-repo mirror in the `repo` tool's `REPO_URL` variable for `repo init`:

```
export REPO_URL='https://mirrors.tuna.tsinghua.edu.cn/git/git-repo'
```

   `--repo-url` is the same setting for one invocation.

4. Use a mirror for syncing AOSP and LineageOS repositories. Init against the mirror URL. Keep `--git-lfs --no-clone-bundle`. Keep `-j` modest (Tsinghua suggests 4).

AOSP (Tsinghua uses the dedicated host `aosp.tuna.tsinghua.edu.cn`, same paths as googlesource):

```
repo init -u https://aosp.tuna.tsinghua.edu.cn/platform/manifest -b <tag> --git-lfs --no-clone-bundle
```

LineageOS:

```
repo init -u https://mirrors.tuna.tsinghua.edu.cn/git/lineageOS/LineageOS/android.git -b <branch> --git-lfs --no-clone-bundle
```

An already-inited tree can rerun `repo init -u <mirror URL>` to change the manifest URL.

Some manifests fetch projects from the manifests remote (`fetch=".."`). LineageOS's `github` remote is that kind: those projects follow the URL passed to `-u`. Absolute `fetch` values stay as written (AOSP's `https://android.googlesource.com` remote in a LineageOS tree, or a tree whose `.repo/manifests` already has local commits that changed remotes). Read `<remote fetch=` in `.repo/manifests/default.xml`. Keep local commits on `.repo/manifests`.

`url.insteadOf` can retarget an absolute remote. Put it only in `~/.gitconfig`:

```
git config --global url.https://aosp.tuna.tsinghua.edu.cn/.insteadOf https://android.googlesource.com
```

`--reference <local-mirror>` on `repo init` reuses objects from a nearby AOSP mirror. Tuna `aosp-monthly` is a first-sync tarball of `.repo`; unpack then `repo sync`. Help: `/help/aosp-monthly/`.

5. Prefer using SSH when connecting directly to GitHub. HTTPS drops packets at random. `git@github.com:org/repo.git`, or persist with `url.ssh://git@github.com/.insteadOf https://github.com/` in `~/.gitconfig`. Git LFS objects follow the git remote.
6. Use `proxychains` with a VPN for sites that have no mirror, or for programs that don't allow configuring a mirror. Leave `repo sync` on the mirrors.

## Mirrors

Read that mirror's `/help/` page for paths that differ.

- [mirrors.cernet.edu.cn](https://mirrors.cernet.edu.cn) -- records university mirrors in China; some sites have a mirror for AOSP, LineageOS, git-repo
- [mirrors.tuna.tsinghua.edu.cn](https://mirrors.tuna.tsinghua.edu.cn) -- most reliable and most frequent in syncing upstream, but recently has wait queue. AOSP git is `https://aosp.tuna.tsinghua.edu.cn/` (dedicated host, same paths as googlesource). LineageOS `/git/lineageOS/`, git-repo `/git/git-repo`, plus `/help/AOSP/`, `/help/lineageOS/`, `/help/git-repo/`, `/help/aosp-monthly/`, `/help/github-raw/`, `/help/github-release/`
- [mirrors.bfsu.edu.cn](https://mirrors.bfsu.edu.cn) -- uses Tsinghua as upstream, similar to Tsinghua, but doesn't have wait queue yet. AOSP is the subdir `/git/AOSP/`; LineageOS `/git/lineageOS/`; git-repo `/git/git-repo`
- [mirrors.ustc.edu.cn](https://mirrors.ustc.edu.cn) -- has a rate limit. AOSP root: `/aosp/`
- [gh-proxy.org](https://gh-proxy.org) -- GitHub HTTP proxy (redirects to gh-proxy.com) for a single clone, release, or raw file. It terminates TLS, so the operator can view the decrypted request and response (URL, headers, git pack, file body). Prefer using mirror sites in most cases. University `github-raw` / `github-release` when they carry that project

Tsinghua roots: `https://aosp.tuna.tsinghua.edu.cn/`, `https://mirrors.tuna.tsinghua.edu.cn/git/lineageOS/`, `https://mirrors.tuna.tsinghua.edu.cn/git/git-repo`.

## Load-balance among mirrors (haproxy)

Keep the official hostnames so manifests stay untouched. Point those names at extra loopback addresses, terminate TLS with a local CA, and 302 each git request to a university mirror. Git follows HTTPS redirects, so the pack is fetched from the university; haproxy only picks a backend per request. AOSP mostly tracks tags instead of branches so it's safe to round-robin. LineageOS tracks branches, so backends can be at different commits; pin LineageOS to one mirror.

### Loopback names

Use extra addresses on `lo` so `:22` and `:443` can bind per name without taking over `127.0.0.1`:

```
127.1.0.0  github.com
127.1.0.1  android.googlesource.com
127.1.0.2  gerrit.googlesource.com
```

Issue certs for those three names from a local CA and trust the CA in the system store (`update-ca-certificates`). git then accepts the local TLS.

### haproxy

GitHub SSH is TCP passthrough to several GitHub SSH IPv4 addresses (`dig github.com A`), `leastconn`, small `maxconn` per server. AOSP HTTPS terminates TLS and round-robins to local apache ports (one port per university).

```
defaults
	timeout connect 10s
	timeout client  0
	timeout server  5m

frontend github_ssh
	mode tcp
	bind github.com:22
	default_backend github_ssh_servers

backend github_ssh_servers
	mode tcp
	balance leastconn
	server s0 20.205.243.166:22 maxconn 2
	server s1 140.82.116.4:22 maxconn 2
	server s2 140.82.121.4:22 maxconn 2

frontend aosp_https
	mode http
	bind android.googlesource.com:443 ssl crt /etc/haproxy/certs/android.googlesource.com.pem
	default_backend aosp_https_servers

backend aosp_https_servers
	mode http
	balance roundrobin
	server tuna 127.1.0.1:8001 maxconn 4
	server bfsu 127.1.0.1:8002 maxconn 4
	server ustc 127.1.0.1:8003 maxconn 2
```

`timeout client 0` lets long clones run. `maxconn` keeps each university under its concurrency cap (Tsinghua 503s when `-j` is high). Replace the GitHub IPs when they change.

### apache 302 backends

One `Listen` / vhost per AOSP mirror. An external `RewriteRule` is a 302; concatenate `REQUEST_URI` (it already starts with `/`) onto the mirror root with no extra slash:

```
Listen android.googlesource.com:8001
Listen android.googlesource.com:8002
Listen android.googlesource.com:8003
Listen github.com:443
Listen gerrit.googlesource.com:443

<VirtualHost android.googlesource.com:8001>
	RewriteEngine On
	RewriteRule (.*) https://aosp.tuna.tsinghua.edu.cn%{REQUEST_URI} [L]
</VirtualHost>
<VirtualHost android.googlesource.com:8002>
	RewriteEngine On
	RewriteRule (.*) https://mirrors.bfsu.edu.cn/git/AOSP%{REQUEST_URI} [L]
</VirtualHost>
<VirtualHost android.googlesource.com:8003>
	RewriteEngine On
	RewriteRule (.*) https://mirrors.ustc.edu.cn/aosp%{REQUEST_URI} [L]
</VirtualHost>
```

Pin LineageOS and git-repo to one mirror:

```
<VirtualHost github.com:443>
	SSLEngine on
	SSLCertificateFile /path/to/github.com.crt
	SSLCertificateKeyFile /path/to/github.com.key
	RewriteEngine On
	RewriteRule ^/LineageOS https://mirrors.bfsu.edu.cn/git/lineageOS%{REQUEST_URI} [L,NC]
</VirtualHost>
<VirtualHost gerrit.googlesource.com:443>
	SSLEngine on
	SSLCertificateFile /path/to/gerrit.googlesource.com.crt
	SSLCertificateKeyFile /path/to/gerrit.googlesource.com.key
	RewriteEngine On
	RewriteRule ^/git-repo https://mirrors.bfsu.edu.cn/git%{REQUEST_URI} [L,NC]
</VirtualHost>
```

Other GitHub HTTPS paths are unmirrored; use SSH (`github.com:22` through haproxy) for those.
