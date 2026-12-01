from tinyevals import Case, exact_match, print_table, run

cases = [
    Case(id="double-2", input=2, expected=4),
    Case(id="double-3", input=3, expected=6),
    Case(id="double-x", input="x", expected="xx"),
]

results = run(lambda x: x * 2, cases, exact_match)
print_table(results)
