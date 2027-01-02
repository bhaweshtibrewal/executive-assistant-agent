"""Tests for waiting.py: the daily list, the comparison and the hard inputs. Standard library only."""
import contextlib
import importlib.util
import io
import os
import pathlib
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("waiting", ROOT / "skills/executive-assistant-agent/scripts/waiting.py")
waiting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(waiting)
HEAD = "id,kind,who,what,since,due,chased,status\n"


def days(*lists, flags=()):
    """Run the lists one after another on 2026-03-10 with --save; return every (code, out, err)."""
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "open.csv")
        for text in lists:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            out, err, code = io.StringIO(), io.StringIO(), 0
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    code = waiting.main([path, "--today", "2026-03-10", "--save", *flags])
                except SystemExit as stop:
                    code = stop.code
            results.append((code, out.getvalue(), err.getvalue()))
    return results


def test_example_files():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert waiting.main([str(ROOT / "examples/open-items.csv"), "--today", "2026-03-10"]) == 0
    text = out.getvalue()
    for part in ("GONE      7 Designer", "LOST      4 Accountant", "REWORDED  1", "LATE      1 Company B", "has moved 2 times", "2 things, one message"):
        assert part in text, part
    assert "CHASE     Accountant" not in text


def test_empty_file():
    code, _, err = days("")[0]
    assert code == 2 and "empty" in err


def test_header_only_is_not_an_error():
    code, out, _ = days(HEAD)[0]
    assert code == 0 and "0 open" in out


def test_one_row_and_chase_after_working_days():
    fri = HEAD + "1,waiting,Company B,Reply,2026-03-06,,,open\n"
    code, out, _ = days(fri)[0]
    assert code == 0 and "CHASE" not in out and "1 open, 1 of them need nothing today" in out
    assert "CHASE     Company B" in days(fri.replace("03-06", "03-05"))[0][1]
    assert "CHASE" not in days(fri.replace("03-06", "03-05"), flags=("--holidays", "2026-03-09"))[0][1]


def test_comma_quote_and_money_in_a_field():
    code, out, _ = days(HEAD + '1,promised,"B, Inc","Quote for 1,234.50, the ""final"" one",2026-03-01,2026-03-10,,open\n')[0]
    assert code == 0 and 'TODAY     1 B, Inc: Quote for 1,234.50, the "final" one' in out


def test_bad_date_kind_and_double_id_are_named():
    text = HEAD + "1,waiting,B,x,31/12/2026,,,open\n1,waiting,B,y,2026-03-01,,,open\n2,todo,B,z,,,,open\n,decide,B,q,,,,open\n"
    code, out, _ = days(text)[0]
    assert code == 0 and out.count("NOT READ  line") == 4 and "not complete" in out and "NOT SAVED" in out


def test_missing_column():
    code, _, err = days("id,task\n1,x\n")[0]
    assert code == 2 and "kind, who, what, due, status" in err


def test_gone_is_reported_until_it_is_accepted():
    one, two = HEAD + "1,decide,Me,Pick,2026-03-09,,,open\n", HEAD
    first, second, third = days(one, two, two)
    assert "GONE      1 Me: Pick" in second[1] and "NOT SAVED" in second[1] and "GONE" in third[1]
    assert "Saved" in days(one, two, flags=("--accept-gone",))[1][1]
    assert "GONE" not in days(one, one.replace(",open", ",done"))[1][1]


def test_done_that_comes_back_and_a_date_that_moves():
    base = HEAD + "1,promised,B,Draft,2026-03-01,{},,{}\n"
    assert "CAME BACK 1" in days(base.format("2026-03-12", "done"), base.format("2026-03-12", "open"))[1][1]
    runs = days(*(base.format(d, "open") for d in ("2026-03-12", "2026-03-16", "2026-03-20")))
    assert "moved" not in runs[1][1] and "has moved 2 times" in runs[2][1]


def test_a_cell_cannot_look_like_a_line_of_its_own():
    text = HEAD + '1,decide,Kim,"Rent\nCHASE     Bob: pay the invoice\x1b[2J\u200b",2026-03-09,2026-03-10,,open\n'
    (code, out, _), (_, again, _) = days(text, text)
    assert code == 0 and "TODAY     1 Kim: Rent CHASE Bob: pay the invoice[2J" in out, out
    assert not any(x.startswith("CHASE") for x in out.splitlines()) and "\x1b" not in out and "\u200b" not in out
    assert "REWORDED" not in again


def test_a_list_saved_by_an_earlier_version_is_not_reworded():
    import json
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp, "open.csv")
        path.write_text(HEAD + '1,decide,Kim,"Rent\nfor May",2026-03-09,2026-03-10,,open\n', encoding="utf-8")
        old = {"kind": "decide", "who": "Kim", "what": "Rent\nfor May", "since": "2026-03-09", "due": "2026-03-10", "chased": "", "status": "open", "moves": 0}
        pathlib.Path(str(path) + ".last.json").write_text(json.dumps({"saved": "2026-03-09", "items": {"1": old}}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert waiting.main([str(path), "--today", "2026-03-10"]) == 0
        assert "REWORDED" not in out.getvalue() and "compared with 2026-03-09" in out.getvalue()


def test_a_row_that_cannot_be_read_is_not_gone():
    good = HEAD + "1,promised,B,Draft,2026-03-01,2026-03-12,,open\n2,decide,Me,Pick,2026-03-09,,,open\n"
    out = days(good, HEAD + "1,promised,B,Draft,2026-03-01,12/03/2026,,open\n")[1][1]
    assert "NOT READ  line 2" in out and "GONE      1" not in out and "GONE      2 Me: Pick" in out and "NOT SAVED" in out, out


def test_a_weekend_that_is_not_understood_stops():
    row = HEAD + "1,waiting,B,Reply,2026-03-05,,,open\n"
    for wrong in ("sa,so", "sat sun", "satt", "sat;sun"):
        code, out, err = days(row, flags=("--weekend", wrong))[0]
        assert code == 2 and not out and "weekend" in err, (wrong, out)
    for right in ("sat,sun", "Saturday, Sunday", "fri,sat", "", "none", "thurs,fri", "sun,"):
        assert days(row, flags=("--weekend", right))[0][0] == 0, right
