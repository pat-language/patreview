```python
import sys, re

def main():
    data = sys.stdin.read().split('\n')
    if data and data[-1] == '':
        data.pop()
    NAME = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')
    INT = re.compile(r'^-?[0-9]{1,18}$')
    REG = re.compile(r'^r[0-7]$')
    needs = {'push':0,'pop':1,'dup':1,'swap':2,'over':2,'add':2,'sub':2,'mul':2,
             'div':2,'mod':2,'eq':2,'lt':2,'load':0,'store':1,'peek':1,'poke':2,
             'jmp':0,'jz':1,'jnz':1,'call':0,'ret':0,'print':1,'halt':0}
    opkind = {'push':'int','load':'reg','store':'reg','jmp':'lab','jz':'lab','jnz':'lab','call':'lab'}
    parsed = []  # (lineno, labels, instr tokens)
    for i, line in enumerate(data, 1):
        line = line.split(';', 1)[0]
        toks = line.split(' ')
        toks = [t for t in toks if t]
        if not toks:
            continue
        k = 0
        while k < len(toks) and toks[k].endswith(':'):
            k += 1
        parsed.append((i, toks[:k], toks[k:]))
    errors = {}
    labels = {}
    prog = []
    pending = []
    # pass 1
    for ln, labs, ins in parsed:
        errs = errors.setdefault(ln, [])
        for t in labs:
            name = t[:-1]
            if not NAME.match(name):
                errs.append("bad label " + t)
            elif name in labels or name in pending:
                errs.append("duplicate label " + name)
            else:
                pending.append(name)
        if ins:
            for n in pending:
                labels[n] = len(prog)
            pending = []
            prog.append((ln, ins))
    for n in pending:
        labels[n] = len(prog)
    # pass 2
    for ln, ins in prog:
        errs = errors[ln]
        m = ins[0]
        if m not in needs:
            errs.append("unknown instruction " + m)
            continue
        want = 1 if m in opkind else 0
        ops = ins[1:]
        if len(ops) < want:
            errs.append("missing operand"); continue
        if len(ops) > want:
            errs.append("too many operands"); continue
        if want:
            o = ops[0]
            kd = opkind[m]
            if kd == 'int' and not INT.match(o):
                errs.append("bad number " + o)
            elif kd == 'reg' and not REG.match(o):
                errs.append("bad register " + o)
            elif kd == 'lab':
                if not NAME.match(o):
                    errs.append("bad label " + o)
                elif o not in labels:
                    errs.append("undefined label " + o)
    out = []
    if any(errors.values()):
        for ln in sorted(errors):
            for e in errors[ln]:
                out.append("line %d: %s" % (ln, e))
        sys.stdout.write('\n'.join(out) + '\n')
        sys.exit(2)
    code = []
    for ln, ins in prog:
        m = ins[0]
        arg = None
        if m in opkind:
            o = ins[1]
            k = opkind[m]
            arg = int(o) if k == 'int' else (int(o[1]) if k == 'reg' else labels[o])
        code.append((ln, m, arg))
    st = []
    cs = []
    reg = [0]*8
    mem = [0]*256
    pc = 0
    steps = 0
    n = len(code)
    while pc < n:
        ln, m, arg = code[pc]
        err = None
        if steps >= 100000:
            err = "step limit exceeded"
        elif len(st) < needs[m]:
            err = "stack underflow"
        elif m in ('div', 'mod') and st[-1] == 0:
            err = "division by zero"
        elif m == 'peek' and not 0 <= st[-1] <= 255:
            err = "bad address %d" % st[-1]
        elif m == 'poke' and not 0 <= st[-1] <= 255:
            err = "bad address %d" % st[-1]
        elif m == 'call' and len(cs) >= 256:
            err = "call stack overflow"
        elif m == 'ret' and not cs:
            err = "call stack empty"
        if err:
            out.append("runtime error at line %d: %s" % (ln, err))
            sys.stdout.write('\n'.join(out) + '\n')
            sys.exit(1)
        steps += 1
        npc = pc + 1
        if m == 'push': st.append(arg)
        elif m == 'pop': st.pop()
        elif m == 'dup': st.append(st[-1])
        elif m == 'swap': st[-1], st[-2] = st[-2], st[-1]
        elif m == 'over': st.append(st[-2])
        elif m in ('add','sub','mul','div','mod','eq','lt'):
            b = st.pop(); a = st.pop()
            if m == 'add': r = a + b
            elif m == 'sub': r = a - b
            elif m == 'mul': r = a * b
            elif m in ('div', 'mod'):
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                r = q if m == 'div' else a - b * q
            elif m == 'eq': r = 1 if a == b else 0
            else: r = 1 if a < b else 0
            st.append(r)
        elif m == 'load': st.append(reg[arg])
        elif m == 'store': reg[arg] = st.pop()
        elif m == 'peek': st.append(mem[st.pop()])
        elif m == 'poke':
            a = st.pop(); v = st.pop(); mem[a] = v
        elif m == 'jmp': npc = arg
        elif m == 'jz':
            if st.pop() == 0: npc = arg
        elif m == 'jnz':
            if st.pop() != 0: npc = arg
        elif m == 'call':
            cs.append(pc + 1); npc = arg
        elif m == 'ret': npc = cs.pop()
        elif m == 'print': out.append(str(st.pop()))
        elif m == 'halt':
            break
        pc = npc
    out.append("halted after %d steps" % steps)
    sys.stdout.write('\n'.join(out) + '\n')

main()
```