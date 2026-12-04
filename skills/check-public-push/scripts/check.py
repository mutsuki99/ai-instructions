#!/usr/bin/env python3
"""Scan the commits about to be published on this repository's main."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit


MAIN = "refs/heads/main"
POLICY_PATH = "policy/checks.json"
OID = re.compile(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})")
INTERNAL_PROJECT_RULE = "公開リポジトリに社内プロジェクト情報を含めない"
PUBLIC_BOT_EMAIL = "codex@openai.com"  # Published in local/repo-maintenance.md.
CLAUDE_COAUTHOR_TRAILER = """
Co-authored-by: Claude <noreply@anthropic.com>
""".strip()
CLAUDE_COAUTHOR_LINES = {CLAUDE_COAUTHOR_TRAILER, f"- `{CLAUDE_COAUTHOR_TRAILER}`"}
INDICATORS = {
    "local-path": re.compile(r"(?<![\w$~])/(?:Users|home)/[\w.-]+", re.I),
    "private-ip": re.compile(
        r"(?<![\d.])(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168)"
        r"\.\d{1,3}\.\d{1,3}(?![\d.])"
    ),
    "internal-host": re.compile(
        r"\bhttps?://(?:[\w-]+\.)+(?:internal|intranet|corp|lan|local)(?![\w.-])", re.I
    ),
    "email": re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"),
}
RISKY_NAME = re.compile(
    r"(?:^|/)(?:\.env(?:$|\.(?!example$|sample$|template$))|\.netrc$|\.npmrc$|"
    r"\.aws/(?:credentials|config)$|id_(?:rsa|ed25519|ecdsa)$|[^/]+\.(?:key|p12|pfx|jks|pem)$)",
    re.I,
)
OPAQUE_SUFFIXES = {
    ".7z", ".dmg", ".docx", ".gif", ".gz", ".heic", ".jpeg", ".jpg", ".pdf", ".png",
    ".pptx", ".rar", ".tar", ".webp", ".xlsx", ".xz", ".zip",
}


class Incomplete(Exception):
    pass


def run(args, error, **kwargs):
    result = subprocess.run(args, capture_output=True, timeout=60, **kwargs)
    if result.returncode:
        raise Incomplete(error)
    return result.stdout


def git(*args):
    return run(
        ["git", "--no-replace-objects", "--no-lazy-fetch", *args],
        f"Git の {args[2] if args[0] == '-c' else args[0]} を確認できません。",
    )


def object_id(value):
    if not OID.fullmatch(value):
        raise Incomplete("Git が返したオブジェクト ID を確認できません。")
    return value.decode("ascii")


def publication_target(remote, public_url):
    public = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+?)(?:\.git)?/?", public_url)
    if not public:
        raise Incomplete("運用文書の GitHub 公開先を指定してください。")
    urls = git("remote", "get-url", "--push", "--all", "--", remote).decode().splitlines()
    if len(urls) != 1:
        raise Incomplete("push URL を一意に特定できません。")

    url = urls[0]
    scp = re.fullmatch(r"git@([\w.-]+):([\w./-]+)", url)
    parsed = urlsplit(url)
    if scp:
        host, path = scp.groups()
    elif parsed.scheme == "ssh" and parsed.username == "git" and not parsed.password:
        host, path = parsed.hostname, parsed.path
    elif parsed.scheme == "https" and parsed.netloc == "github.com":
        host, path = "github.com", parsed.path
    else:
        raise Incomplete("push URL が運用文書の GitHub 公開先と一致しません。")

    if path.strip("/").removesuffix(".git").casefold() != public[1].casefold():
        raise Incomplete("push URL が運用文書の GitHub 公開先と一致しません。")
    if parsed.scheme != "https":
        if not host or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", host):
            raise Incomplete("push URL の SSH ホストを確認できません。")
        config = run(["ssh", "-G", "-l", "git", host], "SSH ホストの設定を確認できません。")
        if not any(line in {b"hostname github.com", b"hostname ssh.github.com"}
                   for line in config.splitlines()):
            raise Incomplete("push URL の SSH ホストが GitHub を指していません。")
    return url


def snapshot(remote, public_url):
    push_url = publication_target(remote, public_url)
    # Resolve the public ref without changing local refs or relying on origin/main.
    if git("ls-remote", "--get-url", "--", public_url).strip() != public_url.encode():
        raise Incomplete("公開先の参照照会用 URL が Git 設定で書き換えられています。")
    advertised = git("-c", "http.followRedirects=false", "ls-remote", "--exit-code",
                     "--refs", "--", public_url, MAIN).split()
    if len(advertised) != 2 or advertised[1] != MAIN.encode():
        raise Incomplete("公開先の main を一意に特定できません。")
    base = object_id(advertised[0])
    tip = object_id(git("rev-parse", "--verify", f"{MAIN}^{{commit}}").strip())
    return push_url, base, tip


def published_policy(base):
    text = git("show", f"{base}:{POLICY_PATH}").decode()
    policy = json.loads(text)
    for rule in policy["forbidden_patterns"]:
        if rule["name"] == INTERNAL_PROJECT_RULE and rule["patterns"]:
            return [term.casefold() for term in rule["patterns"]], set(text.splitlines())
    raise Incomplete("公開済みの禁止パターン設定を確認できません。")


def changed_entries(commit):
    parents = git("rev-list", "--parents", "-n", "1", commit).decode().split()[1:]
    revisions = [parents[0], commit] if parents else ["--root", commit]
    raw = git("diff-tree", "--no-commit-id", "--no-abbrev", "--no-renames",
              "-r", "--raw", "-z", "--diff-filter=ACMT", "--ignore-submodules=none", *revisions)
    fields = iter(raw.split(b"\0")[:-1])
    for header, path in zip(fields, fields, strict=True):
        _, mode, _, oid, _ = header.split()
        yield mode, object_id(oid), path


def findings(text, terms, published_lines, *, is_path=False):
    for number, line in enumerate(text.splitlines(), 1):
        if line not in published_lines and any(term in line.casefold() for term in terms):
            yield "internal-project", number
        for label, pattern in INDICATORS.items():
            matches = pattern.findall(line)
            if label == "email":
                if not is_path and line.strip() in CLAUDE_COAUTHOR_LINES:
                    continue
                matches = [value for value in matches if value.lower() != PUBLIC_BOT_EMAIL
                           and not value.lower().endswith("@users.noreply.github.com")]
            if matches:
                yield label, number


def gitleaks(data, cwd):
    env = dict(os.environ, GITLEAKS_CONFIG_TOML="[extend]\nuseDefault = true\n")
    env.pop("GITLEAKS_CONFIG", None)
    result = subprocess.run(
        ["gitleaks", "stdin", "--redact=100", "--no-banner", "--ignore-gitleaks-allow",
         "--log-level=error", "--exit-code=10", "--report-format=json", "--report-path=-"],
        input=data, cwd=cwd, env=env, capture_output=True, timeout=60,
    )
    if result.returncode == 0:
        return []
    if result.returncode != 10:
        raise Incomplete("Gitleaks の走査が失敗しました。")
    report = json.loads(result.stdout)
    if not report:
        raise Incomplete("Gitleaks の検出結果を読み取れません。")
    return [int(item["StartLine"]) for item in report]


def scan_text(location, text, terms, cwd, published_lines=(), *, is_path=False):
    matches = set(findings(text, terms, published_lines, is_path=is_path))
    matches.update(("gitleaks", line) for line in gitleaks(text.encode(), cwd))
    for kind, line in sorted(matches):
        print(f"候補 {location} line={line} kind={kind}")
    return len(matches)


def scan_data(location, data, terms, cwd, published_lines=(), *, is_path=False):
    if b"\0" not in data and not data.startswith(b"version https://git-lfs.github.com/spec/v1"):
        try:
            text = data.decode()
        except UnicodeDecodeError:
            pass
        else:
            return scan_text(location, text, terms, cwd, published_lines, is_path=is_path)
    print(f"候補 {location} kind=manual-content-review")
    return 1


def scan_range(base, tip, cwd):
    terms, policy_lines = published_policy(base)
    commits = git("rev-list", "--reverse", "--topo-order", f"{base}..{tip}").splitlines()
    seen = set()
    count = 0
    for commit_id in commits:
        commit = object_id(commit_id)
        metadata = git("cat-file", "commit", commit)
        count += scan_data(f"commit={commit} source=metadata", metadata, terms, cwd)
        for mode, oid, path in changed_entries(commit):
            if (mode, oid, path) in seen:
                continue
            seen.add((mode, oid, path))
            locator = f"commit={commit} object={oid}"
            count += scan_data(f"{locator} source=path", path, terms, cwd, is_path=True)
            name = os.fsdecode(path)
            if RISKY_NAME.search(name):
                print(f"候補 {locator} source=path kind=sensitive-file")
                count += 1
            opaque = mode == b"160000" or (
                mode != b"120000" and Path(name).suffix.lower() in OPAQUE_SUFFIXES
            )
            data = b"\0" if opaque else git("cat-file", "blob", oid)
            # The policy already publishes its own literal terms. Only its unchanged
            # lines are exempt from that rule; credentials and all other rules still run.
            public = policy_lines if name == POLICY_PATH else ()
            count += scan_data(f"{locator} source=blob", data, terms, cwd, public)
    return len(commits), len(seen), count


def main(remote, public_url):
    original = snapshot(remote, public_url)
    _, base, tip = original
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise Incomplete("履歴が浅いため、公開される全コミットを確認できません。")
    try:
        git("merge-base", "--is-ancestor", base, tip)
    except Incomplete:
        raise Incomplete("公開 main のコミットが手元にないか、ローカル main の祖先ではありません。") from None
    print(f"公開先 main={base} ローカル main={tip}", flush=True)
    if base == tip:
        print("公開差分なし")
        return 0

    if not shutil.which("gitleaks"):
        raise Incomplete("Gitleaks が見つかりません。")
    version = run(["gitleaks", "version"], "Gitleaks のバージョンを確認できません。")
    if not re.fullmatch(rb"\d+\.\d+\.\d+\s*", version):
        raise Incomplete("Gitleaks のバージョンを確認できません。")
    print(f"Gitleaks {version.decode().strip()}", flush=True)
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    work = root / "tmp"
    if work.is_symlink():
        raise Incomplete("一時作業領域がリポジトリ外を指す可能性があります。")
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="public-push-", dir=work) as cwd:
        commits, versions, candidates = scan_range(base, tip, cwd)
    if snapshot(remote, public_url) != original:
        raise Incomplete("スキャン中に push 先または main が変わりました。")
    print(f"走査完了 コミット={commits} パスとファイル版={versions} 候補={candidates}")
    return 1 if candidates else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("使い方: python3 check.py <push-remote> <public-github-url>", file=sys.stderr)
        sys.exit(2)
    try:
        sys.exit(main(*sys.argv[1:]))
    except Incomplete as error:
        print(f"保留 {error}", file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
        print("保留 必要なコマンド、履歴、または検出結果を確認できません。", file=sys.stderr)
    sys.exit(2)
