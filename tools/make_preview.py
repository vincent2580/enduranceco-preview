#!/usr/bin/env python3
"""Turn a checkout of enduranceco-web into the preview site (stdlib only).

  python3 tools/make_preview.py <site_dir> <source_sha>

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
    'VISTA PREVIA · no es la web publicada · {sha}</div>'
)
RX_ROBOTS = re.compile(r'<meta\b[^>]*\bname\s*=\s*["\']?robots["\']?[^>]*>', re.I)
RX_HEAD = re.compile(r"<head\b[^>]*>", re.I)
RX_BODY = re.compile(r"<body\b[^>]*>", re.I)


def patch_html(text, sha):
    if RX_ROBOTS.search(text):
        text = RX_ROBOTS.sub(ROBOTS_META, text)
    elif RX_HEAD.search(text):
        text = RX_HEAD.sub(lambda m: m.group(0) + "\n" + ROBOTS_META, text, count=1)
    else:
        text = ROBOTS_META + "\n" + text
    banner = BANNER.format(sha=sha[:7])
    if 'id="vista-previa"' not in text:
        if RX_BODY.search(text):
            text = RX_BODY.sub(lambda m: m.group(0) + "\n" + banner, text, count=1)
        else:
            text += "\n" + banner
    return text


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    site, sha = os.path.abspath(sys.argv[1]), sys.argv[2].strip()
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
                    fh.write(patch_html(text, sha))
                pages += 1
    cname = os.path.join(site, "CNAME")
    if os.path.exists(cname):
        os.remove(cname)
    with open(os.path.join(site, "robots.txt"), "w") as fh:
        fh.write("User-agent: *\nDisallow: /\n")
    with open(os.path.join(site, "preview-sha.txt"), "w") as fh:
        fh.write(sha + "\n")
    print(f"make_preview: {pages} pages marked noindex + banner, CNAME removed, robots.txt Disallow: /, sha {sha[:7]}")


if __name__ == "__main__":
    main()
