```rust
use std::io::*;
use std::collections::HashMap;

fn valid_name(s: &str) -> bool {
    let b = s.as_bytes();
    if b.is_empty() { return false; }
    if !(b[0].is_ascii_alphabetic() || b[0] == b'_') { return false; }
    b.iter().all(|c| c.is_ascii_alphanumeric() || *c == b'_')
}
fn is_int(s: &str) -> bool {
    let d = if let Some(r) = s.strip_prefix('-') { r } else { s };
    !d.is_empty() && d.len() <= 18 && d.bytes().all(|c| c.is_ascii_digit())
}
fn reg(s: &str) -> Option<i64> {
    let b = s.as_bytes();
    if b.len() == 2 && b[0] == b'r' && b[1] >= b'0' && b[1] <= b'7' {
        Some((b[1] - b'0') as i64)
    } else { None }
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let lines: Vec<&str> = inp.lines().collect();
    let nl = lines.len();
    let mut errs: Vec<Vec<String>> = vec![vec![]; nl];
    let mut labels: HashMap<String, usize> = HashMap::new();
    // parsed: (labels count, instr tokens)
    let mut toks: Vec<Vec<&str>> = Vec::new();
    let mut ninstr = 0usize;
    for (i, l) in lines.iter().enumerate() {
        let l = match l.find(';') { Some(p) => &l[..p], None => l };
        let t: Vec<&str> = l.split(' ').filter(|x| !x.is_empty()).collect();
        let mut k = 0;
        while k < t.len() && t[k].ends_with(':') {
            let name = &t[k][..t[k].len() - 1];
            if !valid_name(name) {
                errs[i].push(format!("bad label {}", t[k]));
            } else if labels.contains_key(name) {
                errs[i].push(format!("duplicate label {}", name));
            } else {
                labels.insert(name.to_string(), ninstr);
            }
            k += 1;
        }
        let ins: Vec<&str> = t[k..].to_vec();
        if !ins.is_empty() { ninstr += 1; }
        toks.push(ins);
    }
    let mut prog: Vec<(String, i64, usize)> = Vec::new();
    for i in 0..nl {
        let t = &toks[i];
        if t.is_empty() { continue; }
        let m = t[0];
        let kind = match m {
            "push" => 1,
            "load" | "store" => 2,
            "jmp" | "jz" | "jnz" | "call" => 3,
            "pop" | "dup" | "swap" | "over" | "add" | "sub" | "mul" | "div" | "mod" | "eq" | "lt"
            | "peek" | "poke" | "ret" | "print" | "halt" => 0,
            _ => {
                errs[i].push(format!("unknown instruction {}", m));
                continue;
            }
        };
        let want = if kind == 0 { 0 } else { 1 };
        let have = t.len() - 1;
        if have < want { errs[i].push("missing operand".into()); continue; }
        if have > want { errs[i].push("too many operands".into()); continue; }
        let mut arg = 0i64;
        if kind == 1 {
            if !is_int(t[1]) { errs[i].push(format!("bad number {}", t[1])); continue; }
            arg = t[1].parse().unwrap();
        } else if kind == 2 {
            match reg(t[1]) {
                Some(r) => arg = r,
                None => { errs[i].push(format!("bad register {}", t[1])); continue; }
            }
        } else if kind == 3 {
            if !valid_name(t[1]) { errs[i].push(format!("bad label {}", t[1])); continue; }
            match labels.get(t[1]) {
                Some(&a) => arg = a as i64,
                None => { errs[i].push(format!("undefined label {}", t[1])); continue; }
            }
        }
        prog.push((m.to_string(), arg, i + 1));
    }
    let mut out = String::new();
    if errs.iter().any(|e| !e.is_empty()) {
        for (i, e) in errs.iter().enumerate() {
            for m in e { out.push_str(&format!("line {}: {}\n", i + 1, m)); }
        }
        print!("{}", out);
        std::process::exit(2);
    }
    let mut st: Vec<i64> = vec![];
    let mut cs: Vec<usize> = vec![];
    let mut regs = [0i64; 8];
    let mut mem = [0i64; 256];
    let mut pc = 0usize;
    let mut steps = 0u64;
    let n = prog.len();
    let mut err: Option<(usize, String)> = None;
    while pc < n {
        let (ref m, arg, line) = prog[pc];
        if steps >= 100000 { err = Some((line, "step limit exceeded".into())); break; }
        let need = match m.as_str() {
            "pop" | "dup" | "store" | "peek" | "jz" | "jnz" | "print" => 1,
            "swap" | "over" | "add" | "sub" | "mul" | "div" | "mod" | "eq" | "lt" | "poke" => 2,
            _ => 0,
        };
        if st.len() < need { err = Some((line, "stack underflow".into())); break; }
        let l = st.len();
        let mut next = pc + 1;
        match m.as_str() {
            "push" => st.push(arg),
            "pop" => { st.pop(); }
            "dup" => { let v = st[l - 1]; st.push(v); }
            "swap" => { st.swap(l - 1, l - 2); }
            "over" => { let v = st[l - 2]; st.push(v); }
            "add" | "sub" | "mul" | "div" | "mod" | "eq" | "lt" => {
                let b = st[l - 1];
                let a = st[l - 2];
                if (m == "div" || m == "mod") && b == 0 {
                    err = Some((line, "division by zero".into()));
                    break;
                }
                st.truncate(l - 2);
                st.push(match m.as_str() {
                    "add" => a.wrapping_add(b),
                    "sub" => a.wrapping_sub(b),
                    "mul" => a.wrapping_mul(b),
                    "div" => a.wrapping_div(b),
                    "mod" => a.wrapping_rem(b),
                    "eq" => (a == b) as i64,
                    _ => (a < b) as i64,
                });
            }
            "load" => st.push(regs[arg as usize]),
            "store" => { regs[arg as usize] = st.pop().unwrap(); }
            "peek" => {
                let a = st[l - 1];
                if a < 0 || a > 255 { err = Some((line, format!("bad address {}", a))); break; }
                st[l - 1] = mem[a as usize];
            }
            "poke" => {
                let a = st[l - 1];
                if a < 0 || a > 255 { err = Some((line, format!("bad address {}", a))); break; }
                let v = st[l - 2];
                st.truncate(l - 2);
                mem[a as usize] = v;
            }
            "jmp" => next = arg as usize,
            "jz" => { if st.pop().unwrap() == 0 { next = arg as usize; } }
            "jnz" => { if st.pop().unwrap() != 0 { next = arg as usize; } }
            "call" => {
                if cs.len() >= 256 { err = Some((line, "call stack overflow".into())); break; }
                cs.push(pc + 1);
                next = arg as usize;
            }
            "ret" => {
                match cs.pop() {
                    Some(a) => next = a,
                    None => { err = Some((line, "call stack empty".into())); break; }
                }
            }
            "print" => { let v = st.pop().unwrap(); out.push_str(&format!("{}\n", v)); }
            "halt" => { steps += 1; pc = n; break; }
            _ => {}
        }
        steps += 1;
        pc = next;
    }
    if let Some((line, msg)) = err {
        out.push_str(&format!("runtime error at line {}: {}\n", line, msg));
        print!("{}", out);
        std::process::exit(1);
    }
    out.push_str(&format!("halted after {} steps\n", steps));
    print!("{}", out);
}
```