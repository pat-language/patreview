# 18 — Calendar of recurring events

Maintain a calendar of single and recurring events, with cancelled occurrences, and answer
agenda and conflict queries.

## Input

Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. Lines are
numbered from 1, empty ones included. Tokens are separated by one or more spaces; a line may
have leading or trailing spaces. A line with no token is ignored. Every other line is one
command, executed in input order.

## Values

- **NAME**: one or more characters from `A-Z a-z 0-9 _` (case-sensitive).
- **DATE**: `YYYY-MM-DD`, exactly 4, 2 and 2 digits, naming a real day of the Gregorian
  calendar with a year from 1900 to 2100. Leap years are the years divisible by 4, except
  those divisible by 100 and not by 400 (1900 and 2100 are not leap years, 2000 is).
  `2023-02-29`, `2024-4-01` and `2101-01-01` are not dates. 1900-01-01 was a Monday.
- **TIME**: `HH:MM`, exactly 2 and 2 digits, hours 00 to 23, minutes 00 to 59.
- **DURATION**: a number of minutes from 1 to 10080: decimal digits without a leading zero.
- **DAYS**: one or more weekday codes among `MO TU WE TH FR SA SU`, separated by commas
  (no space), in any order, none repeated: `MO,WE,FR`, `SU,MO`.
- **N**: a count from 1 to 9999: decimal digits without a leading zero.

## Commands

| command | effect |
|---|---|
| `event NAME DATE TIME DURATION` | a single event: one occurrence |
| `event NAME DATE TIME DURATION RULE LIMIT` | a recurring event |
| `cancel NAME DATE` | remove the occurrence of NAME starting on DATE |
| `agenda FROM TO` | list the occurrences starting on a day from FROM to TO |
| `conflicts DATE` | list the pairs of overlapping occurrences active on DATE |

RULE is `daily`, `weekly DAYS`, `monthly` or `yearly`; LIMIT is `count N` or `until DATE`.

## Occurrences

Each occurrence of an event starts on its day at TIME and ends DURATION minutes later; the end
may fall on a later day, month or year (even in 2101). DATE is the start date of the event.

- Single event: one occurrence, on DATE.
- `daily`: every day from DATE on.
- `weekly DAYS`: every day from DATE on (DATE included) whose weekday is in DAYS.
- `monthly`: on the day of the month of DATE, every month from DATE's month on; a month
  without that day (the 31st in April, the 30th in February...) has no occurrence.
- `yearly`: on the month and day of DATE, every year from DATE's year on; a February 29
  event has occurrences only in leap years.

The candidate days are taken in increasing order. `count N` keeps the first N of them; `until
U` keeps those on or before U. No occurrence exists after 2100-12-31 (so `count N` may give
fewer than N). A cancelled occurrence still counts towards N: cancelling never adds another
occurrence. An event has at most one occurrence per day.

In the tests, the accepted events have at most 200000 occurrences in total.

## Validation

A command is checked in this order; the first failing check rejects it with the message
given, and a rejected command has no effect:

1. **Shape**, from the number of tokens and the keywords alone → `bad command`. The first
   token must be `event`, `cancel`, `agenda` or `conflicts`. `cancel` and `agenda` take 3
   tokens, `conflicts` 2. `event` takes 5 tokens; or 8 tokens, the 6th being `daily`,
   `monthly` or `yearly`; or 9 tokens, the 6th being `weekly`. With 8 or 9 tokens, the
   next-to-last token must be `count` or `until`.
2. **Values**, left to right: the first token that is not a valid value of its kind gives
   `bad name T`, `bad date T` (FROM, TO and the date after `until` included), `bad time T`,
   `bad duration T`, `bad days T` or `bad count T`, where T is the token as written.
3. **Meaning**:
   - `event`: an event named NAME already exists → `duplicate event NAME`; otherwise, the
     date after `until` is before DATE → `until before start`.
   - `cancel`: no event is named NAME → `unknown event NAME`; otherwise, NAME has no
     occurrence starting on DATE (or it is already cancelled) → `no occurrence NAME DATE`.
   - `agenda`: FROM is after TO → `bad range`.

## Output

A rejected command prints `line L: MESSAGE` (L its line number).

`agenda FROM TO` prints `agenda FROM TO: K`, then one line per occurrence starting on a day from
FROM to TO inclusive (cancelled ones excluded): `START END NAME`, with START and END written
`YYYY-MM-DD HH:MM`. The lines are sorted by start time, then by name in ASCII order.

