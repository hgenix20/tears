fn parse(v: &str) -> Option<([u64; 3], &str)> {
    let (core, tag) = match v.split_once('-') {
        Some((core, tag)) => {
            if tag.is_empty() {
                return None;
            }
            (core, tag)
        }
        None => (v, ""),
    };
    let mut nums = [0u64; 3];
    for (i, part) in core.split('.').enumerate() {
        if i > 2 || part.is_empty() || !part.bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        nums[i] = part.parse().ok()?;
    }
    Some((nums, tag))
}

pub fn older(a: &str, b: &str) -> Option<bool> {
    let (x, y) = (parse(a)?, parse(b)?);
    if x.0 != y.0 {
        return Some(x.0 < y.0);
    }
    Some(match (x.1.is_empty(), y.1.is_empty()) {
        (false, true) => true,
        (true, _) => false,
        _ => x.1 < y.1,
    })
}
