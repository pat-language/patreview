```rust
use std::collections::HashMap;
use std::cmp::Ordering;
use std::io::{Read, Write};

#[derive(Clone, PartialEq, Eq, Hash, Debug)]
enum Value {
    Int(i64),
    Text(String),
    Avg(i128, i128),
    Null,
}

fn vcmp(a: &Value, b: &Value) -> Ordering {
    match (a, b) {
        (Value::Int(x), Value::Int(y)) => x.cmp(y),
        (Value::Text(x), Value::Text(y)) => x.as_bytes().cmp(y.as_bytes()),
        (Value::Avg(s1, c1), Value::Avg(s2, c2)) => (s1 * c2).cmp(&(s2 * c1)),
        _ => Ordering::Equal,
    }
}

const KEYWORDS: [&str; 15] = [
    "SELECT", "WHERE", "GROUP", "BY", "ORDER", "ASC", "DESC", "LIMIT", "AND", "OR", "NOT",
    "COUNT", "SUM", "MIN", "MAX",
];

fn is_kw(s: &str) -> bool {
    let u = s.to_ascii_uppercase();
    u == "AVG" || KEYWORDS.contains(&u.as_str())
}

fn is_ident(s: &str) -> bool {
    let b = s.as_bytes();
    if b.is_empty() {
        return false;
    }
    if !(b[0].is_ascii_alphabetic() || b[0] == b'_') {
        return false;
    }
    b.iter().all(|c| c.is_ascii_alphanumeric() || *c == b'_')
}

fn is_int_str(s: &str) -> bool {
    let t = s.strip_prefix('-').unwrap_or(s);
    !t.is_empty() && t.bytes().all(|c| c.is_ascii_digit())
}

fn parse_row(line: &str) -> Option<Vec<String>> {
    let b = line.as_bytes();
    let n = b.len();
    if n == 0 {
        return Some(vec![String::new()]);
    }
    let mut fields = Vec::new();
    let mut pos = 0;
    loop {
        if pos < n && b[pos] == b'"' {
            pos += 1;
            let mut v = String::new();
            loop {
                if pos >= n {
                    return None;
                }
                if b[pos] == b'"' {
                    if pos + 1 < n && b[pos + 1] == b'"' {
                        v.push('"');
                        pos += 2;
                    } else {
                        pos += 1;
                        break;
                    }
                } else {
                    v.push(b[pos] as char);
                    pos += 1;
                }
            }
            fields.push(v);
        } else {
            let start = pos;
            while pos < n && b[pos] != b',' && b[pos] != b'"' {
                pos += 1;
            }
            if pos < n && b[pos] == b'"' {
                return None;
            }
            fields.push(line[start..pos].to_string());
        }
        if pos >= n {
            break;
        }
        if b[pos] == b',' {
            pos += 1;
            if pos >= n {
                fields.push(String::new());
                break;
            }
        } else {
            return None;
        }
    }
    Some(fields)
}

#[derive(Clone)]
struct Tok {
    kind: u8, // W word, I int, S string, Y symbol
    raw: String,
    val: String,
}

fn tokenize(q: &str) -> Result<Vec<Tok>, String> {
    let b = q.as_bytes();
    let n = b.len();
    let mut i = 0;
    let mut out = Vec::new();
    while i < n {
        let c = b[i];
        if c == b' ' {
            i += 1;
        } else if c.is_ascii_alphabetic() || c == b'_' {
            let s = i;
            while i < n && (b[i].is_ascii_alphanumeric() || b[i] == b'_') {
                i += 1;
            }
            out.push(Tok { kind: b'W', raw: q[s..i].to_string(), val: String::new() });
        } else if c.is_ascii_digit() || (c == b'-' && i + 1 < n && b[i + 1].is_ascii_digit()) {
            let s = i;
            i += 1;
            while i < n && b[i].is_ascii_digit() {
                i += 1;
            }
            out.push(Tok { kind: b'I', raw: q[s..i].to_string(), val: String::new() });
        } else if c == b'\'' {
            let s = i;
            i += 1;
            let mut v = String::new();
            loop {
                if i >= n {
                    return Err("error: unterminated string".to_string());
                }
                if b[i] == b'\'' {
                    if i + 1 < n && b[i + 1] == b'\'' {
                        v.push('\'');
                        i += 2;
                    } else {
                        i += 1;
                        break;
                    }
                } else {
                    v.push(b[i] as char);
                    i += 1;
                }
            }
            out.push(Tok { kind: b'S', raw: q[s..i].to_string(), val: v });
        } else if (c == b'<' || c == b'>' || c == b'!') && i + 1 < n && b[i + 1] == b'=' {
            out.push(Tok { kind: b'Y', raw: q[i..i + 2].to_string(), val: String::new() });
            i += 2;
        } else if b"=<>(),*".contains(&c) {
            out.push(Tok { kind: b'Y', raw: q[i..i + 1].to_string(), val: String::new() });
            i += 1;
        } else {
            return Err(format!("error: unexpected character {}", c as char));
        }
    }
    Ok(out)
}

#[derive(Clone)]
struct Item {
    kind: u8, // 0 col, 1 count, 2 agg
    func: String,
    col: String,
    fidx: usize,
    cidx: usize,
}

enum Operand {
    Col(String, usize),
    Int(i64),
    Str(String),
}

enum Cond {
    Not(Box<Cond>),
    And(Vec<Cond>),
    Or(Vec<Cond>),
    Cmp(Operand, String, Operand, usize),
}

struct Query {
    items: Vec<Item>,
    cond: Option<Cond>,
    group: Option<(String, usize)>,
    keys: Vec<(Item, bool)>,
    limit: Option<usize>,
}

struct Parser {
    t: Vec<Tok>,
    pos: usize,
}

impl Parser {
    fn at(&self) -> String {
        if self.pos < self.t.len() {
            self.t[self.pos].raw.clone()
        } else {
            "end".to_string()
        }
    }
    fn is_kw(&self, kw: &str) -> bool {
        self.pos < self.t.len()
            && self.t[self.pos].kind == b'W'
            && self.t[self.pos].raw.to_ascii_uppercase() == kw
    }
    fn is_sym(&self, s: &str) -> bool {
        self.pos < self.t.len() && self.t[self.pos].kind == b'Y' && self.t[self.pos].raw == s
    }
    fn expect_kw(&mut self, kw: &str) -> Result<(), String> {
        if self.is_kw(kw) {
            self.pos += 1;
            Ok(())
        } else {
            Err(self.at())
        }
    }
    fn expect_sym(&mut self, s: &str) -> Result<(), String> {
        if self.is_sym(s) {
            self.pos += 1;
            Ok(())
        } else {
            Err(self.at())
        }
    }
    fn column(&mut self) -> Result<(String, usize), String> {
        if self.pos < self.t.len() && self.t[self.pos].kind == b'W' && !is_kw(&self.t[self.pos].raw) {
            let r = (self.t[self.pos].raw.clone(), self.pos);
            self.pos += 1;
            Ok(r)
        } else {
            Err(self.at())
        }
    }
    fn item(&mut self) -> Result<Item, String> {
        if self.pos >= self.t.len() {
            return Err(self.at());
        }
        if self.t[self.pos].kind == b'W' {
            let up = self.t[self.pos].raw.to_ascii_uppercase();
            if up == "COUNT" {
                let f = self.pos;
                self.pos += 1;
                self.expect_sym("(")?;
                self.expect_sym("*")?;
                self.expect_sym(")")?;
                return Ok(Item { kind: 1, func: up, col: "*".to_string(), fidx: f, cidx: f });
            }
            if up == "SUM" || up == "MIN" || up == "MAX" || up == "AVG" {
                let f = self.pos;
                self.pos += 1;
                self.expect_sym("(")?;
                let (c, ci) = self.column()?;
                self.expect_sym(")")?;
                return Ok(Item { kind: 2, func: up, col: c, fidx: f, cidx: ci });
            }
        }
        let (c, ci) = self.column()?;
        Ok(Item { kind: 0, func: String::new(), col: c, fidx: ci, cidx: ci })
    }
    fn operand(&mut self) -> Result<Operand, String> {
        if self.pos >= self.t.len() {
            return Err(self.at());
        }
        let k = self.t[self.pos].kind;
        if k == b'W' && !is_kw(&self.t[self.pos].raw) {
            let (c, i) = self.column()?;
            return Ok(Operand::Col(c, i));
        }
        if k == b'I' {
            let v: i64 = self.t[self.pos].raw.parse().unwrap_or(0);
            self.pos += 1;
            return Ok(Operand::Int(v));
        }
        if k == b'S' {
            let v = self.t[self.pos].val.clone();
            self.pos += 1;
            return Ok(Operand::Str(v));
        }
        Err(self.at())
    }
    fn neg(&mut self) -> Result<Cond, String> {
        if self.is_kw("NOT") {
            self.pos += 1;
            return Ok(Cond::Not(Box::new(self.neg()?)));
        }
        if self.is_sym("(") {
            self.pos += 1;
            let c = self.cond()?;
            self.expect_sym(")")?;
            return Ok(c);
        }
        let l = self.operand()?;
        let ok = ["=", "!=", "<", "<=", ">", ">="].iter().any(|s| self.is_sym(s));
        if !ok {
            return Err(self.at());
        }
        let op = self.t[self.pos].raw.clone();
        let oi = self.pos;
        self.pos += 1;
        let r = self.operand()?;
        Ok(Cond::Cmp(l, op, r, oi))
    }
    fn conj(&mut self) -> Result<Cond, String> {
        let mut v = vec![self.neg()?];
        while self.is_kw("AND") {
            self.pos += 1;
            v.push(self.neg()?);
        }
        Ok(Cond::And(v))
    }
    fn cond(&mut self) -> Result<Cond, String> {
        let mut v = vec![self.conj()?];
        while self.is_kw("OR") {
            self.pos += 1;
            v.push(self.conj()?);
        }
        Ok(Cond::Or(v))
    }
    fn query(&mut self) -> Result<Query, String> {
        self.expect_kw("SELECT")?;
        let mut items = vec![self.item()?];
        while self.is_sym(",") {
            self.pos += 1;
            items.push(self.item()?);
        }
        let mut cond = None;
        if self.is_kw("WHERE") {
            self.pos += 1;
            cond = Some(self.cond()?);
        }
        let mut group = None;
        if self.is_kw("GROUP") {
            self.pos += 1;
            self.expect_kw("BY")?;
            group = Some(self.column()?);
        }
        let mut keys = Vec::new();
        if self.is_kw("ORDER") {
            self.pos += 1;
            self.expect_kw("BY")?;
            loop {
                let it = self.item()?;
                let mut desc = false;
                if self.is_kw("ASC") {
                    self.pos += 1;
                } else if self.is_kw("DESC") {
                    self.pos += 1;
                    desc = true;
                }
                keys.push((it, desc));
                if self.is_sym(",") {
                    self.pos += 1;
                } else {
                    break;
                }
            }
        }
        let mut limit = None;
        if self.is_kw("LIMIT") {
            self.pos += 1;
            if self.pos < self.t.len() && self.t[self.pos].kind == b'I' && !self.t[self.pos].raw.starts_with('-') {
                limit = Some(self.t[self.pos].raw.parse::<usize>().unwrap_or(usize::MAX));
                self.pos += 1;
            } else {
                return Err(self.at());
            }
        }
        if self.pos < self.t.len() {
            return Err(self.at());
        }
        Ok(Query { items, cond, group, keys, limit })
    }
}

struct Table {
    names: Vec<String>,
    idx: HashMap<String, usize>,
    is_int: Vec<bool>,
    rows: Vec<Vec<Value>>,
}

fn op_type(o: &Operand, t: &Table) -> Option<bool> {
    match o {
        Operand::Col(c, _) => t.idx.get(c).map(|&i| t.is_int[i]),
        Operand::Int(_) => Some(true),
        Operand::Str(_) => Some(false),
    }
}

fn tname(b: bool) -> &'static str {
    if b { "integer" } else { "text" }
}

fn cond_problems(c: &Cond, t: &Table, p: &mut Vec<(usize, String)>) {
    match c {
        Cond::Not(x) => cond_problems(x, t, p),
        Cond::And(v) | Cond::Or(v) => {
            for x in v {
                cond_problems(x, t, p);
            }
        }
        Cond::Cmp(l, _, r, oi) => {
            for o in [l, r] {
                if let Operand::Col(c, i) = o {
                    if !t.idx.contains_key(c) {
                        p.push((*i, format!("error: unknown column {}", c)));
                    }
                }
            }
            if let (Some(a), Some(b)) = (op_type(l, t), op_type(r, t)) {
                if a != b {
                    p.push((*oi, format!("error: cannot compare {} and {}", tname(a), tname(b))));
                }
            }
        }
    }
}

fn operand_val(o: &Operand, t: &Table, row: usize) -> Value {
    match o {
        Operand::Col(c, _) => t.rows[row][t.idx[c]].clone(),
        Operand::Int(i) => Value::Int(*i),
        Operand::Str(s) => Value::Text(s.clone()),
    }
}

fn eval_cond(c: &Cond, t: &Table, row: usize) -> bool {
    match c {
        Cond::Not(x) => !eval_cond(x, t, row),
        Cond::And(v) => v.iter().all(|x| eval_cond(x, t, row)),
        Cond::Or(v) => v.iter().any(|x| eval_cond(x, t, row)),
        Cond::Cmp(l, op, r, _) => {
            let o = vcmp(&operand_val(l, t, row), &operand_val(r, t, row));
            match op.as_str() {
                "=" => o == Ordering::Equal,
                "!=" => o != Ordering::Equal,
                "<" => o == Ordering::Less,
                "<=" => o != Ordering::Greater,
                ">" => o == Ordering::Greater,
                _ => o != Ordering::Less,
            }
        }
    }
}

fn item_val(it: &Item, t: &Table, g: &[usize]) -> Value {
    match it.kind {
        0 => t.rows[g[0]][t.idx[&it.col]].clone(),
        1 => Value::Int(g.len() as i64),
        _ => {
            let ci = t.idx[&it.col];
            match it.func.as_str() {
                "SUM" => {
                    let mut s: i64 = 0;
                    for &r in g {
                        if let Value::Int(x) = t.rows[r][ci] {
                            s += x;
                        }
                    }
                    Value::Int(s)
                }
                "AVG" => {
                    if g.is_empty() {
                        return Value::Null;
                    }
                    let mut s: i128 = 0;
                    for &r in g {
                        if let Value::Int(x) = t.rows[r][ci] {
                            s += x as i128;
                        }
                    }
                    Value::Avg(s, g.len() as i128)
                }
                f => {
                    if g.is_empty() {
                        return Value::Null;
                    }
                    let mut best = t.rows[g[0]][ci].clone();
                    for &r in &g[1..] {
                        let o = vcmp(&t.rows[r][ci], &best);
                        if (f == "MIN" && o == Ordering::Less) || (f == "MAX" && o == Ordering::Greater) {
                            best = t.rows[r][ci].clone();
                        }
                    }
                    best
                }
            }
        }
    }
}

fn fmt_val(v: &Value) -> String {
    match v {
        Value::Int(i) => i.to_string(),
        Value::Text(s) => s.clone(),
        Value::Null => "NULL".to_string(),
        Value::Avg(s, c) => {
            let n = s.abs() * 100;
            let mut q = n / c;
            let r = n % c;
            if 2 * r >= *c {
                q += 1;
            }
            let sign = if *s < 0 && q != 0 { "-" } else { "" };
            format!("{}{}.{:02}", sign, q / 100, q % 100)
        }
    }
}

fn item_name(it: &Item) -> String {
    match it.kind {
        0 => it.col.clone(),
        _ => format!("{}({})", it.func, it.col),
    }
}

fn run_query(line: &str, t: &Table) -> Result<String, String> {
    let toks = tokenize(line)?;
    let mut p = Parser { t: toks, pos: 0 };
    let q = p.query().map_err(|e| format!("error: syntax error at {}", e))?;

    let aggregated = q.group.is_some()
        || q.items.iter().any(|i| i.kind != 0)
        || q.keys.iter().any(|(i, _)| i.kind != 0);
    let mut probs: Vec<(usize, String)> = Vec::new();
    let mut all_items: Vec<&Item> = q.items.iter().collect();
    for (k, _) in &q.keys {
        all_items.push(k);
    }
    for it in &all_items {
        match it.kind {
            0 => {
                if !t.idx.contains_key(&it.col) {
                    probs.push((it.cidx, format!("error: unknown column {}", it.col)));
                } else if aggregated {
                    let ok = matches!(&q.group, Some((g, _)) if *g == it.col);
                    if !ok {
                        probs.push((it.cidx, format!("error: column {} is not grouped", it.col)));
                    }
                }
            }
            2 => match t.idx.get(&it.col) {
                None => probs.push((it.cidx, format!("error: unknown column {}", it.col))),
                Some(&ci) => {
                    if (it.func == "SUM" || it.func == "AVG") && !t.is_int[ci] {
                        probs.push((it.fidx, format!("error: cannot {} text column {}", it.func, it.col)));
                    }
                }
            },
            _ => {}
        }
    }
    if let Some(c) = &q.cond {
        cond_problems(c, t, &mut probs);
    }
    if let Some((g, gi)) = &q.group {
        if !t.idx.contains_key(g) {
            probs.push((*gi, format!("error: unknown column {}", g)));
        }
    }
    if let Some(m) = probs.iter().min_by_key(|x| x.0) {
        return Err(m.1.clone());
    }

    let filtered: Vec<usize> = (0..t.rows.len())
        .filter(|&r| match &q.cond {
            Some(c) => eval_cond(c, t, r),
            None => true,
        })
        .collect();
    let mut groups: Vec<Vec<usize>> = Vec::new();
    if let Some((g, _)) = &q.group {
        let gi = t.idx[g];
        let mut m: HashMap<Value, usize> = HashMap::new();
        for &r in &filtered {
            let k = t.rows[r][gi].clone();
            let e = m.entry(k).or_insert_with(|| {
                groups.push(Vec::new());
                groups.len() - 1
            });
            groups[*e].push(r);
        }
    } else if aggregated {
        groups.push(filtered.clone());
    } else {
        for &r in &filtered {
            groups.push(vec![r]);
        }
    }
    let mut order: Vec<usize> = (0..groups.len()).collect();
    if !q.keys.is_empty() {
        let kv: Vec<Vec<Value>> = groups
            .iter()
            .map(|g| q.keys.iter().map(|(k, _)| item_val(k, t, g)).collect())
            .collect();
        order.sort_by(|&a, &b| {
            for (i, (_, desc)) in q.keys.iter().enumerate() {
                let mut o = vcmp(&kv[a][i], &kv[b][i]);
                if *desc {
                    o = o.reverse();
                }
                if o != Ordering::Equal {
                    return o;
                }
            }
            Ordering::Equal
        });
    }
    if let Some(l) = q.limit {
        order.truncate(l);
    }
    let mut out = String::new();
    let names: Vec<String> = q.items.iter().map(item_name).collect();
    out.push_str(&names.join(","));
    out.push('\n');
    for &gi in &order {
        let vals: Vec<String> = q.items.iter().map(|it| fmt_val(&item_val(it, t, &groups[gi]))).collect();
        out.push_str(&vals.join(","));
        out.push('\n');
    }
    Ok(out)
}

fn main() {
    let mut s = String::new();
    std::io::stdin().read_to_string(&mut s).unwrap();
    let mut lines: Vec<&str> = s.split('\n').collect();
    if s.ends_with('\n') || s.is_empty() {
        lines.pop();
    }
    let fail = |m: &str| -> ! {
        println!("{}", m);
        std::process::exit(2);
    };
    if lines.is_empty() {
        fail("error: line 1: bad header");
    }
    let names: Vec<String> = lines[0].split(',').map(|x| x.to_string()).collect();
    let mut idx: HashMap<String, usize> = HashMap::new();
    for (i, n) in names.iter().enumerate() {
        if !is_ident(n) || is_kw(n) || idx.contains_key(n) {
            fail("error: line 1: bad header");
        }
        idx.insert(n.clone(), i);
    }
    let sep = match (1..lines.len()).find(|&i| lines[i] == "---") {
        Some(i) => i,
        None => fail("error: missing separator"),
    };
    let mut raw_rows: Vec<Vec<String>> = Vec::new();
    for i in 1..sep {
        match parse_row(lines[i]) {
            Some(f) if f.len() == names.len() => raw_rows.push(f),
            _ => fail(&format!("error: line {}: bad row", i + 1)),
        }
    }
    let nc = names.len();
    let is_int: Vec<bool> = (0..nc).map(|c| raw_rows.iter().all(|r| is_int_str(&r[c]))).collect();
    let rows: Vec<Vec<Value>> = raw_rows
        .iter()
        .map(|r| {
            (0..nc)
                .map(|c| {
                    if is_int[c] {
                        Value::Int(r[c].parse::<i64>().unwrap_or(0))
                    } else {
                        Value::Text(r[c].clone())
                    }
                })
                .collect()
        })
        .collect();
    let table = Table { names, idx, is_int, rows };
    let _ = &table.names;
    let mut out = String::new();
    let mut first = true;
    let mut any_err = false;
    for line in &lines[sep + 1..] {
        if line.bytes().all(|c| c == b' ') {
            continue;
        }
        if !first {
            out.push('\n');
        }
        first = false;
        match run_query(line, &table) {
            Ok(s) => out.push_str(&s),
            Err(e) => {
                any_err = true;
                out.push_str(&e);
                out.push('\n');
            }
        }
    }
    std::io::stdout().write_all(out.as_bytes()).unwrap();
    if any_err {
        std::process::exit(1);
    }
}
```