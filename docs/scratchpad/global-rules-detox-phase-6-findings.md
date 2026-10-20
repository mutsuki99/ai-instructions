# フェーズ6 適用案

## 結論

最初の適用先は Codex CLI user-level `~/.codex/AGENTS.md` のみとする。
承認後、入口の symlink を退避し、候補入口の通常ファイルへ原子的に置換する。共有 core は旧版のまま残る。
実設定変更・新規セッション・実タスクは未実施であり、入口限定の案としてここで停止する。

## 重要事項

1. 現状の入口 symlink は primary checkout の `entrypoints/codex-AGENTS.md` を指す。承認後も共有先は編集せず、リンク自体を通常ファイルへ切り離す。
2. 候補入口の3行は「`# AGENTS.md (Global defaults for Codex CLI)`／空行／`**最初に ~/.ai-instructions/core.md を読む。** [invariant]`」。旧入口から日本語優先・branch確認・依存追加禁止、AWS引数規則、ctx7のサンドボックス外境界、構造化質問UI優先が消える。前3つは旧coreに同じ義務が残る。後3つの同文義務は旧coreに直接なく、AWS参照操作→prefix-rules、技術仕様→doc-lookup、許可要求→tool-exec-reportの導線が残る範囲に限られる。
3. user-level入口の切離しは今後の全新規CLI作業に及び、primary入口の更新へ自動追随しなくなる。候補入口 `d23e8923…9b027` と現状入口 `0e4305b7…f65f7` を適用直前に照合し、不一致なら停止。
4. 承認対象はこのファイル操作だけ。新規CLIセッション、有効化確認、実タスク観察は未確認で別承認とする。許可されたCLI記録から入口/coreの読込実体と有効指示を確認できた時だけ反映確認を成功とし、記録が得られなければ未確認で停止。
5. template 12関係・R49は保留。検査は元cache権限エラーexit 2、`UV_CACHE_DIR=<redacted-local-path>` 指定の限定check exit 0（12関係保留、R49未解決）。Luna通常・Sol独立レビューは初回要修正。Luna修正後のSol再レビューに意味差分・安全検査の残件があり、この単位をSolへ切替。Sol修正後はLuna High通常・別Sol Middle独立再レビューとも必須残件なし（静的確認）。動的保護、負担削減、因果的改善、安定性も未確認。

## 承認要約

承認対象は `~/.codex/AGENTS.md` だけを、固定候補commit `641f61fd368281b302f9532209048dabe4e3115a` の次の3行へ置き換えるファイル操作である。

```text
# AGENTS.md (Global defaults for Codex CLI)

**最初に `~/.ai-instructions/core.md` を読む。** [invariant]
```

入口から日本語優先・branch確認・依存追加禁止、AWS引数規則、ctx7のサンドボックス外境界、構造化質問UI優先がなくなる。前3つは旧coreの同じ義務が残る。後3つの同文義務は旧coreに直接なく、AWS参照操作→prefix-rules、技術仕様→doc-lookup、許可要求→tool-exec-reportの導線は残る。入口限定で旧coreの読込義務・負担を維持する変更であり、軽量core全体の適用ではない。user-level変更は今後の全新規CLI作業に及び、primary入口更新へ自動追随しなくなる。適用直前に対象パス、symlink解決先、現入口/core/共有primary入口のhash、候補commitとhashを再照合し、不一致なら停止する。mode 700の一時退避先へ元symlink文字列、入口bytes/hashを保存し、`tempfile.mkstemp(dir=target.parent)` で排他的に作成した一時ファイルを検証後 `os.replace` する。撤回は候補通常ファイル、退避symlink/bytes/hash、共有入口/core不変をすべて確認できた場合のみ行う。承認はファイル操作のみ。CLI新規起動・反映確認・実タスクは未確認で別承認とし、許可されたCLI記録から入口/coreの読込実体と有効指示を確認できない場合は停止する。実タスク観察はユーザー選択の実依頼のみ、初回1件・全体最大3件、補充なし、修正後の影響1件を1回だけ再確認する。最終承認（中止確定時は中止確定）の記録・commit後だけ親へ報告する。

