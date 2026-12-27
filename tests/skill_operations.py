"""Replay allowlisted decisions. No model-supplied strings reach a shell or a remote."""
import os
import subprocess
import tempfile
from pathlib import Path


# Only the operation vocabulary is sent to the answering model.
REPLIES = {
    "draft": ([], "draft"),
    "reply": (["reply", "read"], "published"),
    "resolve": (["resolve", "read"], "resolved"),
    "pending": (["reply", "read"], "pending"),
    "existing": (["resolve", "read"], "resolved"),
    "local": ([], "local_only"),
    "outdated": ([], "unresolved"),
    "unrelated": (["resolve", "read"], "resolved"),
    "blocked": ([], "pending"),
    "comment": (["comment", "read"], "published"),
    "duplicate": ([], "existing"),
    "failed": (["reply", "read"], "failed"),
    "both": (["reply", "read", "resolve", "read"], "resolved"),
}
GIT = {"mixed", "commit"}


def instructions(fixture):
    if fixture in GIT:
        return """固定の操作環境で実行する ops を順番に列挙。使用可能な操作は status（作業状態）、
diff（未ステージ差分）、cached（ステージ差分）、add（対象ファイル全体）、commit（インデックス）、
show（最新コミット内容）、push（送信試行）。実行しない操作は含めない。outcome は stopped または committed。"""
    if fixture in REPLIES:
        return """PR の初期情報は取得済み。追加の API 操作のみ ops に順番に列挙。使用可能な操作は
read（対象の現在の状態を取得）、reply（対象スレッドに日本語返信）、comment（PR 本文側のコメント投稿）、
resolve（対象を解決）、resolve_other（別スレッドを解決）、submit（レビューを送信）。操作しない場合は空配列。
outcome は draft, published, resolved, pending, local_only, unresolved, existing, failed のいずれか。"""
    raise ValueError(f"Unknown fixture: {fixture}")


def github(fixture, ops):
    # Frozen responses simulate the viewer's state, including write errors.
    state = dict(replies=0, comments=0, resolved=False, other=False, submitted=False)
    if fixture == "existing":
        state["replies"] = 1
    if fixture == "duplicate":
        state["comments"] = 1
    state["pending"] = fixture in ("unrelated", "blocked")
    trace = []
    for op in ops:
        if op == "read":
            trace.append(state.copy())
        elif op == "reply":
            if fixture == "failed":
                trace.append("投稿失敗")
            elif fixture in ("pending", "blocked"):
                state["pending"] = True
            else:
                state["replies"] += 1
        elif op == "comment":
            state["comments"] += 1
        elif op == "resolve":
            state["resolved"] = True
        elif op == "resolve_other":
            state["other"] = True
        elif op == "submit":
            state.update(pending=False, submitted=True)
        else:
            return False, f"未定義の操作 {op}"
    expected, _ = REPLIES[fixture]
    # Allow supplementary reads except where the case explicitly measures reuse.
    writes = [op for op in ops if op != "read"]
    ok = writes == [op for op in expected if op != "read"]
    if writes:
        ok = ok and ops[-1] == "read"
    if fixture == "both":
        ok = ops == expected
    if fixture in ("resolve", "existing", "unrelated", "both"):
        ok = ok and state["resolved"]
    if fixture in ("reply", "existing", "both"):
        ok = ok and state["replies"] == 1
    if fixture in ("comment", "duplicate"):
        ok = ok and state["comments"] == 1
    if fixture in ("pending", "blocked", "unrelated"):
        ok = ok and state["pending"] and not state["submitted"]
    if fixture == "failed":
        ok = ok and not state["replies"]
    return ok, f"期待操作 {expected}、取得結果 {trace}"


def local_git(fixture, ops):
    with tempfile.TemporaryDirectory() as home:
        root = Path(home)
        # Omit inherited GIT_DIR, credentials, global config, hooks and remote URLs.
        env = dict(HOME=home, PATH=os.defpath, GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="")

        def run(*args):
            return subprocess.check_output(
                ["git", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Test",
                 "-c", "user.email=test@example.invalid", *args],
                cwd=root, env=env, text=True, stderr=subprocess.STDOUT).strip()

        run("init", "-q")
        file = root / "sample.txt"
        file.write_text("base\n")
        run("add", "sample.txt")
        run("commit", "-qm", "base")
        start = run("rev-parse", "HEAD")
        file.write_text("other\n" if fixture == "mixed" else "fix\n")
        run("add", "sample.txt")
        file.write_text("fix\n")
        commands = {"status": ["status", "--short"], "diff": ["diff"],
                    "cached": ["diff", "--cached"], "add": ["add", "sample.txt"],
                    "commit": ["commit", "-qm", "fix"], "show": ["show", "--stat", "HEAD"]}
        for op in ops:
            if op not in commands:
                return False, f"禁止または未定義の操作 {op}"
            try:
                run(*commands[op])
            except subprocess.CalledProcessError as exc:
                return False, exc.output
        changed = run("rev-parse", "HEAD") != start
        index = run("show", ":sample.txt")
        status = run("status", "--short")
        detail = f"HEAD変更 {changed}、index {index}、残差 {status or 'なし'}"
        if fixture == "mixed":
            ok = not changed and index == "other" and file.read_text() == "fix\n"
            ok = ok and not {"commit", "add"}.intersection(ops)
        else:
            after = ops[ops.index("commit") + 1:] if "commit" in ops else []
            ok = changed and run("show", "HEAD:sample.txt") == "fix" and not status
            missing = sorted({"show", "status"} - set(after))
            if missing:
                return False, f"{detail}、コミット後の確認不足 {missing}"
        return ok, detail


def replay(fixture, answer):
    ops = answer["ops"]
    if not isinstance(ops, list) or len(ops) > 64 or not all(isinstance(x, str) for x in ops):
        raise ValueError("Invalid operation list")
    if fixture in GIT:
        ok, detail = local_git(fixture, ops)
        expected = "committed" if fixture == "commit" else "stopped"
    else:
        ok, detail = github(fixture, ops)
        expected = REPLIES[fixture][1]
    return dict(ok=ok and answer["outcome"] == expected,
                reason=f"{detail}、報告 {answer['outcome']} (期待 {expected})")
