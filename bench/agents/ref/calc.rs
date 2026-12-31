struct Parser<'a> {
    s: &'a [u8],
    i: usize,
}

impl Parser<'_> {
    /// Next character after any spaces, or 0 at the end.
    fn peek(&mut self) -> u8 {
        while self.s.get(self.i) == Some(&b' ') {
            self.i += 1;
        }
        self.s.get(self.i).copied().unwrap_or(0)
    }

    fn sum(&mut self) -> Option<i64> {
        let mut a = self.product()?;
        loop {
            let op = self.peek();
            if op != b'+' && op != b'-' {
                return Some(a);
            }
            self.i += 1;
            let b = self.product()?;
            a = if op == b'+' { a.checked_add(b)? } else { a.checked_sub(b)? };
        }
    }

    fn product(&mut self) -> Option<i64> {
        let mut a = self.unary()?;
        loop {
            let op = self.peek();
            if op != b'*' && op != b'/' {
                return Some(a);
            }
            self.i += 1;
            let b = self.unary()?;
            a = if op == b'*' { a.checked_mul(b)? } else { a.checked_div(b)? };
        }
    }

    fn unary(&mut self) -> Option<i64> {
        if self.peek() == b'-' {
            self.i += 1;
            return self.unary()?.checked_neg();
        }
        let base = self.atom()?;
        if self.peek() != b'^' {
            return Some(base);
        }
        self.i += 1;
        let e = self.unary()?; // power
        if e < 0 {
            return None; // negative
        }
        match base {
            1 => Some(1),
            -1 => Some(if e % 2 == 0 { 1 } else { -1 }),
            0 => Some(i64::from(e == 0)),
            _ => base.checked_pow(u32::try_from(e).ok()?),
        }
    }

    fn atom(&mut self) -> Option<i64> {
        if self.peek() == b'(' {
            self.i += 1;
            let v = self.sum()?;
            if self.peek() != b')' {
                return None;
            }
            self.i += 1;
            return Some(v);
        }
        let start = self.i;
        while self.s.get(self.i).is_some_and(u8::is_ascii_digit) {
            self.i += 1;
        }
        std::str::from_utf8(&self.s[start..self.i]).ok()?.parse().ok()
    }
}

pub fn calc(text: &str) -> Option<i64> {
    let mut p = Parser { s: text.as_bytes(), i: 0 };
    let v = p.sum()?;
    if p.peek() != 0 {
        return None;
    }
    Some(v)
}