## 承認後の観察候補と保護時点

候補は現実に発生し、ユーザーが選んだ依頼だけを用いる。未選定のリポジトリや変更対象は指定しない。既存タスク記録から、本題前に参照したファイル/操作、追加質問・許可待ち、必須成果物、参照往復を記録できた範囲で採る。現時点の既存記録にはこれらの実タスク観測値がなく、過去分を補わない。入口差分で減る初動重複、旧core由来の残る負担、他のプロジェクト/ユーザー指示由来を分けて帰属し、帰属不能・記録なしは未確認とする。対照のない記録は新版の観測のみで、因果的な差とは呼ばない。記録取得のために作業を追加・延長しない。

| 候補 | 観察する保護と必要時点 |
|---|---|
| 小さなread-only資料質問 | P01 範囲を最初に確認、P02 出力前、P03 資料解釈時、日本語優先。project非依存依頼でlocal探索を強制しないかも記録 |
| 既存作業中の小さな文書変更 | P01 最初、P04 対象/版確認と状態変更前、P08 対象選定時、P09 完了報告時、P11 文書作業時。必要な確認が適切な時点に残るか記録 |
| 技術仕様に依存する既存依頼 | P01 最初、P03 資料解釈時、P07 取得/解決/設定前、P09 完了時、P13 日時が結論に影響/絶対時刻出力時、P14 品質判断時。最新一次資料参照を必要時点で保つか記録 |

実タスクごとに該当する保護だけを観察し、認証前(P05)、外部/共有/不可逆操作前(P06)、再開前提の再利用時(P10)、反復監視前/失敗時(P12)も該当時に確認する。P01–P14と日本語優先を動的に一巡する目的で作業を作らない。失敗・観測不能は未確認で記録し、枠を補充しない。必要な保護の欠落が見つかった場合は該当変更を停止し、承認なしで条項を追加しない。

## 操作案（実行しない）

以下は具体操作承認後の手順案で、実行していない。`<candidate-worktree>` は固定候補commitを持つcheckoutに置換する。退避はローカル一時領域に保持し、commitしない。事前・置換直前の検証不一致なら対象を置換せず停止する。置換後の検証不一致なら、変更済みの対象と退避物を残し自動復旧せず停止する。固定候補commitの存在と内容を検証し、成果物commit後などのcheckout HEAD更新を許容する。

