```python
import sys
import re
from itertools import groupby

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    if not lines or lines[0] not in ('encode', 'decode'):
        print('error: unknown mode')
        sys.exit(2)
    mode = lines[0]
    sym = r'[!-/:-~]'
    enc_re = re.compile(sym + '*')
    dec_re = re.compile(r'(?:[1-9][0-9]*' + sym + r')*')
    pair_re = re.compile(r'([1-9][0-9]*)(' + sym + ')')
    out = []
    bad = False
    for line in lines[1:]:
        if mode == 'encode':
            if enc_re.fullmatch(line):
                out.append(''.join(str(len(list(g))) + k for k, g in groupby(line)))
            else:
                out.append('error')
                bad = True
        else:
            if dec_re.fullmatch(line):
                out.append(''.join(s * int(c) for c, s in pair_re.findall(line)))
            else:
                out.append('error')
                bad = True
    sys.stdout.write(''.join(o + '\n' for o in out))
    sys.exit(1 if bad else 0)

main()
```