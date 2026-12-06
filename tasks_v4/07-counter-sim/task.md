# 07 — Service hall simulation

Simulate customers queueing for the counters of a service hall, print the log of every
event in time order, then statistics.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only.
- Lines are numbered from 1. Tokens are separated by one or more spaces; leading and
  trailing spaces are allowed. Every line must hold a header or a customer: there are no
  blank lines (a line with no token is invalid).
- Line 1 is the header `counters S`, where S is one or more characters, each `R` or `V`.
  Character i (from 1) describes counter i: `R` is a regular counter (serves anybody),
  `V` is a VIP-only counter (serves only VIP customers).
- Every following line is a customer: `T ID SERVICE CLASS PATIENCE`
  - `T`: arrival time, a number ≥ 0;
  - `ID`: one or more characters from `a-z 0-9`;
  - `SERVICE`: service duration, a number ≥ 1;
  - `CLASS`: `vip` or `reg`;
  - `PATIENCE`: a number ≥ 1.

  A **number** is 1 to 9 decimal digits (leading zeros allowed: `007` is 7).
- There may be no customer line at all.

## Validation

Lines are checked in input order and the first invalid line is reported. For a line, the
checks are made in this order and the first failing one gives the message:

1. Line 1 (also when the input is empty): not a valid header (exactly the two tokens
   `counters` and S) → `bad header`.
2. A customer line with not exactly 5 tokens, or a token not matching its description
   above → `bad fields`.
3. ID already used by an earlier customer → `duplicate id ID`.
4. T smaller than the T of the previous customer line → `unsorted arrival`
   (equal times are allowed).

On an invalid line the only output is `error line N: <message>` and the exit code is 2.

## Simulation

Time is an integer. Customers arriving at the same time are ordered by input line; "arrival
order" below means input order. A customer **waits** from arrival until a counter starts
serving them; service occupies the counter for SERVICE time units: a customer starting at s
departs at s + SERVICE. A customer still waiting at time T + PATIENCE abandons the queue
at that instant.

The simulation processes, in increasing order, every instant at which something happens.
At an instant t, four steps are made in this order:

1. **Departures**: every customer whose service ends at t departs and frees their counter,
   in increasing counter number.
2. **Abandonments**: every waiting customer with T + PATIENCE = t leaves, in arrival
   order. (So a customer whose patience runs out at the very instant a counter frees up
   leaves without being served.)
3. **Arrivals**: every customer with arrival time t joins the waiting customers, in
   arrival order.
4. **Starts**: the waiting customers are taken in priority order — all VIP customers in
   arrival order, then all regular customers in arrival order. Each one, in turn, takes a
   free counter if there is one it can use:
   - a VIP takes the lowest-numbered free `V` counter; if no `V` counter is free, the
     lowest-numbered free `R` counter;
   - a regular customer takes the lowest-numbered free `R` counter.

   A customer who finds no usable free counter keeps waiting; the next one in priority
   order is still considered. The wait of a started customer is t − T (0 when served at
   arrival).

The **queue length** at instant t is the number of customers still waiting after step 4.
The simulation ends when every customer has arrived and no customer is waiting or in
service.

## Output

First the event log, one line per event, instants in increasing order and, within an
instant, events in the order the four steps produce them:

- `t depart ID C` — ID departs from counter C;
- `t abandon ID`;
- `t arrive ID`;
- `t start ID C` — counter C starts serving ID.

Then the statistics:

```
served N
abandoned A
mean wait W
max queue Q
end E
```

followed by one line `counter C K served N busy B` per counter in increasing C, where K is
the counter's letter (`R` or `V`), N the number of customers it served and B the sum of
their service durations.

- `served`: customers who started service; `abandoned`: customers who abandoned.
- W is the mean wait of the served customers, rounded half away from zero to exactly 2
  digits after the point, computed exactly with integers (`2.50`, `0.33`, `12.00`); `-` if
  no customer was served.
- Q is the largest queue length over all processed instants (0 if there is none).
- E is the last processed instant (0 if there are no customers).

Numbers are printed in decimal without leading zeros. Every output line ends with `\n`.
Exit code 0.

## Examples

### Example 1

Input:
```
counters RV
0 ann 5 reg 10
0 bob 3 vip 10
1 cat 4 vip 2
2 dan 2 reg 4
2 eve 6 reg 1
3 fay 3 vip 4
4 hal 2 vip 5
5 gus 2 reg 5
8 ivy 1 reg 2
```

Output:
```
0 arrive ann
0 arrive bob
0 start bob 2
0 start ann 1
1 arrive cat
2 arrive dan
2 arrive eve
3 depart bob 2
3 abandon cat
3 abandon eve
3 arrive fay
3 start fay 2
4 arrive hal
5 depart ann 1
5 arrive gus
5 start hal 1
6 depart fay 2
6 abandon dan
7 depart hal 1
7 start gus 1
8 arrive ivy
9 depart gus 1
9 start ivy 1
10 depart ivy 1
served 6
abandoned 3
mean wait 0.67
max queue 3
end 10
counter 1 R served 4 busy 10
counter 2 V served 2 busy 6
```

Exit code: 0

### Example 2

Input:
```
counters  V
0 a1 2 vip 1
4 b2 1 reg 3
4 c3 2 vip 9
5 a1 1 reg 2
```

Output:
```
error line 5: duplicate id a1
```

Exit code: 2
