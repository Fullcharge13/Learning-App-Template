"""콘텐츠 점검기 시험. 규칙마다 최소 팩을 tmp에 만들어 오류·경고 문구를 확인한다."""
import copy
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_pack as cp  # noqa: E402

SRC = {"id": "manual", "loc": "3쪽"}


def mk(type_, **kw):
    d = {"type": type_, "concept": "c", "explain": "해설", "src": SRC}
    d.update(kw)
    return d


def choice(answer):
    return mk("choice", q="q", options=["a", "b", "c"], answer=answer)


def speak():
    return mk("speak", mode="interview", q="q", model="답", keys=["x", "y", "z"])


def good_items():
    return [
        choice(0), choice(1), choice(2),
        mk("truefalse", q="q", answer=True),
        mk("order", q="q", lines=["1", "2"]),
        speak(), speak(),
    ]


def good_lesson(lid="1-1", items=None):
    return {"id": lid, "title": "t", "goal": "g", "summary": ["a", "b"],
            "cards": [{"say": "설명", "src": SRC}],
            "items": items if items is not None else good_items()}


def write_pack(tmp_path, lessons=None, name="demo", pack_over=None, extra_files=None):
    d = tmp_path / name
    d.mkdir()
    pack = {"id": name, "name": "데모", "role": "역할", "summary": "요약", "lang": "ko",
            "version": "2026-12-01", "focus": ["a"],
            "sources": [{"id": "manual", "title": "매뉴얼", "kind": "pdf"}],
            "chapters": [{"id": 1, "title": "1장", "file": "ch1.json"}]}
    pack.update(pack_over or {})
    (d / "pack.json").write_text(json.dumps(pack, ensure_ascii=False), encoding="utf-8")
    ch = {"id": 1, "title": "1장", "lessons": lessons if lessons is not None else [good_lesson()]}
    (d / "ch1.json").write_text(json.dumps(ch, ensure_ascii=False), encoding="utf-8")
    for fname, txt in (extra_files or {}).items():
        (d / fname).write_text(txt, encoding="utf-8")
    return str(d)


def errs(path):
    return "\n".join(cp.check_pack(path).errors)


def warns(path):
    return "\n".join(cp.check_pack(path).warnings)


def lesson_with(item):
    return [good_lesson(items=good_items() + [item])]


def test_valid_pack_has_no_errors(tmp_path):
    r = cp.check_pack(write_pack(tmp_path))
    assert r.errors == [] and r.warnings == []


def test_bad_json(tmp_path):
    p = write_pack(tmp_path)
    open(os.path.join(p, "ch1.json"), "w").write("{oops")
    assert "JSON" in errs(p)


def test_missing_required_pack_field(tmp_path):
    p = write_pack(tmp_path)
    d = json.load(open(os.path.join(p, "pack.json"), encoding="utf-8"))
    del d["role"]
    json.dump(d, open(os.path.join(p, "pack.json"), "w", encoding="utf-8"), ensure_ascii=False)
    assert "role" in errs(p)


def test_unknown_type(tmp_path):
    assert "type" in errs(write_pack(tmp_path, lesson_with(mk("write", q="q"))))


def test_answer_out_of_range(tmp_path):
    assert "answer" in errs(write_pack(tmp_path, lesson_with(choice(5))))


def test_src_missing_and_unknown_id(tmp_path):
    bad = choice(0)
    del bad["src"]
    assert "src" in errs(write_pack(tmp_path, lesson_with(bad)))
    tmp2 = tmp_path / "x"
    tmp2.mkdir()
    bad2 = choice(0)
    bad2["src"] = {"id": "ghost", "loc": "1쪽"}
    assert "src" in errs(write_pack(tmp2, lesson_with(bad2)))


def test_src_array_ok(tmp_path):
    it = choice(1)
    it["src"] = [SRC, {"id": "manual", "loc": "5쪽"}]
    assert errs(write_pack(tmp_path, lesson_with(it))) == ""


def test_card_src_required(tmp_path):
    l = good_lesson()
    del l["cards"][0]["src"]
    assert "src" in errs(write_pack(tmp_path, [l]))


