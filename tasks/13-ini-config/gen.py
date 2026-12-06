import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _genlib import emit

rng = random.Random(1313)
SECTIONS = ["server", "db", "log", "a.b", "A", "_x", "cache2", "Z.z"]
KEYS = ["host", "user", "name", "http_port", "db_port", "tls_enabled", "debug_enabled", "path",
        "Key", "k_2", "port", "enabled", "x_port_", "_port"]
VALUES = ["", "1", "80", "65535", "65536", "0", "00080", "-1", "8o", "true", "false", "True", "yes",
          "a=b", "x y z", "/var/log", "  padded  ", "#notcomment", ";semi"]
BAD = ["just text", "[bad section]", "[ a ]", "[a] x", "[]", "bad key = 1", "= novalue",
       "k-y = 1", "[a", "a]"]


def blank():
    return rng.choice(["", "", " ", "\t", "  \t"])


def rand_lines(n, err_rate):
    out = []
    if rng.random() < 0.7:
        out.append(f"[{rng.choice(SECTIONS)}]")
    for _ in range(n):
        r = rng.random()
        if r < 0.1:
            out.append(blank() + f"[{rng.choice(SECTIONS)}]" + blank())
        elif r < 0.15:
            out.append(blank() + rng.choice(["; c", "# c", "", "#[x]", ";a=b"]))
        elif r < 0.15 + err_rate:
            out.append(blank() + rng.choice(BAD) + blank())
        else:
            k = rng.choice(KEYS) if rng.random() < 0.8 else f"key{rng.randint(1, 500)}"
            out.append(blank() + k + blank() + "=" + blank() + rng.choice(VALUES) + blank())
    return "".join(l + "\n" for l in out)


tests = [
    "",
    "; only comments\n\n# x\n",
    "[only]\n",
    "k = v\n[s]\n",
    "[s]\na_port = 1\nb_port = 65535\nc_port = 0\nd_port = 65536\ne_port =\nf_port = +5\ng_port = 0080\n",
    "[s]\nx_enabled = true\ny_enabled = false\nz_enabled = TRUE\nw_enabled =\nv_enabled = true \n",
    "[s]\nk = 1\nk = 2\n[t]\nk = 3\n[s]\nk = 4\nj = = =\n[s.t]\n",
    rand_lines(60, 0.1),
    rand_lines(3000, 0.05),
    rand_lines(40000, 0.02),
]
emit(__file__, tests)
