# 13 — INI configuration parser with validation

Parse an INI-style configuration, report every error with its line number, and print
the accepted configuration in sorted form.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
Lines are numbered from 1. "Blank characters" below means spaces and tabs.

## Line rules

Strip leading and trailing blank characters from the line, giving `t`. Then, in this order:

1. `t` is empty, or starts with `;` or `#`: the line is ignored.
2. `t` starts with `[`: it is a section header. It must be exactly `[`, a name of one or more
   characters from `A-Z a-z 0-9 _ .`, and `]` (nothing else: `[ a ]` and `[a] x` are invalid).
   A valid header makes that section current; the section exists from then on. A section may
   be opened several times; its keys accumulate.
3. Otherwise `t` must contain `=`. The key is the text before the **first** `=`, the value
   the text after it, both with leading and trailing blank characters stripped. The key must
   be one or more characters from `A-Z a-z 0-9 _`. The value may be empty and may contain
   anything (including `=`).

An entry line (rule 3) is checked in this order; the first failing check produces the error
and the entry is not stored:

| check | error message |
|---|---|
| line has no `=`, or the key is not valid, or the header is not valid (rule 2) | `syntax error` |
| no section has been opened yet | `key outside section` |
| the key is already stored in the current section | `duplicate key K` |
| the key ends with `_port` and the value is not decimal digits only with value 1..65535 | `invalid port value 'V'` |
| the key ends with `_enabled` and the value is not exactly `true` or `false` | `invalid boolean 'V'` |

(K is the key; V is the stripped value, printed between single quotes, possibly empty `''`.)
A rejected entry is not stored, so a later valid entry with the same key is accepted.
An invalid section header does not change the current section.

## Output

1. One line `line N: <message>` per error, in input order.
2. Then, for every section that exists (opened by at least one valid header), sorted by name
   in ASCII order: a line `[name]`, followed by its stored entries sorted by key in ASCII
   order, each as `key=value` (no spaces added). A section with no entries prints just its header.

Every output line ends with `\n`. Exit code: 2 if there was at least one error, 0 otherwise.

## Examples

### Example 1

Input:
```
; server config
[server]
host = example.org
http_port = 8080

[log]
level=debug
```

Output:
```
[log]
level=debug
[server]
host=example.org
http_port=8080
```

Exit code: 0

### Example 2

Input:
```
name = orphan
[db]
user = admin
user = root
db_port = 70000
db_port = 5432
tls_enabled = yes
 tls_enabled=true
[bad section]
url = a=b
just text
[empty]
	# indented comment
```

Output:
```
line 1: key outside section
line 4: duplicate key user
line 5: invalid port value '70000'
line 7: invalid boolean 'yes'
line 9: syntax error
line 11: syntax error
[db]
db_port=5432
tls_enabled=true
url=a=b
user=admin
[empty]
```

Exit code: 2
