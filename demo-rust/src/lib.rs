//! A tiny Rust package used to exercise the Tears seal.

pub fn add(a: u64, b: u64) -> u64 {
    a + b
}

pub fn double(n: u64) -> u64 {
    n * 2
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds() {
        assert_eq!(add(2, 3), 5);
    }

    #[test]
    fn doubles() {
        assert_eq!(double(4), 8);
    }
}