`conflicts DATE` considers the occurrences **active** on DATE (cancelled ones excluded): those starting before the end of
the day (before the next day's 00:00) and ending after its start (DATE 00:00). An occurrence
ending exactly at 00:00 is not active on that day. Two occurrences **overlap** when each starts
before the other ends; two occurrences of the same event can overlap. Order the active
occurrences by start time, then name. The command prints `conflicts DATE: K`, then one line per
overlapping pair of active occurrences: `START1 NAME1 overlaps START2 NAME2`, where occurrence 1
comes before occurrence 2 in that order; the pairs are sorted by occurrence 1, then by
occurrence 2.

FROM, TO and DATE are printed as written in the command. Every output line ends with `\n`.
Exit code: 1 if at least one command was rejected, otherwise 0.

## Examples

### Example 1

Input:
```
event standup 2024-01-29 09:00 15 weekly MO,WE,FR count 6
event review 2024-01-31 09:10 60
event rent 2024-01-31 08:00 30 monthly count 4
event bday 2024-02-29 20:00 300 yearly until 2032-12-31
event night 2024-02-28 23:30 120 daily count 3
agenda 2024-01-29 2024-02-05
cancel standup 2024-02-02
agenda 2024-02-01 2024-07-31
conflicts 2024-01-31
conflicts 2024-02-29
agenda 2025-01-01 2032-12-31
```

Output:
```
agenda 2024-01-29 2024-02-05: 6
2024-01-29 09:00 2024-01-29 09:15 standup
2024-01-31 08:00 2024-01-31 08:30 rent
2024-01-31 09:00 2024-01-31 09:15 standup
2024-01-31 09:10 2024-01-31 10:10 review
2024-02-02 09:00 2024-02-02 09:15 standup
2024-02-05 09:00 2024-02-05 09:15 standup
agenda 2024-02-01 2024-07-31: 10
2024-02-05 09:00 2024-02-05 09:15 standup
2024-02-07 09:00 2024-02-07 09:15 standup
2024-02-09 09:00 2024-02-09 09:15 standup
2024-02-28 23:30 2024-02-29 01:30 night
2024-02-29 20:00 2024-03-01 01:00 bday
2024-02-29 23:30 2024-03-01 01:30 night
2024-03-01 23:30 2024-03-02 01:30 night
2024-03-31 08:00 2024-03-31 08:30 rent
2024-05-31 08:00 2024-05-31 08:30 rent
2024-07-31 08:00 2024-07-31 08:30 rent
conflicts 2024-01-31: 1
2024-01-31 09:00 standup overlaps 2024-01-31 09:10 review
conflicts 2024-02-29: 1
2024-02-29 20:00 bday overlaps 2024-02-29 23:30 night
agenda 2025-01-01 2032-12-31: 2
2028-02-29 20:00 2028-03-01 01:00 bday
2032-02-29 20:00 2032-03-01 01:00 bday
```

Exit code: 0

### Example 2

Input:
```
event a 2023-02-29 10:00 30
event a 2024-02-29 24:00 30
event a 2024-02-29 10:00 010
event a 2024-02-29 10:00 30 weekly MO,MO count 2
event a 2024-02-29 10:00 30 daily count 0
event a 2024-02-29 10:00 30 daily
event a-b 2023-02-29 24:00 0
event a 2024-02-29 10:00 30 daily until 2024-02-28
event week 2024-12-29 18:00 10080
event a 2024-12-31 23:00 120 daily until 2025-01-02
event long 2024-12-31 06:00 1500 daily count 3
event a 2025-01-01 10:00 5

cancel b 2025-01-01
cancel a 2025-01-03
cancel a 2025-01-01
cancel a 2025-01-01
agenda 2025-01-02 2025-01-01
conflicts 2025-01-01
   agenda   2024-12-30   2025-01-05
schedule a
```

Output:
```
line 1: bad date 2023-02-29
line 2: bad time 24:00
line 3: bad duration 010
line 4: bad days MO,MO
line 5: bad count 0
line 6: bad command
line 7: bad name a-b
line 8: until before start
line 12: duplicate event a
line 14: unknown event b
line 15: no occurrence a 2025-01-03
line 17: no occurrence a 2025-01-01
line 18: bad range
conflicts 2025-01-01: 5
2024-12-29 18:00 week overlaps 2024-12-31 06:00 long
2024-12-29 18:00 week overlaps 2024-12-31 23:00 a
2024-12-29 18:00 week overlaps 2025-01-01 06:00 long
2024-12-31 06:00 long overlaps 2024-12-31 23:00 a
2024-12-31 06:00 long overlaps 2025-01-01 06:00 long
agenda 2024-12-30 2025-01-05: 5
2024-12-31 06:00 2025-01-01 07:00 long
2024-12-31 23:00 2025-01-01 01:00 a
2025-01-01 06:00 2025-01-02 07:00 long
2025-01-02 06:00 2025-01-03 07:00 long
2025-01-02 23:00 2025-01-03 01:00 a
line 21: bad command
```

Exit code: 1
