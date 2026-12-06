```rust
use std::io::*;

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut mazes: Vec<Vec<&str>> = Vec::new();
    let mut cur: Vec<&str> = Vec::new();
    for line in inp.split('\n') {
        if line.is_empty() {
            if !cur.is_empty() {
                mazes.push(std::mem::take(&mut cur));
            }
        } else {
            cur.push(line);
        }
    }
    if !cur.is_empty() {
        mazes.push(cur);
    }
    let mut out = String::new();
    let mut fail = false;
    for (mi, m) in mazes.iter().enumerate() {
        out.push_str(&format!("maze {}: ", mi + 1));
        let g: Vec<&[u8]> = m.iter().map(|s| s.as_bytes()).collect();
        let h = g.len();
        let w = g[0].len();
        if g.iter().any(|r| r.len() != w) {
            out.push_str("ragged rows\n");
            fail = true;
            continue;
        }
        let mut bad = None;
        'o: for r in 0..h {
            for c in 0..w {
                let ch = g[r][c];
                let ok = matches!(ch, b'#' | b'.' | b'S' | b'G' | b'a'..=b'f' | b'A'..=b'F' | b'0'..=b'9');
                if !ok {
                    bad = Some((r + 1, c + 1));
                    break 'o;
                }
            }
        }
        if let Some((r, c)) = bad {
            out.push_str(&format!("bad character at row {}, column {}\n", r, c));
            fail = true;
            continue;
        }
        let mut s = 0;
        let mut gc = 0;
        let mut sp = (0, 0);
        let mut gp = (0, 0);
        let mut tel: Vec<Vec<(usize, usize)>> = vec![vec![]; 10];
        for r in 0..h {
            for c in 0..w {
                match g[r][c] {
                    b'S' => {
                        s += 1;
                        sp = (r, c);
                    }
                    b'G' => {
                        gc += 1;
                        gp = (r, c);
                    }
                    d @ b'0'..=b'9' => tel[(d - b'0') as usize].push((r, c)),
                    _ => {}
                }
            }
        }
        if s != 1 {
            out.push_str(&format!("expected one S, found {}\n", s));
            fail = true;
            continue;
        }
        if gc != 1 {
            out.push_str(&format!("expected one G, found {}\n", gc));
            fail = true;
            continue;
        }
        let mut tb = None;
        for d in 0..10 {
            let k = tel[d].len();
            if k != 0 && k != 2 {
                tb = Some((d, k));
                break;
            }
        }
        if let Some((d, k)) = tb {
            out.push_str(&format!("teleport {} appears {} times\n", d, k));
            fail = true;
            continue;
        }
        let _ = gp;
        let n = h * w * 64;
        let mut vis = vec![false; n];
        let mut par = vec![0u32; n];
        let mut mv = vec![0u8; n];
        let start = (sp.0 * w + sp.1) * 64;
        vis[start] = true;
        let mut q = vec![start];
        let mut qi = 0;
        let dirs: [(i32, i32, u8); 4] = [(1, 0, b'D'), (0, -1, b'L'), (0, 1, b'R'), (-1, 0, b'U')];
        let mut found: Option<String> = None;
        'bfs: while qi < q.len() {
            let st = q[qi];
            qi += 1;
            let mask = st % 64;
            let cell = st / 64;
            let (r, c) = (cell / w, cell % w);
            for &(dr, dc, ch) in dirs.iter() {
                let nr = r as i32 + dr;
                let nc = c as i32 + dc;
                if nr < 0 || nc < 0 || nr >= h as i32 || nc >= w as i32 {
                    continue;
                }
                let (mut nr, mut nc) = (nr as usize, nc as usize);
                let t = g[nr][nc];
                let mut nm = mask;
                match t {
                    b'#' => continue,
                    b'A'..=b'F' => {
                        if mask & (1 << (t - b'A')) == 0 {
                            continue;
                        }
                    }
                    b'a'..=b'f' => nm |= 1 << (t - b'a'),
                    b'0'..=b'9' => {
                        let l = &tel[(t - b'0') as usize];
                        let o = if l[0] == (nr, nc) { l[1] } else { l[0] };
                        nr = o.0;
                        nc = o.1;
                    }
                    _ => {}
                }
                let ns = (nr * w + nc) * 64 + nm;
                if vis[ns] {
                    continue;
                }
                vis[ns] = true;
                par[ns] = st as u32;
                mv[ns] = ch;
                if t == b'G' {
                    let mut p = vec![];
                    let mut x = ns;
                    while x != start {
                        p.push(mv[x]);
                        x = par[x] as usize;
                    }
                    p.reverse();
                    found = Some(String::from_utf8(p).unwrap());
                    break 'bfs;
                }
                q.push(ns);
            }
        }
        match found {
            Some(p) => out.push_str(&format!("{} {}\n", p.len(), p)),
            None => out.push_str("no path\n"),
        }
    }
    print!("{}", out);
    if fail {
        std::process::exit(1);
    }
}
```