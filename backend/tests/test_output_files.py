"""出力ファイルの判定（output_mode / role=output）のテスト。Docker のジャッジ用イメージが必要。
実行: docker exec -w /app cprogramlab-backend python -m tests.test_output_files"""
from types import SimpleNamespace as NS

from app.judge import _check_output_files, run_judge


def F(name, content, role):
    return NS(filename=name, content=content, role=role)


def case(i, inp, exp, files):
    return NS(id=i, order_index=i, input=inp, expected_output=exp, files=files)


GOOD = r'''
#include <stdio.h>
int main(void){ int n; FILE*in=fopen("in.txt","r"); fscanf(in,"%d",&n); fclose(in);
 FILE*o=fopen("out.txt","w"); fprintf(o,"%d\n\n",n*2); fclose(o); printf("done\n"); return 0; }
'''
WRONG_VALUE = GOOD.replace("n*2", "n*3")
WRONG_NAME = GOOD.replace('"out.txt"', '"result.txt"')
NO_FILE = '#include <stdio.h>\nint main(void){printf("done\\n");return 0;}'
BIG = r'''
#include <stdio.h>
int main(void){ FILE*o=fopen("out.txt","w"); for(long i=0;i<400000;i++) fputs("0123456789",o); fclose(o); return 0; }
'''
SYMLINK = r'''
#define _POSIX_C_SOURCE 200809L
#include <unistd.h>
int main(void){ symlink("/etc/passwd","out.txt"); return 0; }
'''

IO = [F("in.txt", "21\n", "input"), F("out.txt", "42", "output")]
CASES_FILES = [case(1, "", "", IO), case(2, "", "", [F("in.txt", "5\n", "input"), F("out.txt", "10\n", "output")])]


def judge(code, mode, cases):
    r = run_judge(code, cases, output_mode=mode)
    return r.status, [t.status for t in r.test_results], r


def run() -> int:
    failed = 0

    def check(name, cond, extra=""):
        nonlocal failed
        print(("OK  " if cond else "FAIL"), name, "" if cond else extra)
        if not cond:
            failed += 1

    # 比較ロジック（Docker不要）: 前後の空白・改行は無視、中身の違いは検出
    import os, tempfile
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.txt"), "w").write("1 2 3\n\n")
        os.symlink("/etc/passwd", os.path.join(d, "l.txt"))
        res = {c.filename: c.status for c in _check_output_files(d, [
            F("a.txt", "1 2 3", "output"), F("b.txt", "x", "output"), F("l.txt", "x", "output"),
            F("c.txt", "ignored", "input")])}
        check("空白・改行の違いは無視", res.get("a.txt") == "ok", str(res))
        check("未作成は missing", res.get("b.txt") == "missing", str(res))
        check("シンボリックリンクは読まない", res.get("l.txt") == "invalid", str(res))
        check("入力ファイルは判定対象外", "c.txt" not in res, str(res))

    st, cs, _ = judge(GOOD, "files", CASES_FILES)
    check("files: 正しいファイルは正解", st == "accepted" and cs == ["accepted"] * 2, str((st, cs)))
    st, cs, _ = judge(WRONG_VALUE, "files", CASES_FILES)
    check("files: 内容違いは不正解", st == "wrong_answer", str((st, cs)))
    st, cs, r = judge(WRONG_NAME, "files", CASES_FILES)
    check("files: ファイル名違いは不正解", st == "wrong_answer", str((st, cs)))
    check("files: 期待内容を学生向け出力に含めない", "42" not in r.test_results[0].output, r.test_results[0].output)
    st, cs, _ = judge(NO_FILE, "files", CASES_FILES)
    check("files: ファイル未作成は不正解", st == "wrong_answer", str((st, cs)))
    st, cs, _ = judge(BIG, "files", CASES_FILES)
    check("files: 上限超過は実行時エラー", st == "runtime_error", str((st, cs)))
    st, cs, _ = judge(SYMLINK, "files", CASES_FILES)
    check("files: シンボリックリンクは不正解", st == "wrong_answer", str((st, cs)))

    # stdout: ファイルは見ない（標準出力のみ） / both: 両方必要
    st, _, _ = judge(GOOD, "stdout", [case(1, "", "done", IO)])
    check("stdout: 出力ファイルは判定しない", st == "accepted", st)
    st, _, _ = judge(WRONG_VALUE, "stdout", [case(1, "", "done", IO)])
    check("stdout: ファイルが違っても標準出力が合えば正解", st == "accepted", st)
    st, _, _ = judge(GOOD, "both", [case(1, "", "done", IO)])
    check("both: 両方一致で正解", st == "accepted", st)
    st, _, _ = judge(GOOD, "both", [case(1, "", "other", IO)])
    check("both: 標準出力が違えば不正解", st == "wrong_answer", st)
    st, _, _ = judge(WRONG_VALUE, "both", [case(1, "", "done", IO)])
    check("both: ファイルが違えば不正解", st == "wrong_answer", st)

    # 期待ファイル未登録（設定漏れ）の files モードは満点にしない
    st, _, _ = judge(GOOD, "files", [case(1, "", "", [F("in.txt", "21\n", "input")])])
    check("files: 期待ファイル未登録は不正解", st == "wrong_answer", st)

    print("failed:", failed)
    return failed


if __name__ == "__main__":
    raise SystemExit(1 if run() else 0)
