```rust
use std::collections::{BTreeMap, VecDeque};
use std::io::{Read, Write};

struct Book {
    total: u64,
    shelf: u64,
    queue: VecDeque<String>,
}
struct Member {
    limit: u64,
    bal: i64,
    loans: BTreeMap<String, (u64, u32)>,
}

fn money(c: i64) -> String {
    format!("{}.{:02}", c / 100, c % 100)
}
fn num(s: &str) -> Option<u64> {
    if s.is_empty() || s.len() > 9 || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse().ok()
}
fn is_member(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_lowercase())
}
fn is_book(s: &str) -> bool {
    !s.is_empty()
        && s
            .bytes()
            .all(|b| b.is_ascii_uppercase() || b.is_ascii_digit() || b == b'-')
}
fn amount(s: &str) -> Option<i64> {
    let p: Vec<&str> = s.split('.').collect();
    if p.len() != 2 {
        return None;
    }
    let (a, b) = (p[0], p[1]);
    if a.is_empty() || a.len() > 7 || b.len() != 2 {
        return None;
    }
    if !a.bytes().all(|c| c.is_ascii_digit()) || !b.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    let v = a.parse::<i64>().ok()? * 100 + b.parse::<i64>().ok()?;
    if v > 0 {
        Some(v)
    } else {
        None
    }
}

fn free(
    books: &mut BTreeMap<String, Book>,
    aside: &mut Vec<(u64, String, String)>,
    book: &str,
    s: u64,
    out: &mut String,
) {
    let b = books.get_mut(book).unwrap();
    if let Some(m) = b.queue.pop_front() {
        out.push_str(&format!("hold {} for {} until {}\n", book, m, s + 3));
        aside.push((s + 3, book.to_string(), m));
    } else {
        b.shelf += 1;
    }
}

fn main() {
    let mut inp = String::new();
    std::io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut books: BTreeMap<String, Book> = BTreeMap::new();
    let mut members: BTreeMap<String, Member> = BTreeMap::new();
    let mut aside: Vec<(u64, String, String)> = Vec::new();
    let mut cur: u64 = 0;
    let mut bad = false;

    for (idx, line) in inp.split('\n').enumerate() {
        let ln = idx + 1;
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        // validate
        let n = t.len();
        let valid = match t[0] {
            "addbook" => n == 4 && num(t[1]).is_some() && is_book(t[2]) && num(t[3]).map_or(false, |v| v >= 1),
            "join" => {
                (n == 3 || n == 4)
                    && num(t[1]).is_some()
                    && is_member(t[2])
                    && (n == 3 || num(t[3]).map_or(false, |v| v >= 1))
            }
            "borrow" | "return" | "reserve" | "renew" => {
                n == 4 && num(t[1]).is_some() && is_member(t[2]) && is_book(t[3])
            }
            "pay" => n == 4 && num(t[1]).is_some() && is_member(t[2]) && amount(t[3]).is_some(),
            "report" => n == 2 && num(t[1]).is_some(),
            _ => false,
        };
        if !valid {
            out.push_str(&format!("line {}: bad command\n", ln));
            bad = true;
            continue;
        }
        let day = num(t[1]).unwrap();
        if day < cur {
            out.push_str(&format!("line {}: day out of order\n", ln));
            bad = true;
            continue;
        }
        cur = day;
        // expiries
        loop {
            let mut best: Option<usize> = None;
            for (i, a) in aside.iter().enumerate() {
                if a.0 < day {
                    match best {
                        None => best = Some(i),
                        Some(j) => {
                            if a < &aside[j] {
                                best = Some(i)
                            }
                        }
                    }
                }
            }
            match best {
                None => break,
                Some(i) => {
                    let (u, b, m) = aside.remove(i);
                    out.push_str(&format!("expired {} for {}\n", b, m));
                    free(&mut books, &mut aside, &b, u + 1, &mut out);
                }
            }
        }
        let mut refuse: Option<String> = None;
        match t[0] {
            "addbook" => {
                let c = num(t[3]).unwrap();
                let b = books.entry(t[2].to_string()).or_insert(Book {
                    total: 0,
                    shelf: 0,
                    queue: VecDeque::new(),
                });
                b.total += c;
                out.push_str(&format!("added {} copies {}\n", t[2], b.total));
                let mut rem = c;
                while rem > 0 && !books.get(t[2]).unwrap().queue.is_empty() {
                    free(&mut books, &mut aside, t[2], day, &mut out);
                    rem -= 1;
                }
                books.get_mut(t[2]).unwrap().shelf += rem;
            }
            "join" => {
                if members.contains_key(t[2]) {
                    refuse = Some(format!("member exists {}", t[2]));
                } else {
                    let l = if n == 4 { num(t[3]).unwrap() } else { 3 };
                    members.insert(
                        t[2].to_string(),
                        Member { limit: l, bal: 0, loans: BTreeMap::new() },
                    );
                    out.push_str(&format!("joined {} limit {}\n", t[2], l));
                }
            }
            "borrow" | "return" | "reserve" | "renew" => {
                let (mn, bn) = (t[2], t[3]);
                if !members.contains_key(mn) {
                    refuse = Some(format!("unknown member {}", mn));
                } else if !books.contains_key(bn) {
                    refuse = Some(format!("unknown book {}", bn));
                } else {
                    let m = members.get_mut(mn).unwrap();
                    let has = m.loans.contains_key(bn);
                    let blocked = m.bal >= 300;
                    match t[0] {
                        "borrow" => {
                            let myaside = aside.iter().position(|a| a.1 == bn && a.2 == mn);
                            if has {
                                refuse = Some("already borrowed".into());
                            } else if blocked {
                                refuse = Some(format!("fees owed {}", money(m.bal)));
                            } else if m.loans.values().any(|l| l.0 < day) {
                                refuse = Some("overdue loan".into());
                            } else if m.loans.len() as u64 >= m.limit {
                                refuse = Some("limit reached".into());
                            } else if let Some(i) = myaside {
                                aside.remove(i);
                                m.loans.insert(bn.to_string(), (day + 14, 0));
                                out.push_str(&format!("borrowed {} {} due {}\n", mn, bn, day + 14));
                            } else if books.get(bn).unwrap().shelf > 0 {
                                books.get_mut(bn).unwrap().shelf -= 1;
                                m.loans.insert(bn.to_string(), (day + 14, 0));
                                out.push_str(&format!("borrowed {} {} due {}\n", mn, bn, day + 14));
                            } else {
                                refuse = Some("unavailable".into());
                            }
                        }
                        "return" => {
                            if !has {
                                refuse = Some("not borrowed".into());
                            } else {
                                let (due, _) = m.loans.remove(bn).unwrap();
                                let fee = if day > due {
                                    std::cmp::min(25 * (day - due) as i64, 500)
                                } else {
                                    0
                                };
                                m.bal += fee;
                                out.push_str(&format!("returned {} {}", mn, bn));
                                if fee != 0 {
                                    out.push_str(&format!(" fee {}", money(fee)));
                                }
                                out.push('\n');
                                free(&mut books, &mut aside, bn, day, &mut out);
                            }
                        }
                        "renew" => {
                            if !has {
                                refuse = Some("not borrowed".into());
                            } else if blocked {
                                refuse = Some(format!("fees owed {}", money(m.bal)));
                            } else {
                                let l = m.loans.get_mut(bn).unwrap();
                                if day > l.0 {
                                    refuse = Some("overdue loan".into());
                                } else if l.1 >= 2 {
                                    refuse = Some("renewal limit".into());
                                } else if !books.get(bn).unwrap().queue.is_empty() {
                                    refuse = Some("holds pending".into());
                                } else {
                                    l.0 = day + 14;
                                    l.1 += 1;
                                    out.push_str(&format!("renewed {} {} due {}\n", mn, bn, day + 14));
                                }
                            }
                        }
                        _ => {
                            let b = books.get_mut(bn).unwrap();
                            if blocked {
                                refuse = Some(format!("fees owed {}", money(m.bal)));
                            } else if has {
                                refuse = Some("already borrowed".into());
                            } else if b.queue.iter().any(|x| x == mn)
                                || aside.iter().any(|a| a.1 == bn && a.2 == mn)
                            {
                                refuse = Some("already reserved".into());
                            } else if b.shelf > 0 {
                                refuse = Some("available".into());
                            } else {
                                b.queue.push_back(mn.to_string());
                                out.push_str(&format!(
                                    "reserved {} {} position {}\n",
                                    mn,
                                    bn,
                                    b.queue.len()
                                ));
                            }
                        }
                    }
                }
            }
            "pay" => {
                if !members.contains_key(t[2]) {
                    refuse = Some(format!("unknown member {}", t[2]));
                } else {
                    let a = amount(t[3]).unwrap();
                    let m = members.get_mut(t[2]).unwrap();
                    if a > m.bal {
                        refuse = Some(format!("exceeds balance {}", money(m.bal)));
                    } else {
                        m.bal -= a;
                        out.push_str(&format!("paid {} {} balance {}\n", t[2], money(a), money(m.bal)));
                    }
                }
            }
            _ => {
                out.push_str(&format!("report day {}\n", day));
                for (name, m) in &members {
                    out.push_str(&format!(
                        "member {} owes {} loans {}\n",
                        name,
                        money(m.bal),
                        m.loans.len()
                    ));
                    for (b, l) in &m.loans {
                        out.push_str(&format!("loan {} {} due {} renewals {}\n", name, b, l.0, l.1));
                    }
                }
                for (name, b) in &books {
                    let a = aside.iter().filter(|x| &x.1 == name).count() as u64;
                    let loaned = b.total - b.shelf - a;
                    out.push_str(&format!(
                        "book {} total {} shelf {} loaned {} aside {} queue {}\n",
                        name,
                        b.total,
                        b.shelf,
                        loaned,
                        a,
                        b.queue.len()
                    ));
                }
            }
        }
        if let Some(msg) = refuse {
            out.push_str(&format!("line {}: {}\n", ln, msg));
            bad = true;
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    std::process::exit(if bad { 1 } else { 0 });
}
```