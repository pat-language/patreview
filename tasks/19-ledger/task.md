# 19 — Bank ledger

Apply a sequence of banking commands to a set of accounts, reporting every rejected
command, then print the final balances.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens are separated by one or more spaces. A line with no token
  is ignored.
- An **account** name is one or more characters from `A-Z a-z 0-9 _`.
- An **amount** is one or more decimal digits, a `.`, and exactly two decimal digits
  (`12.50`, `0.05`, `007.00`), with a value greater than zero. Work in integer cents.

## Commands

| command | effect |
|---|---|
| `open ACC` | create account ACC with balance 0.00 |
| `deposit ACC AMT` | add AMT to ACC |
| `withdraw ACC AMT` | subtract AMT from ACC |
| `transfer FROM TO AMT` | subtract AMT from FROM and add it to TO |
| `balance ACC` | print the balance of ACC |

A line whose first token is not one of these five words, or with the wrong number of tokens,
or with an invalid account name or amount, is rejected with `bad command`.

Otherwise the command is checked in this order; the first failing check rejects it with
the given message and the command has no effect:

1. `open`: ACC already exists → `account exists ACC`.
2. Every other command: each named account must exist, checked left to right → `unknown account X`
   (X is the first missing one).
3. `transfer` with FROM equal to TO → `same account`.
4. `withdraw` and `transfer`: the balance of the debited account is lower than AMT → `insufficient funds`.
   (Withdrawing exactly the whole balance is allowed; balances never become negative.)

## Output

- For each rejected command: `line N: <message>`.
- For each successful `balance ACC`: `ACC BAL`.
- These lines appear in input order. After the last command, a line `---`, then one line
  `ACC BAL` per existing account, sorted by name in ASCII order.

`BAL` is the balance in units with exactly two digits after the point and no leading zeros
in the integer part (`0.00`, `7.50`, `1234.05`). Every output line ends with `\n`. Exit code 0.

## Examples

### Example 1

Input:
```
open alice
open bob
deposit alice 100.00
transfer alice bob 30.50
balance bob
withdraw bob 40.00
```

Output:
```
bob 30.50
line 6: insufficient funds
---
alice 69.50
bob 30.50
```

Exit code: 0

### Example 2

Input:
```
open A
open A
deposit B 1.00
deposit A 1.5
deposit A 007.25
transfer A carol 1.00
transfer A A 1.00
withdraw A 7.25
open Bob extra
  balance   A
pay A 1.00
deposit A 0.00
```

Output:
```
line 2: account exists A
line 3: unknown account B
line 4: bad command
line 6: unknown account carol
line 7: same account
line 9: bad command
A 0.00
line 11: bad command
line 12: bad command
---
A 0.00
```

Exit code: 0
