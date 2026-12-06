```rust
use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::{Read, Write};

struct Order {
    id: String,
    qty: u64,
    price: u64,
}

struct Book {
    bids: BTreeMap<(u64, u64), Order>,
    asks: BTreeMap<(u64, u64), Order>,
    idx: HashMap<String, (bool, (u64, u64))>,
    seq: u64,
    trades: u64,
    vol: u64,
    notional: i128,
    out: String,
}

fn bkey(p: u64) -> u64 {
    u64::MAX - p
}

impl Book {
    fn process(&mut self, buy: bool, id: &str, mut qty: u64, price: Option<u64>) {
        loop {
            if qty == 0 {
                break;
            }
            let side = if buy { &mut self.asks } else { &mut self.bids };
            let key = match side.keys().next() {
                Some(k) => *k,
                None => break,
            };
            let o = side.get_mut(&key).unwrap();
            if let Some(lp) = price {
                if buy && o.price > lp {
                    break;
                }
                if !buy && o.price < lp {
                    break;
                }
            }
            let t = qty.min(o.qty);
            o.qty -= t;
            qty -= t;
            let rp = o.price;
            let rid = o.id.clone();
            let done = o.qty == 0;
            if done {
                side.remove(&key);
                self.idx.remove(&rid);
            }
            let (b, s) = if buy { (id, rid.as_str()) } else { (rid.as_str(), id) };
            self.out
                .push_str(&format!("TRADE buy={} sell={} qty={} price={}\n", b, s, t, rp));
            self.trades += 1;
            self.vol += t;
            self.notional += t as i128 * rp as i128;
        }
        if qty > 0 {
            match price {
                Some(p) => {
                    self.seq += 1;
                    let key = if buy { (bkey(p), self.seq) } else { (p, self.seq) };
                    let o = Order { id: id.to_string(), qty, price: p };
                    if buy {
                        self.bids.insert(key, o);
                    } else {
                        self.asks.insert(key, o);
                    }
                    self.idx.insert(id.to_string(), (buy, key));
                }
                None => {
                    self.out.push_str(&format!("UNFILLED id={} qty={}\n", id, qty));
                }
            }
        }
    }

    fn print(&mut self) {
        self.out.push_str("BOOK\n");
        let mut groups: Vec<(u64, Vec<(&str, u64)>)> = Vec::new();
        for o in self.asks.values() {
            match groups.last_mut() {
                Some(g) if g.0 == o.price => g.1.push((&o.id, o.qty)),
                _ => groups.push((o.price, vec![(&o.id, o.qty)])),
            }
        }
        let mut s = String::new();
        for g in groups.iter().rev() {
            s.push_str(&format!("ASK {}", g.0));
            for (i, q) in &g.1 {
                s.push_str(&format!(" {}:{}", i, q));
            }
            s.push('\n');
        }
        groups.clear();
        for o in self.bids.values() {
            match groups.last_mut() {
                Some(g) if g.0 == o.price => g.1.push((&o.id, o.qty)),
                _ => groups.push((o.price, vec![(&o.id, o.qty)])),
            }
        }
        for g in groups.iter() {
            s.push_str(&format!("BID {}", g.0));
            for (i, q) in &g.1 {
                s.push_str(&format!(" {}:{}", i, q));
            }
            s.push('\n');
        }
        self.out.push_str(&s);
    }
}

fn valid_id(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|c| c.is_ascii_alphanumeric() || c == b'_')
}

fn num(s: &str) -> Option<u64> {
    if s.is_empty() || s.len() > 9 || !s.bytes().all(|c| c.is_ascii_digit()) {
        return None;
    }
    s.parse().ok()
}

fn main() {
    let mut inp = Vec::new();
    std::io::stdin().read_to_end(&mut inp).unwrap();
    let text = String::from_utf8_lossy(&inp).to_string();
    let mut b = Book {
        bids: BTreeMap::new(),
        asks: BTreeMap::new(),
        idx: HashMap::new(),
        seq: 0,
        trades: 0,
        vol: 0,
        notional: 0,
        out: String::new(),
    };
    let mut used: HashSet<String> = HashSet::new();
    let mut rejected = false;
    for (ln, line) in text.split('\n').enumerate() {
        let n = ln + 1;
        let t: Vec<&str> = line.split(' ').filter(|x| !x.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        // parse
        // kind: 0 limit,1 market,2 cancel,3 modify,4 print
        let mut kind = 9;
        let mut buy = false;
        let mut id = "";
        let mut qty = 0u64;
        let mut price = 0u64;
        let mut has_price = false;
        let mut has_qty = false;
        match t[0] {
            "BUY" | "SELL" if t.len() == 4 => {
                if valid_id(t[1]) {
                    if let (Some(q), Some(p)) = (num(t[2]), num(t[3])) {
                        kind = 0;
                        buy = t[0] == "BUY";
                        id = t[1];
                        qty = q;
                        price = p;
                        has_price = true;
                        has_qty = true;
                    }
                }
            }
            "MARKET" if t.len() == 4 && (t[1] == "BUY" || t[1] == "SELL") => {
                if valid_id(t[2]) {
                    if let Some(q) = num(t[3]) {
                        kind = 1;
                        buy = t[1] == "BUY";
                        id = t[2];
                        qty = q;
                        has_qty = true;
                    }
                }
            }
            "CANCEL" if t.len() == 2 => {
                if valid_id(t[1]) {
                    kind = 2;
                    id = t[1];
                }
            }
            "MODIFY" if t.len() == 4 => {
                if valid_id(t[1]) {
                    if let (Some(q), Some(p)) = (num(t[2]), num(t[3])) {
                        kind = 3;
                        id = t[1];
                        qty = q;
                        price = p;
                        has_price = true;
                        has_qty = true;
                    }
                }
            }
            "PRINT" if t.len() == 1 => kind = 4,
            _ => {}
        }
        if kind == 9 {
            b.out.push_str(&format!("line {}: bad command\n", n));
            rejected = true;
            continue;
        }
        if kind == 4 {
            b.print();
            continue;
        }
        if has_qty && qty == 0 {
            b.out.push_str(&format!("line {}: invalid quantity\n", n));
            rejected = true;
            continue;
        }
        if has_price && price == 0 {
            b.out.push_str(&format!("line {}: invalid price\n", n));
            rejected = true;
            continue;
        }
        match kind {
            0 | 1 => {
                if used.contains(id) {
                    b.out.push_str(&format!("line {}: duplicate id {}\n", n, id));
                    rejected = true;
                    continue;
                }
                used.insert(id.to_string());
                b.process(buy, id, qty, if kind == 0 { Some(price) } else { None });
            }
            _ => {
                let ent = b.idx.get(id).copied();
                let (isbuy, key) = match ent {
                    Some(e) => e,
                    None => {
                        b.out.push_str(&format!("line {}: unknown order {}\n", n, id));
                        rejected = true;
                        continue;
                    }
                };
                if kind == 2 {
                    if isbuy {
                        b.bids.remove(&key);
                    } else {
                        b.asks.remove(&key);
                    }
                    b.idx.remove(id);
                } else {
                    let side = if isbuy { &mut b.bids } else { &mut b.asks };
                    let o = side.get_mut(&key).unwrap();
                    if o.price == price && qty <= o.qty {
                        o.qty = qty;
                    } else {
                        side.remove(&key);
                        b.idx.remove(id);
                        b.process(isbuy, id, qty, Some(price));
                    }
                }
            }
        }
    }
    b.print();
    let s = format!(
        "TRADES {} VOLUME {} NOTIONAL {}\n",
        b.trades, b.vol, b.notional
    );
    b.out.push_str(&s);
    let so = std::io::stdout();
    let mut l = so.lock();
    l.write_all(b.out.as_bytes()).unwrap();
    l.flush().unwrap();
    if rejected {
        std::process::exit(1);
    }
}
```