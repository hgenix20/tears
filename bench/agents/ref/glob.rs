/// One pattern element. `?` is a negated set with nothing in it.
struct Tok {
    star: bool,
    neg: bool,
    ranges: Vec<(u8, u8)>,
}

fn parse(p: &[u8]) -> Option<Vec<Tok>> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < p.len() {
        let mut c = p[i];
        i += 1;
        if c == b'*' || c == b'?' {
            out.push(Tok { star: c == b'*', neg: true, ranges: Vec::new() });
            continue;
        }
        if c == b'\\' {
            if i == p.len() {
                return None; // trailing
            }
            c = p[i];
            i += 1;
        } else if c == b'[' {
            let neg = p.get(i) == Some(&b'!');
            if neg {
                i += 1;
            }
            let mut items = Vec::new();
            loop {
                let c = *p.get(i)?;
                i += 1;
                if c == b']' {
                    break;
                }
                if c == b'\\' {
                    items.push((*p.get(i)?, true));
                    i += 1;
                } else {
                    items.push((c, false));
                }
            }
            if items.is_empty() {
                return None;
            }
            let mut ranges = Vec::new();
            let mut k = 0;
            while k < items.len() {
                if k + 2 < items.len() && items[k + 1] == (b'-', false) {
                    if items[k].0 > items[k + 2].0 {
                        return None;
                    }
                    ranges.push((items[k].0, items[k + 2].0));
                    k += 3;
                } else {
                    ranges.push((items[k].0, items[k].0));
                    k += 1;
                }
            }
            out.push(Tok { star: false, neg, ranges });
            continue;
        }
        out.push(Tok { star: false, neg: false, ranges: vec![(c, c)] });
    }
    Some(out)
}

fn accepts(t: &Tok, c: u8) -> bool {
    let hit = t.ranges.iter().any(|r| r.0 <= c && c <= r.1);
    hit != t.neg
}

pub fn glob(pattern: &str, text: &str) -> Option<bool> {
    let toks = parse(pattern.as_bytes())?;
    let s = text.as_bytes();
    let (mut i, mut j) = (0, 0);
    let mut back: Option<(usize, usize)> = None;
    loop {
        if i < toks.len() && toks[i].star {
            i += 1;
            back = Some((i, j)); // star
        } else if i < toks.len() && j < s.len() && accepts(&toks[i], s[j]) {
            i += 1;
            j += 1;
        } else if i == toks.len() && j == s.len() {
            return Some(true);
        } else if let Some((bi, bj)) = back.filter(|b| b.1 < s.len()) {
            i = bi;
            j = bj + 1;
            back = Some((bi, j));
        } else {
            return Some(false);
        }
    }
}