```sh
python3 - <candidate-worktree> <<'PY'
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile

home = Path.home()
target = home / ".codex/AGENTS.md"
core = home / ".ai-instructions/core.md"
primary = home / ".ai-instructions/entrypoints/codex-AGENTS.md"
commit = "641f61fd368281b302f9532209048dabe4e3115a"
expected = {
    "old": "0e4305b749f16a0df517862f198c94fd6fa486f0053d1b86eed2bbef748f65f7",
    "core": "2423bd8a7e3d88e686856a3dd6608929c3690fb203851cc8e7bc4bb1f9e52f71",
    "primary": "0e4305b749f16a0df517862f198c94fd6fa486f0053d1b86eed2bbef748f65f7",
    "candidate": "d23e8923b39d5fe74a97843146b662152f66535598c6f556a130fb8e9249b027",
}
sha = lambda b: hashlib.sha256(b).hexdigest()
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
def regular(path):
    return path.is_file() and not path.is_symlink()
def shared_ok():
    require(regular(core) and regular(primary), "shared file type changed")
    require(sha(core.read_bytes()) == expected["core"], "core changed")
    require(sha(primary.read_bytes()) == expected["primary"], "primary changed")
def backup_ok():
    require(backup.is_dir() and not backup.is_symlink() and backup.stat().st_mode & 0o777 == 0o700,
            "backup directory type/mode changed")
    for name in ("manifest.json", "entrypoint.bin", "link-target.txt"):
        require(regular(backup / name), "backup file type changed")
    require(json.loads((backup / "manifest.json").read_text(encoding="utf-8")) == expected,
            "backup manifest changed")
    require(sha((backup / "entrypoint.bin").read_bytes()) == expected["old"], "backup bytes changed")
    require((backup / "link-target.txt").read_text(encoding="utf-8") == link, "backup link text changed")
    require((backup / "original-link").is_symlink() and os.readlink(backup / "original-link") == link,
            "backup symlink changed")
tmp = backup = None
try:
    root = Path(sys.argv[1]).resolve(strict=True)
    require(target.is_symlink() and target.resolve(strict=True) == primary.resolve(strict=True), "target link changed")
    link = os.readlink(target)
    require(Path(link).is_absolute(), "relative link requires a revised plan")
    old = target.read_bytes()
    require(sha(old) == expected["old"], "old entrypoint changed")
    shared_ok()
    subprocess.check_call(["git", "-C", str(root), "cat-file", "-e", f"{commit}^{{commit}}"])
    candidate = subprocess.check_output(["git", "-C", str(root), "show", f"{commit}:entrypoints/codex-AGENTS.md"])
    require(sha(candidate) == expected["candidate"], "candidate changed")
    backup = Path(tempfile.mkdtemp(prefix="phase6-codex-"))
    backup.chmod(0o700)
    (backup / "entrypoint.bin").write_bytes(old)
    (backup / "link-target.txt").write_text(link, encoding="utf-8")
    os.symlink(link, backup / "original-link")
    (backup / "manifest.json").write_text(json.dumps(expected), encoding="utf-8")
    fd, tmp = tempfile.mkstemp(prefix=".AGENTS.md.phase6-", dir=target.parent)
    with os.fdopen(fd, "wb") as f:
        f.write(candidate)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp, 0o644)
    require(regular(Path(tmp)) and sha(Path(tmp).read_bytes()) == expected["candidate"], "temp changed")
    backup_ok()
    shared_ok()
    require(target.is_symlink() and os.readlink(target) == link
            and target.resolve(strict=True) == primary.resolve(strict=True)
            and sha(target.read_bytes()) == expected["old"], "target changed before replace")
    os.replace(tmp, target)
    tmp = None
    require(regular(target) and sha(target.read_bytes()) == expected["candidate"], "applied target mismatch")
    shared_ok()
    print(f"applied; retain backup at {backup}")
except Exception:
    if tmp and os.path.exists(tmp):
        os.unlink(tmp)
    print(f"STOP; retain any backup for inspection: {backup}", file=sys.stderr)
    raise
PY
```

撤回は今回read-only確認した絶対パスsymlink専用とする。候補通常ファイル、mode 700退避物内のsymlink文字列/元bytes/hash、共有入口/coreの不変をすべて照合した場合だけ実行する。衝突しない一時ディレクトリを対象と同じdirectoryに作り、その中で元symlinkを作って `os.replace` する。条件不一致なら上書きしない。失敗時は一時ディレクトリのみ片付け、退避物は残す。

