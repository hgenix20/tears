"""The three tasks: rules the agent sees, hidden cases it does not, and planted bugs.

Each hidden case is (arguments, expected). Each bug is one edit to the reference solution, given
as (what it breaks, Rust old, Rust new, Blood old, Blood new).
"""
MAX = 18446744073709551615


class I64(int):
    """A signed number, so the test generator writes the right type."""


TASKS = {
    "calc": {
        "rust": "pub fn calc(text: &str) -> Option<i64>",
        "blood": "pub fn calc(text: str) -> Option<i64>",
        "stub": ("None", ".None"),
        "unused": ["text"],
        "rules": """`calc` works out the value of a sum such as 2 * (3 + 4).
- It reads whole numbers, + - * / ^ and parentheses. Spaces can go anywhere except inside a number.
- ^ (power) binds tightest and groups to the right, so 2^3^2 is 512. Next is the minus sign in front of a value, so -2^2 is -4. Then * and /, then + and -, both from left to right.
- A minus sign can stand in front of any value, as in 2*-3, --3 and 2^-1. A plus sign cannot.
- Division rounds toward zero. 0^0 is 1.
- It returns None for text that is not a complete sum, division by zero, a negative power, and any number or step that does not fit in an i64.""",
        "tests": ["respects_precedence", "handles_minus", "divides_toward_zero", "rejects_bad_text", "rejects_overflow"],
        "hidden": [((t,), None if v is None else I64(v)) for t, v in [
            ("1+2*3", 7), ("2^3^2", 512), ("-2^2", -4), ("2*-3", -6), ("--3", 3), ("8/2/2", 2), ("10-4-3", 3),
            ("-7/2", -3), ("7/-2", -3), ("(1+2)*3", 9), (" 4 * ( 2 + 1 ) ", 12), ("2^(1-1)", 1), ("0^0", 1),
            ("1 2", None), ("", None), ("(1", None), ("1)", None), ("()", None), ("2*", None), ("+1", None), ("1/0", None),
            ("2^-1", None), ("1^(-1)", None), ("9223372036854775807", 2**63 - 1), ("9223372036854775808", None),
            ("-9223372036854775807-1", -2**63), ("(-9223372036854775807-1)/-1", None), ("-(-9223372036854775807-1)", None),
            ("(-2)^63", -2**63), ("2^63", None), ("1^9999999999", 1), ("(-1)^9999999999", -1), ("9223372036854775807+1", None),
        ]],
        "bugs": [
            ("division rounds down", "a.checked_div(b)?", "(if b == 0 { None } else { a.checked_div_euclid(b) })?", "a / b // toward zero", "(a - ((a % b) + b) % b) / b"),
            ("text after the sum ignored", "if p.peek() != 0 {", "if false {", "if peek(text, mut i) != 0 {", "if peek(text, mut i) == 1 {"),
            ("2^3^2 rejected", "let e = self.unary()?; // power", "let e = self.atom()?;", "let .Some(e) = unary(s, mut i) else { return .None } // power", "let .Some(e) = atom(s, mut i) else { return .None }"),
            ("negative power gives 0", "return None; // negative", "return Some(0);", "return .None // negative", "return .Some(0)"),
            ("sum that does not fit gives 0", "a.checked_add(b)?", "a.checked_add(b).unwrap_or(0)", "return .None // sum", "return .Some(0)"),
        ],
    },
    "glob": {
        "rust": "pub fn glob(pattern: &str, text: &str) -> Option<bool>",
        "blood": "pub fn glob(pattern: str, text: str) -> Option<bool>",
        "stub": ("None", ".None"),
        "unused": ["pattern", "text"],
        "rules": """`glob` says whether a pattern matches the whole text. Both are ASCII.
- * matches any run of characters, including none. ? matches exactly one character.
- [abc] matches one character in the set. [a-z] is a range with both ends included. A ! right after the [ matches one character not in the set, as in [!0-9].
- A set ends at the first ] that is not escaped. A dash that is first or last in a set is an ordinary character.
- A backslash makes the next character ordinary, inside a set too.
- Any other character matches itself.
- It returns None when any part of the pattern is malformed, whatever the text is: a set that never ends, an empty set such as [] or [!], a range that runs backwards, or a backslash at the end.
- It must stay fast for patterns with many stars.""",
        "tests": ["matches_wildcards", "matches_sets", "handles_escapes", "rejects_bad_patterns"],
        "hidden": [
            (("", ""), True), (("", "a"), False), (("*", ""), True), (("?", ""), False), (("a*c", "abbc"), True), (("a*c", "ac"), True),
            (("a*c", "abcd"), False), (("a?c", "abc"), True), (("a?c", "ac"), False), (("*ab*ab", "abxabab"), True),
            (("[abc]x", "bx"), True), (("[a-c]", "c"), True), (("[a-c]", "d"), False), (("[!a-c]", "d"), True), (("[!a-c]", "b"), False),
            (("[!a]", ""), False), (("[a-]", "-"), True), (("[-a]", "-"), True), (("[a!]", "!"), True), (("[a\\-c]", "b"), False),
            (("[\\]]", "]"), True), (("\\*", "*"), True), (("\\*", "a"), False), (("a]", "a]"), True), (("[*]", "x"), False),
            (("[]", "a"), None), (("[!]", "!"), None), (("[ab", "a"), None), (("[z-a]", "b"), None), (("a\\", "a"), None), (("b[", "a"), None), (("[a\\]", "a"), None),
            (("a*a*a*a*a*a*a*a*a*a*a*a*a*a*a*a*b", "a" * 60), False),
        ],
        "bugs": [
            ("! ignored", "hit != t.neg", "hit", "hit != t.neg", "hit"),
            ("range leaves out its end", "c <= r.1", "(c < r.1 || r.0 == r.1)", "c <= r.1", "(c < r.1 || r.0 == r.1)"),
            ("backwards range accepted", "if items[k].0 > items[k + 2].0 {", "if false {", "if items[k].0 > items[k + 2].0 {", "if items[k].0 > 200 {"),
            ("backslash at the end ignored", "return None; // trailing", "return Some(out);", "return .None // trailing", "return .Some(out)"),
            ("* needs a character", "back = Some((i, j)); // star", "back = Some((i, j)); j += 1;", "bj = j // star", "j += 1\n            bj = j"),
        ],
    },
    "older": {
        "rust": "pub fn older(a: &str, b: &str) -> Option<bool>",
        "blood": "pub fn older(a: str, b: str) -> Option<bool>",
        "stub": ("None", ".None"),
        "unused": ["a", "b"],
        "rules": """`older` says whether version a comes before version b.
- A version is one to three whole numbers separated by dots, then optionally a dash and a tag, as in 1.4.0-beta.
- Missing numbers are 0, so 1.2 equals 1.2.0. Numbers compare as numbers, so 1.9 is older than 1.10.
- With equal numbers, a version with a tag is older than one without. Two tags compare as text, byte by byte.
- The tag is everything after the first dash and cannot be empty.
- It returns None when either one is not a version, or a number does not fit in a u64.""",
        "tests": ["compares_numbers", "fills_missing_numbers", "tags_are_older", "rejects_bad_versions"],
        "hidden": [
            (("1.9", "1.10"), True), (("1.10", "1.9"), False), (("1.2", "1.2.0"), False), (("1.2.0", "1.2"), False),
            (("1", "1.0.1"), True), (("2", "1.9.9"), False), (("1.0-beta", "1.0"), True), (("1.0", "1.0-beta"), False),
            (("1.0-a", "1.0-b"), True), (("1.0-a", "1.0-a"), False), (("1-a-c", "1-a-b"), False), (("1.0-rc", "1.0.0-rc.1"), True),
            (("1.1-a", "1.0"), False), (("", "1"), None), (("1", "1."), None), (("1..2", "1"), None),
            (("1.2.3.4", "2"), None), (("1", "1.x"), None), (("1.0-", "1"), None), (("+1", "2"), None),
            ((f"{MAX + 1}", "1"), None), (("1", f"{MAX}"), True), (("2", "v3"), None),
        ],
        "bugs": [
            ("numbers compare as text", "x.0 < y.0", "x.0.map(|n| n.to_string()) < y.0.map(|n| n.to_string())", "if x.nums[i] != y.nums[i] {", "if x.nums[i] != y.nums[i] && \"${x.nums[i]}\" < \"${y.nums[i]}\" { return .Some(true) }\n        if x.nums[i] != y.nums[i] {"),
            ("a tag makes no difference", "(false, true) => true,", "(false, true) => false,", "return .Some(!x.tag.is_empty())", "return .Some(false)"),
            ("missing numbers count as 1", "[0u64; 3]", "[1u64; 3]", "[0u64, 0u64, 0u64]", "[1u64, 1u64, 1u64]"),
            ("empty tag accepted", "if tag.is_empty() {", "if false {", "if tag.is_empty() {", "if false {"),
        ],
    },
}
