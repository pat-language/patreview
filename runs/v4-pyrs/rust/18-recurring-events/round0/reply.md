```rust
use std::collections::HashMap;
use std::io::{self, Read, Write};

fn dfc(mut y: i64, m: i64, d: i64) -> i64 {
    if m <= 2 {
        y -= 1;
    }
    let era = y.div_euclid(400);
    let yoe = y - era * 400;
    let mm = if m > 2 { m - 3 } else { m + 9 };
    let doy = (153 * mm + 2) / 5 + d - 1;
    let doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    era * 146097 + doe - 719468
}
fn cfd(z: i64) -> (i64, i64, i64) {
    let z = z + 719468;
    let era = z.div_euclid(146097);
    let doe = z - era * 146097;
    let yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    (if m <= 2 { y + 1 } else { y }, m, d)
}
const OFF: i64 = -25567;
fn day_num(y: i64, m: i64, d: i64) -> i64 {
    dfc(y, m, d) - OFF
}
fn leap(y: i64) -> bool {
    (y % 4 == 0 && y % 100 != 0) || y % 400 == 0
}
fn mdays(y: i64, m: i64) -> i64 {
    match m {
        1 | 3 | 5 | 7 | 8 | 10 | 12 => 31,
        4 | 6 | 9 | 11 => 30,
        _ => {
            if leap(y) {
                29
            } else {
                28
            }
        }
    }
}
fn all_digits(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_digit())
}
fn parse_date(s: &str) -> Option<(i64, i64, i64)> {
    let b = s.as_bytes();
    if b.len() != 10 || b[4] != b'-' || b[7] != b'-' {
        return None;
    }
    if !all_digits(&s[0..4]) || !all_digits(&s[5..7]) || !all_digits(&s[8..10]) {
        return None;
    }
    let y: i64 = s[0..4].parse().ok()?;
    let m: i64 = s[5..7].parse().ok()?;
    let d: i64 = s[8..10].parse().ok()?;
    if y < 1900 || y > 2100 || m < 1 || m > 12 || d < 1 || d > mdays(y, m) {
        return None;
    }
    Some((y, m, d))
}
fn parse_time(s: &str) -> Option<i64> {
    let b = s.as_bytes();
    if b.len() != 5 || b[2] != b':' || !all_digits(&s[0..2]) || !all_digits(&s[3..5]) {
        return None;
    }
    let h: i64 = s[0..2].parse().ok()?;
    let m: i64 = s[3..5].parse().ok()?;
    if h > 23 || m > 59 {
        return None;
    }
    Some(h * 60 + m)
}
fn parse_num(s: &str, max: i64) -> Option<i64> {
    if !all_digits(s) || s.len() > 6 || s.starts_with('0') {
        return None;
    }
    let v: i64 = s.parse().ok()?;
    if v < 1 || v > max {
        return None;
    }
    Some(v)
}
fn parse_days(s: &str) -> Option<u32> {
    let mut mask = 0u32;
    for p in s.split(',') {
        let i = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"].iter().position(|x| *x == p)?;
        if mask & (1 << i) != 0 {
            return None;
        }
        mask |= 1 << i;
    }
    Some(mask)
}
fn valid_name(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}
fn fmt(m: i64) -> String {
    let day = m.div_euclid(1440);
    let t = m.rem_euclid(1440);
    let (y, mo, d) = cfd(day + OFF);
    format!("{:04}-{:02}-{:02} {:02}:{:02}", y, mo, d, t / 60, t % 60)
}

struct Ev {
    name: String,
    time: i64,
    dur: i64,
    occ: Vec<(i64, bool)>,
}

fn main() {
    let mut inp = String::new();
    io::stdin().read_to_string(&mut inp).unwrap();
    let mut out = String::new();
    let mut bad = false;
    let mut evs: Vec<Ev> = Vec::new();
    let mut idx: HashMap<String, usize> = HashMap::new();
    let maxday = day_num(2100, 12, 31);
    for (ln, line) in inp.lines().enumerate() {
        let ln = ln + 1;
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let mut err: Option<String> = None;
        let n = t.len();
        match t[0] {
            "event" => {
                let shape = n == 5
                    || (n == 8 && ["daily", "monthly", "yearly"].contains(&t[5]))
                    || (n == 9 && t[5] == "weekly");
                if !shape || (n > 5 && t[n - 2] != "count" && t[n - 2] != "until") {
                    err = Some("bad command".into());
                } else if !valid_name(t[1]) {
                    err = Some(format!("bad name {}", t[1]));
                } else if parse_date(t[2]).is_none() {
                    err = Some(format!("bad date {}", t[2]));
                } else if parse_time(t[3]).is_none() {
                    err = Some(format!("bad time {}", t[3]));
                } else if parse_num(t[4], 10080).is_none() {
                    err = Some(format!("bad duration {}", t[4]));
                } else {
                    let mut mask = 0u32;
                    if n == 9 {
                        match parse_days(t[6]) {
                            Some(m) => mask = m,
                            None => err = Some(format!("bad days {}", t[6])),
                        }
                    }
                    let mut cnt = i64::MAX;
                    let mut until = maxday;
                    let mut until_raw = None;
                    if err.is_none() && n > 5 {
                        let l = t[n - 1];
                        if t[n - 2] == "count" {
                            match parse_num(l, 9999) {
                                Some(c) => cnt = c,
                                None => err = Some(format!("bad count {}", l)),
                            }
                        } else {
                            match parse_date(l) {
                                Some((y, m, d)) => until_raw = Some(day_num(y, m, d)),
                                None => err = Some(format!("bad date {}", l)),
                            }
                        }
                    }
                    if err.is_none() {
                        let (y, m, d) = parse_date(t[2]).unwrap();
                        let start = day_num(y, m, d);
                        if idx.contains_key(t[1]) {
                            err = Some(format!("duplicate event {}", t[1]));
                        } else if until_raw.map_or(false, |u| u < start) {
                            err = Some("until before start".into());
                        } else {
                            if let Some(u) = until_raw {
                                until = u.min(maxday);
                            }
                            let mut occ: Vec<(i64, bool)> = Vec::new();
                            if n == 5 {
                                occ.push((start, false));
                            } else {
                                let kind = t[5];
                                let mut push = |day: i64, occ: &mut Vec<(i64, bool)>| -> bool {
                                    if day > until || occ.len() as i64 >= cnt {
                                        return false;
                                    }
                                    occ.push((day, false));
                                    true
                                };
                                match kind {
                                    "daily" => {
                                        let mut day = start;
                                        while push(day, &mut occ) {
                                            day += 1;
                                        }
                                    }
                                    "weekly" => {
                                        let mut day = start;
                                        while day <= until && (occ.len() as i64) < cnt {
                                            if mask & (1 << (day % 7)) != 0 {
                                                occ.push((day, false));
                                            }
                                            day += 1;
                                        }
                                    }
                                    "monthly" => {
                                        let (mut yy, mut mm) = (y, m);
                                        'o: loop {
                                            if d <= mdays(yy, mm) {
                                                if !push(day_num(yy, mm, d), &mut occ) {
                                                    break 'o;
                                                }
                                            } else if day_num(yy, mm, 1) > until {
                                                break 'o;
                                            }
                                            mm += 1;
                                            if mm > 12 {
                                                mm = 1;
                                                yy += 1;
                                            }
                                            if yy > 2100 {
                                                break 'o;
                                            }
                                        }
                                    }
                                    _ => {
                                        let mut yy = y;
                                        while yy <= 2100 {
                                            if d <= mdays(yy, m) {
                                                if !push(day_num(yy, m, d), &mut occ) {
                                                    break;
                                                }
                                            }
                                            yy += 1;
                                        }
                                    }
                                }
                            }
                            idx.insert(t[1].to_string(), evs.len());
                            evs.push(Ev {
                                name: t[1].to_string(),
                                time: parse_time(t[3]).unwrap(),
                                dur: parse_num(t[4], 10080).unwrap(),
                                occ,
                            });
                        }
                    }
                }
            }
            "cancel" => {
                if n != 3 {
                    err = Some("bad command".into());
                } else if !valid_name(t[1]) {
                    err = Some(format!("bad name {}", t[1]));
                } else if parse_date(t[2]).is_none() {
                    err = Some(format!("bad date {}", t[2]));
                } else if let Some(&i) = idx.get(t[1]) {
                    let (y, m, d) = parse_date(t[2]).unwrap();
                    let day = day_num(y, m, d);
                    let ev = &mut evs[i];
                    match ev.occ.binary_search_by(|p| p.0.cmp(&day)) {
                        Ok(p) if !ev.occ[p].1 => ev.occ[p].1 = true,
                        _ => err = Some(format!("no occurrence {} {}", t[1], t[2])),
                    }
                } else {
                    err = Some(format!("unknown event {}", t[1]));
                }
            }
            "agenda" => {
                if n != 3 {
                    err = Some("bad command".into());
                } else if parse_date(t[1]).is_none() {
                    err = Some(format!("bad date {}", t[1]));
                } else if parse_date(t[2]).is_none() {
                    err = Some(format!("bad date {}", t[2]));
                } else {
                    let (y, m, d) = parse_date(t[1]).unwrap();
                    let f = day_num(y, m, d);
                    let (y, m, d) = parse_date(t[2]).unwrap();
                    let to = day_num(y, m, d);
                    if f > to {
                        err = Some("bad range".into());
                    } else {
                        let mut res: Vec<(i64, i64, &str)> = Vec::new();
                        for e in &evs {
                            let lo = e.occ.partition_point(|p| p.0 < f);
                            for p in &e.occ[lo..] {
                                if p.0 > to {
                                    break;
                                }
                                if !p.1 {
                                    let s = p.0 * 1440 + e.time;
                                    res.push((s, s + e.dur, &e.name));
                                }
                            }
                        }
                        res.sort_by(|a, b| (a.0, a.2).cmp(&(b.0, b.2)));
                        out.push_str(&format!("agenda {} {}: {}\n", t[1], t[2], res.len()));
                        for r in &res {
                            out.push_str(&format!("{} {} {}\n", fmt(r.0), fmt(r.1), r.2));
                        }
                    }
                }
            }
            "conflicts" => {
                if n != 2 {
                    err = Some("bad command".into());
                } else if parse_date(t[1]).is_none() {
                    err = Some(format!("bad date {}", t[1]));
                } else {
                    let (y, m, d) = parse_date(t[1]).unwrap();
                    let dn = day_num(y, m, d);
                    let mut act: Vec<(i64, i64, &str)> = Vec::new();
                    for e in &evs {
                        let lo = e.occ.partition_point(|p| p.0 < dn - 8);
                        for p in &e.occ[lo..] {
                            if p.0 > dn {
                                break;
                            }
                            if p.1 {
                                continue;
                            }
                            let s = p.0 * 1440 + e.time;
                            let en = s + e.dur;
                            if s < (dn + 1) * 1440 && en > dn * 1440 {
                                act.push((s, en, &e.name));
                            }
                        }
                    }
                    act.sort_by(|a, b| (a.0, a.2).cmp(&(b.0, b.2)));
                    let mut pairs: Vec<(usize, usize)> = Vec::new();
                    for i in 0..act.len() {
                        for j in i + 1..act.len() {
                            if act[j].0 >= act[i].1 {
                                break;
                            }
                            pairs.push((i, j));
                        }
                    }
                    out.push_str(&format!("conflicts {}: {}\n", t[1], pairs.len()));
                    for (i, j) in pairs {
                        out.push_str(&format!(
                            "{} {} overlaps {} {}\n",
                            fmt(act[i].0),
                            act[i].2,
                            fmt(act[j].0),
                            act[j].2
                        ));
                    }
                }
            }
            _ => err = Some("bad command".into()),
        }
        if let Some(e) = err {
            bad = true;
            out.push_str(&format!("line {}: {}\n", ln, e));
        }
    }
    io::stdout().write_all(out.as_bytes()).unwrap();
    if bad {
        std::process::exit(1);
    }
}
```