from tinyevals import Case, exact_match, run

cases = [Case(id="double-2", input=2, expected=4), Case(id="double-3", input=3, expected=6)]

for r in run(lambda x: x * 2, cases, exact_match):
    print(r.case.id, "PASS" if r.grade.passed else "FAIL", r.grade.reason)