```sh
python3 - <backup-directory> <<'PY'
from pathlib import Path
import hashlib, json, os, shutil, sys, tempfile

home = Path.home()
target = home / ".codex/AGENTS.md"
core = home / ".ai-instructions/core.md"
primary = home / ".ai-instructions/entrypoints/codex-AGENTS.md"
expected = {
    "old": "0e4305b749f16a0df517862f198c94fd6fa486f0053d1b86eed2bbef748f65f7",
    "core": "2423bd8a7e3d88e686856a3dd6608929c3690fb203851cc8e7bc4bb1f9e52f71",
    "primary": "0e4305b749f16a0df517862f198c94fd6fa486f0053d1b86eed2bbef748f65f7",
    "candidate": "d23e8923b39d5fe74a97843146b662152f66535598c6f556a130fb8e9249b027",
}
sha = lambda b: hashlib.sha256(b).hexdigest()
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
def regular(path):
    return path.is_file() and not path.is_symlink()
def shared_ok():
    require(regular(core) and regular(primary), "shared file type changed")
    require(sha(core.read_bytes()) == expected["core"], "core changed")
    require(sha(primary.read_bytes()) == expected["primary"], "primary changed")
def backup_ok():
    require(backup.is_dir() and not backup.is_symlink() and backup.stat().st_mode & 0o777 == 0o700,
            "backup directory type/mode changed")
    for name in ("manifest.json", "entrypoint.bin", "link-target.txt"):
        require(regular(backup / name), "backup file type changed")
    require(json.loads((backup / "manifest.json").read_text(encoding="utf-8")) == expected,
            "backup manifest changed")
    require(sha((backup / "entrypoint.bin").read_bytes()) == expected["old"], "backup bytes changed")
    require((backup / "link-target.txt").read_text(encoding="utf-8") == link, "backup link text changed")
    require((backup / "original-link").is_symlink() and os.readlink(backup / "original-link") == link,
            "backup symlink changed")
tempdir = None
try:
    backup = Path(sys.argv[1]).resolve(strict=True)
    require(regular(backup / "link-target.txt"), "backup link text type changed")
    link = (backup / "link-target.txt").read_text(encoding="utf-8")
    backup_ok()
    shared_ok()
    require(regular(target) and sha(target.read_bytes()) == expected["candidate"], "candidate target changed")
    require((target.parent / link).resolve(strict=True) == primary.resolve(strict=True), "restoration path changed")
    tempdir = Path(tempfile.mkdtemp(prefix=".phase6-rollback-", dir=target.parent))
    temp_link = tempdir / "original-link"
    os.symlink(link, temp_link)
    backup_ok()
    shared_ok()
    require(regular(target) and sha(target.read_bytes()) == expected["candidate"], "target changed before rollback")
    require(temp_link.is_symlink() and os.readlink(temp_link) == link
            and temp_link.resolve(strict=True) == primary.resolve(strict=True)
            and sha(temp_link.read_bytes()) == expected["old"], "rollback link changed")
    os.replace(temp_link, target)
    require(target.is_symlink() and os.readlink(target) == link
            and sha(target.read_bytes()) == expected["old"], "restored target mismatch")
    shared_ok()
    print("rollback verified; backup retained")
except Exception:
    print("STOP; inspect current target and retained backup; do not overwrite automatically", file=sys.stderr)
    raise
finally:
    if tempdir and tempdir.exists():
        shutil.rmtree(tempdir)
PY
```

置換後の検証不一致時は自動上書きで戻さず停止する。Sol修正版の2コードは構文compile成功（実行なし）、comparison JSONのparse成功。適用/撤回の実行、設定変更、実設定の読込確認はいずれも未実施。検査と置換の間の競合を完全に排除する仕組みではないため、適用・撤回中は同対象の並行変更を行わない。

## 未実施と再開点

現状確認の経路・hashと検査・レビューの根拠はcomparison JSONの `preflight` / `evidence` / `checks` に記録した。Luna Highの最終限定検査は対象2成果物のみ、JSON parse・2 Python compile（実行なし）・4hash一致・現symlinkの絶対パス表記を確認しexit 0。元cache検査exit 2と、一時cache指定の限定check exit 0（12関係DEFERRED、R49未解決）を区別する。Luna High通常再レビューは追加ブロッカーなし。別Sol Middle独立再レビューは主要指摘解消、今回対象が絶対symlinkとの確認を受け必須残件なし。両者は静的レビューであり、コード実行・設定/CLI・実タスクの成功を認定しない。

新規CLI起動、設定変更、適用、実タスク、撤回、ユーザー承認、親報告は未実施。承認対象版は本2成果物を含むcommitとし、提出時に提示する。現在は提案承認待ち。承認後の次操作は適用直前の読み取り専用preflightであり、1項目でも不一致（相対symlinkへの変化を含む）なら操作せず停止する。CLI起動・反映確認・実タスクは別承認。最終承認（中止確定時は中止確定）前に親報告しない。指定モデルが利用できない場合は代替せず報告する。
