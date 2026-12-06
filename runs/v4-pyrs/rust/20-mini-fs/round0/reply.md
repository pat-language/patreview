```rust
use std::collections::BTreeMap;
use std::io::*;

struct Node {
    is_dir: bool,
    content: String,
    entries: BTreeMap<String, usize>,
    parent: usize,
    name: String,
}

struct Fs {
    nodes: Vec<Node>,
    cwd: usize,
}

type R<T> = std::result::Result<T, &'static str>;

impl Fs {
    fn new_node(&mut self, is_dir: bool, parent: usize, name: &str) -> usize {
        self.nodes.push(Node {
            is_dir,
            content: String::new(),
            entries: BTreeMap::new(),
            parent,
            name: name.to_string(),
        });
        self.nodes.len() - 1
    }
    fn start(&self, p: &str) -> usize {
        if p.starts_with('/') {
            0
        } else {
            self.cwd
        }
    }
    fn resolve(&self, start: usize, comps: &[&str]) -> R<usize> {
        let mut cur = start;
        for c in comps {
            if !self.nodes[cur].is_dir {
                return Err("Not a directory");
            }
            match *c {
                "." => {}
                ".." => cur = self.nodes[cur].parent,
                n => match self.nodes[cur].entries.get(n) {
                    Some(&x) => cur = x,
                    None => return Err("No such file or directory"),
                },
            }
        }
        Ok(cur)
    }
    fn resolve_path(&self, p: &str) -> R<usize> {
        let comps: Vec<&str> = p.split('/').filter(|s| !s.is_empty()).collect();
        self.resolve(self.start(p), &comps)
    }
    fn create_form(&self, p: &str) -> R<(usize, Option<String>, Option<usize>)> {
        let comps: Vec<&str> = p.split('/').filter(|s| !s.is_empty()).collect();
        let start = self.start(p);
        if comps.is_empty() {
            return Ok((start, None, Some(start)));
        }
        let n = comps.len();
        let parent = self.resolve(start, &comps[..n - 1])?;
        if !self.nodes[parent].is_dir {
            return Err("Not a directory");
        }
        let last = comps[n - 1];
        if last == "." || last == ".." {
            let t = self.resolve(start, &comps)?;
            return Ok((parent, None, Some(t)));
        }
        let t = self.nodes[parent].entries.get(last).cloned();
        Ok((parent, Some(last.to_string()), t))
    }
    fn busy(&self, t: usize) -> bool {
        let mut c = self.cwd;
        loop {
            if c == t {
                return true;
            }
            if c == 0 {
                return false;
            }
            c = self.nodes[c].parent;
        }
    }
    fn copy(&mut self, src: usize, parent: usize, name: &str) -> usize {
        let id = self.new_node(self.nodes[src].is_dir, parent, name);
        self.nodes[id].content = self.nodes[src].content.clone();
        let ents: Vec<(String, usize)> = self.nodes[src]
            .entries
            .iter()
            .map(|(k, v)| (k.clone(), *v))
            .collect();
        for (k, v) in ents {
            let c = self.copy(v, id, &k);
            self.nodes[id].entries.insert(k, c);
        }
        id
    }
    fn tree(&self, n: usize, depth: usize, out: &mut String) {
        for (k, &v) in &self.nodes[n].entries {
            for _ in 0..depth {
                out.push_str("  ");
            }
            out.push_str(k);
            if self.nodes[v].is_dir {
                out.push('/');
            }
            out.push('\n');
            if self.nodes[v].is_dir {
                self.tree(v, depth + 1, out);
            }
        }
    }
    fn mvcp(&mut self, mv: bool, rec: bool, s: &str, d: &str) -> std::result::Result<(), (bool, &'static str)> {
        let src = self.resolve_path(s).map_err(|e| (true, e))?;
        if mv {
            if self.busy(src) {
                return Err((true, "Device or resource busy"));
            }
        } else if self.nodes[src].is_dir && !rec {
            return Err((true, "Is a directory"));
        }
        let (par, name, tgt) = self.create_form(d).map_err(|e| (false, e))?;
        let (dpar, dname, existing): (usize, Option<String>, Option<usize>);
        match tgt {
            Some(t) if self.nodes[t].is_dir => {
                dpar = t;
                if src == 0 {
                    return Err((false, "Invalid argument"));
                }
                let nm = self.nodes[src].name.clone();
                existing = self.nodes[t].entries.get(&nm).cloned();
                dname = Some(nm);
            }
            _ => {
                dpar = par;
                dname = name;
                existing = tgt;
            }
        }
        let dname = match dname {
            Some(n) => n,
            None => return Err((false, "Invalid argument")),
        };
        if src == 0 {
            return Err((false, "Invalid argument"));
        }
        if existing == Some(src) {
            return Err((false, "Invalid argument"));
        }
        if self.nodes[src].is_dir {
            let mut c = dpar;
            loop {
                if c == src {
                    return Err((false, "Invalid argument"));
                }
                if c == 0 {
                    break;
                }
                c = self.nodes[c].parent;
            }
        }
        if let Some(e) = existing {
            match (self.nodes[src].is_dir, self.nodes[e].is_dir) {
                (false, false) => {}
                (false, true) => return Err((false, "Is a directory")),
                (true, false) => return Err((false, "Not a directory")),
                (true, true) => return Err((false, "File exists")),
            }
        }
        if mv {
            let sp = self.nodes[src].parent;
            let sn = self.nodes[src].name.clone();
            self.nodes[sp].entries.remove(&sn);
            self.nodes[src].parent = dpar;
            self.nodes[src].name = dname.clone();
            self.nodes[dpar].entries.insert(dname, src);
        } else {
            let c = self.copy(src, dpar, &dname);
            self.nodes[dpar].entries.insert(dname, c);
        }
        Ok(())
    }
}

fn valid(p: &str) -> bool {
    !p.is_empty()
        && !p.starts_with('-')
        && p.chars().all(|c| c.is_ascii_alphanumeric() || ".-_/".contains(c))
}

fn main() {
    let mut inp = String::new();
    stdin().read_to_string(&mut inp).unwrap();
    let mut fs = Fs { nodes: vec![], cwd: 0 };
    fs.new_node(true, 0, "");
    let mut out = String::new();
    let mut fail = false;
    for (i, line) in inp.lines().enumerate() {
        let ln = i + 1;
        let t: Vec<&str> = line.split(' ').filter(|s| !s.is_empty()).collect();
        if t.is_empty() {
            continue;
        }
        let cmd = t[0];
        let mut args: &[&str] = &t[1..];
        let mut flag = false;
        let flagch = match cmd {
            "mkdir" => Some("-p"),
            "rm" | "cp" => Some("-r"),
            _ => None,
        };
        if let Some(f) = flagch {
            if !args.is_empty() && args[0] == f {
                flag = true;
                args = &args[1..];
            }
        }
        let okc = match cmd {
            "mkdir" | "touch" | "cat" | "cd" | "rm" | "rmdir" => args.len() == 1,
            "write" => args.len() >= 1,
            "ls" => args.len() <= 1,
            "pwd" | "tree" => args.is_empty(),
            "mv" | "cp" => args.len() == 2,
            _ => false,
        };
        let okc = okc
            && if cmd == "write" {
                valid(args[0])
            } else {
                args.iter().all(|a| valid(a))
            };
        if !okc {
            out.push_str(&format!("line {}: bad command\n", ln));
            fail = true;
            continue;
        }
        let mut err: Option<(String, &'static str)> = None;
        let p = if args.is_empty() { "." } else { args[0] };
        let e = |m: &'static str| Some((p.to_string(), m));
        match cmd {
            "mkdir" => {
                if flag {
                    let comps: Vec<&str> = p.split('/').filter(|s| !s.is_empty()).collect();
                    let mut cur = fs.start(p);
                    for c in comps {
                        if !fs.nodes[cur].is_dir {
                            err = e("Not a directory");
                            break;
                        }
                        match c {
                            "." => {}
                            ".." => cur = fs.nodes[cur].parent,
                            n => {
                                if let Some(&x) = fs.nodes[cur].entries.get(n) {
                                    cur = x;
                                } else {
                                    let id = fs.new_node(true, cur, n);
                                    fs.nodes[cur].entries.insert(n.to_string(), id);
                                    cur = id;
                                }
                            }
                        }
                    }
                    if err.is_none() && !fs.nodes[cur].is_dir {
                        err = e("File exists");
                    }
                } else {
                    match fs.create_form(p) {
                        Err(m) => err = e(m),
                        Ok((par, name, tgt)) => {
                            if tgt.is_some() {
                                err = e("File exists");
                            } else {
                                let n = name.unwrap();
                                let id = fs.new_node(true, par, &n);
                                fs.nodes[par].entries.insert(n, id);
                            }
                        }
                    }
                }
            }
            "touch" => match fs.create_form(p) {
                Err(m) => err = e(m),
                Ok((par, name, tgt)) => {
                    if tgt.is_none() {
                        let n = name.unwrap();
                        let id = fs.new_node(false, par, &n);
                        fs.nodes[par].entries.insert(n, id);
                    }
                }
            },
            "write" => match fs.create_form(p) {
                Err(m) => err = e(m),
                Ok((par, name, tgt)) => {
                    let content = args[1..].join(" ");
                    match tgt {
                        Some(x) => {
                            if fs.nodes[x].is_dir {
                                err = e("Is a directory");
                            } else {
                                fs.nodes[x].content = content;
                            }
                        }
                        None => {
                            let n = name.unwrap();
                            let id = fs.new_node(false, par, &n);
                            fs.nodes[id].content = content;
                            fs.nodes[par].entries.insert(n, id);
                        }
                    }
                }
            },
            "cat" => match fs.resolve_path(p) {
                Err(m) => err = e(m),
                Ok(x) => {
                    if fs.nodes[x].is_dir {
                        err = e("Is a directory");
                    } else {
                        out.push_str(&fs.nodes[x].content);
                        out.push('\n');
                    }
                }
            },
            "ls" => match fs.resolve_path(p) {
                Err(m) => err = e(m),
                Ok(x) => {
                    if fs.nodes[x].is_dir {
                        for (k, &v) in &fs.nodes[x].entries {
                            out.push_str(k);
                            if fs.nodes[v].is_dir {
                                out.push('/');
                            }
                            out.push('\n');
                        }
                    } else {
                        out.push_str(&fs.nodes[x].name);
                        out.push('\n');
                    }
                }
            },
            "cd" => match fs.resolve_path(p) {
                Err(m) => err = e(m),
                Ok(x) => {
                    if fs.nodes[x].is_dir {
                        fs.cwd = x;
                    } else {
                        err = e("Not a directory");
                    }
                }
            },
            "pwd" => {
                let mut names = vec![];
                let mut c = fs.cwd;
                while c != 0 {
                    names.push(fs.nodes[c].name.clone());
                    c = fs.nodes[c].parent;
                }
                names.reverse();
                out.push('/');
                out.push_str(&names.join("/"));
                out.push('\n');
            }
            "rm" => match fs.resolve_path(p) {
                Err(m) => err = e(m),
                Ok(x) => {
                    if fs.busy(x) {
                        err = e("Device or resource busy");
                    } else if fs.nodes[x].is_dir && !flag {
                        err = e("Is a directory");
                    } else {
                        let par = fs.nodes[x].parent;
                        let n = fs.nodes[x].name.clone();
                        fs.nodes[par].entries.remove(&n);
                    }
                }
            },
            "rmdir" => match fs.resolve_path(p) {
                Err(m) => err = e(m),
                Ok(x) => {
                    if !fs.nodes[x].is_dir {
                        err = e("Not a directory");
                    } else if fs.busy(x) {
                        err = e("Device or resource busy");
                    } else if !fs.nodes[x].entries.is_empty() {
                        err = e("Directory not empty");
                    } else {
                        let par = fs.nodes[x].parent;
                        let n = fs.nodes[x].name.clone();
                        fs.nodes[par].entries.remove(&n);
                    }
                }
            },
            "mv" | "cp" => {
                if let Err((is_src, m)) = fs.mvcp(cmd == "mv", flag, args[0], args[1]) {
                    let pp = if is_src { args[0] } else { args[1] };
                    err = Some((pp.to_string(), m));
                }
            }
            "tree" => {
                out.push_str("/\n");
                fs.tree(0, 1, &mut out);
            }
            _ => {}
        }
        if let Some((pp, m)) = err {
            fail = true;
            out.push_str(&format!("line {}: {}: {}: {}\n", ln, cmd, pp, m));
        }
    }
    stdout().write_all(out.as_bytes()).unwrap();
    if fail {
        std::process::exit(1);
    }
}
```