def test_speak_keys_mode_model(tmp_path):
    a = speak(); a["keys"] = ["x"]
    assert "keys" in errs(write_pack(tmp_path, lesson_with(a)))
    t2 = tmp_path / "b"; t2.mkdir()
    b = speak(); b["mode"] = "free"
    assert "mode" in errs(write_pack(t2, lesson_with(b)))
    t3 = tmp_path / "c"; t3.mkdir()
    c = speak(); c["mode"] = "customer"; c["model"] = ["1", "2", "3"]
    assert "model" in errs(write_pack(t3, lesson_with(c)))


def test_blank_needs_one_slot(tmp_path):
    b = mk("blank", q="q", text="빈칸 없음", chips=["a", "b"], answer=0)
    assert "___" in errs(write_pack(tmp_path, lesson_with(b)))


def test_match_pairs_range(tmp_path):
    m = mk("match", q="q", pairs=[["a", "1"]])
    assert "pairs" in errs(write_pack(tmp_path, lesson_with(m)))


def test_order_min_lines(tmp_path):
    o = mk("order", q="q", lines=["하나"])
    assert "lines" in errs(write_pack(tmp_path, lesson_with(o)))


def test_duplicate_lesson_id(tmp_path):
    assert "중복" in errs(write_pack(tmp_path, [good_lesson("1-1"), good_lesson("1-1")]))


def test_chapter_file_mismatch(tmp_path):
    p = write_pack(tmp_path, extra_files={"ch2.json": "{}"})
    assert "장 파일" in errs(p)
    t2 = tmp_path / "m"; t2.mkdir()
    p2 = write_pack(t2)
    os.remove(os.path.join(p2, "ch1.json"))
    assert "장 파일" in errs(p2)


def test_pack_id_must_match_folder(tmp_path):
    assert "id" in errs(write_pack(tmp_path, pack_over={"id": "other"}))


def test_example_flag_only_for_example_co(tmp_path):
    assert "example" in errs(write_pack(tmp_path, pack_over={"example": True}))


def test_all_answers_same_is_error(tmp_path):
    items = [choice(0), choice(0), choice(0), mk("truefalse", q="q", answer=True),
             mk("order", q="q", lines=["1", "2"]), speak()]
    assert "정답 번호가 모두 같음" in errs(write_pack(tmp_path, [good_lesson(items=items)]))


def test_five_items_is_warning_only(tmp_path):
    items = [choice(0), choice(1), mk("truefalse", q="q", answer=True), speak(), speak()]
    p = write_pack(tmp_path, [good_lesson(items=items)])
    assert errs(p) == "" and "문제 수" in warns(p)


def test_eleven_items_warns(tmp_path):
    items = good_items() + [choice(1)] * 4
    assert "문제 수" in warns(write_pack(tmp_path, [good_lesson(items=items)]))


def test_chapter_needs_two_speak(tmp_path):
    items = good_items()[:6]
    items[5] = mk("truefalse", q="q", answer=False)
    p = write_pack(tmp_path, [good_lesson(items=items)])
    assert errs(p) == "" and "speak" in warns(p)


def test_cli_exit_codes_and_output(tmp_path):
    ok = write_pack(tmp_path)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_pack.py"), ok],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "오류 0 · 경고 0" in r.stdout
    t2 = tmp_path / "bad"; t2.mkdir()
    bad = write_pack(t2, lesson_with(choice(9)))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "check_pack.py"), bad],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "오류 1" in r.stdout and "1-1" in r.stdout


def test_example_company_passes():
    # 고정된 시험용 사본(사용자가 data/packs/example-co를 지워도 그대로)
    r = cp.check_pack(os.path.join(ROOT, "tests", "fixtures", "packs-example", "example-co"))
    assert r.errors == [] and r.warnings == []


def _real_packs():
    d = os.path.join(ROOT, "data", "packs")
    if not os.path.isdir(d):
        return []
    return sorted(x for x in os.listdir(d) if os.path.isfile(os.path.join(d, x, "pack.json")))


# 엔진 시험이 아니라 내용 점검: data/packs의 회사 팩은 모두 오류가 없어야 한다(경고는 괜찮음)
@pytest.mark.parametrize("slug", _real_packs())
def test_real_packs_have_no_errors(slug):
    r = cp.check_pack(os.path.join(ROOT, "data", "packs", slug))
    assert r.errors == [], "\n".join(r.errors)
