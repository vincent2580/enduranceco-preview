#!/usr/bin/env python3
"""Turn a checkout of enduranceco-web into the preview site (stdlib only).

  python3 tools/make_preview.py <site_dir> <source_sha>
  python3 tools/make_preview.py <site_dir> <source_sha> --prefix /alejandro --label "de Alejandro"

--prefix: the copy will be served under that folder (e.g. https://preview.enduranceco.es/alejandro/), so every
root-absolute link (href="/…", src="/…", srcset, url(/…)) in the HTML is rewritten to start with the prefix.
--label: extra words for the banner («VISTA PREVIA de Alejandro · …»).
--hide-banner: keep the banner in the HTML (with the commit, for reference) but do not show it on screen
  (Alejandro, 28 dic 2026: it covered content on his preview). The pages stay noindex either way.

- every HTML page: <meta name="robots" content="noindex,nofollow"> (replaces an existing robots meta or adds one)
  and a small fixed banner «VISTA PREVIA · no es la web publicada · <sha>» right after <body>
- robots.txt -> Disallow: /   (nothing of the preview may be indexed)
- CNAME removed (the preview domain is set in the preview repo's Pages settings, not by a file)
- preview-sha.txt = the source commit (the workflow reads it back to skip a SHA that is already live)
"""
import os
import re
import sys

ROBOTS_META = '<meta name="robots" content="noindex,nofollow">'
BANNER = (
    '<div id="vista-previa" role="note" aria-label="Vista previa" style="position:fixed;left:50%;bottom:12px;'
    'transform:translateX(-50%);z-index:2147483647;pointer-events:none;max-width:calc(100vw - 24px);'
    'font:600 13px/1.3 system-ui,-apple-system,Segoe UI,sans-serif;color:#8A4B00;background:#FFF3DA;'
    'border:1.5px dashed #E2A23B;border-radius:999px;padding:6px 14px;box-shadow:0 6px 18px -8px rgba(11,18,32,.45);'
    'white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'
    'VISTA PREVIA{label} · no es la web publicada · {sha}</div>'
)
RX_ROBOTS = re.compile(r'<meta\b[^>]*\bname\s*=\s*["\']?robots["\']?[^>]*>', re.I)
RX_HEAD = re.compile(r"<head\b[^>]*>", re.I)
RX_BODY = re.compile(r"<body\b[^>]*>", re.I)
# root-absolute URLs in attributes and inline CSS ("/x", not "//host")
RX_ATTR = re.compile(r'(\b(?:href|src|action|poster|data-src)\s*=\s*["\'])/(?!/)', re.I)
RX_SRCSET = re.compile(r'(\bsrcset\s*=\s*)(["\'])(.*?)\2', re.I | re.S)
RX_CSSURL = re.compile(r'(url\(\s*["\']?)/(?!/)', re.I)


def add_prefix(text, prefix):
    text = RX_ATTR.sub(lambda m: m.group(1) + prefix + "/", text)
    text = RX_CSSURL.sub(lambda m: m.group(1) + prefix + "/", text)

    def fix_srcset(m):
        parts = []
        for item in m.group(3).split(","):
            lead = item[: len(item) - len(item.lstrip())]
            body = item.lstrip()
            if body.startswith("/") and not body.startswith("//"):
                body = prefix + body
            parts.append(lead + body)
        return m.group(1) + m.group(2) + ",".join(parts) + m.group(2)

    return RX_SRCSET.sub(fix_srcset, text)


def patch_html(text, sha, prefix="", label="", hide=False):
    if prefix:
        text = add_prefix(text, prefix)
    if RX_ROBOTS.search(text):
        text = RX_ROBOTS.sub(ROBOTS_META, text)
    elif RX_HEAD.search(text):
        text = RX_HEAD.sub(lambda m: m.group(0) + "\n" + ROBOTS_META, text, count=1)
    else:
        text = ROBOTS_META + "\n" + text
    banner = BANNER.format(sha=sha[:7], label=(" " + label) if label else "")
    if hide:
        banner = banner.replace('style="position:fixed;', 'hidden style="display:none;position:fixed;', 1)
    if 'id="vista-previa"' not in text:
        if RX_BODY.search(text):
            text = RX_BODY.sub(lambda m: m.group(0) + "\n" + banner, text, count=1)
        else:
            text += "\n" + banner
    return text


def main():
    args = sys.argv[1:]
    hide = "--hide-banner" in args
    if hide:
        args.remove("--hide-banner")
    opts = {"--prefix": "", "--label": ""}
    for k in list(opts):
        if k in args:
            i = args.index(k)
            if i + 1 >= len(args):
                sys.exit(__doc__)
            opts[k] = args[i + 1]
            del args[i : i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    prefix, label = opts["--prefix"].rstrip("/"), opts["--label"]
    if prefix and not re.fullmatch(r"/[a-z0-9-]+", prefix):
        sys.exit(f"bad prefix: {prefix!r}")
    site, sha = os.path.abspath(args[0]), args[1].strip()
    if not re.fullmatch(r"[0-9a-f]{7,40}", sha):
        sys.exit(f"bad sha: {sha!r}")
    pages = 0
    for dirpath, dirnames, filenames in os.walk(site):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            if name.lower().endswith((".html", ".htm")):
                p = os.path.join(dirpath, name)
                with open(p, encoding="utf-8", errors="surrogateescape") as fh:
                    text = fh.read()
                with open(p, "w", encoding="utf-8", errors="surrogateescape") as fh:
                    fh.write(patch_html(text, sha, prefix, label, hide))
                pages += 1
    cname = os.path.join(site, "CNAME")
    if os.path.exists(cname):
        os.remove(cname)
    with open(os.path.join(site, "robots.txt"), "w") as fh:
        fh.write("User-agent: *\nDisallow: /\n")
    with open(os.path.join(site, "preview-sha.txt"), "w") as fh:
        fh.write(sha + "\n")
    print(f"make_preview{(' ' + prefix) if prefix else ''}: {pages} pages marked noindex + banner, CNAME removed, robots.txt Disallow: /, sha {sha[:7]}")


if __name__ == "__main__":
    main()
