# 20 — In-memory file system shell

Run shell commands on an in-memory tree of directories and text files, printing what they print and
an error line for each command that fails.

## Input

- Lines are terminated by `\n`; the input, when non-empty, ends with `\n`. ASCII only. At most
  20000 lines.
- Lines are numbered from 1. Tokens are separated by one or more spaces (leading and trailing spaces
  allowed). A line with no token is ignored.
- At the start the file system holds only the root directory `/`, which is also the **working
  directory**.

## Paths

A **path** token is one or more characters from `A-Z a-z 0-9 . _ - /` that does not start with `-`.
It is **absolute** if it starts with `/`, otherwise relative. Splitting it on `/` and dropping the
empty pieces gives its **components** (so repeated and trailing slashes are ignored: `//a///b/` has
components `a`, `b`; `/` and `///` have none). A component `.` means the current directory, `..`
its parent (the parent of the root is the root), anything else is a **name**.

**Resolving** a path: start at the root (absolute) or the working directory (relative), then take the
components from left to right. If the current node is a file when a component remains to be taken
(whatever that component is, `.` and `..` included), resolution fails with `Not a directory`. A name
that is not an entry of the current directory fails with `No such file or directory`. Otherwise
move to `.`, `..` or the entry. The node reached is the path's **target**.

Commands that **create** an entry use the **creating form**: first resolve the path made of all
components but the last (the **parent path**; with the same start, so a path without components or
with a single one starts and ends at its starting directory); it fails as above, and also with
`Not a directory` if it reaches a file. Then:

- if there is no component, or the last one is `.` or `..`, the target is the existing directory
  that the full path resolves to;
- otherwise the last component is the new entry's **name** in that parent directory; the target is
  the entry of that name if it exists, else there is none.

Every other command argument (`cat`, `ls`, `cd`, `rm`, `rmdir`, SRC of `mv` and `cp`) is resolved;
a failure of resolution is the command's error.

## Commands

| command | effect |
|---|---|
| `mkdir PATH` | create a directory (creating form). Target exists → `File exists`. |
| `mkdir -p PATH` | walk the components from left to right as in resolving, but a missing name is created as an empty directory and walking continues into it; a file met when a component remains → `Not a directory`; if the walk ends on a file → `File exists`. Directories created before an error remain. Ending on an existing directory is not an error. |
| `touch PATH` | creating form: if there is no target, create an empty file; otherwise do nothing. |
| `write PATH [WORD...]` | creating form. The target is a directory → `Is a directory`. Otherwise the file's content becomes the words after PATH joined by single spaces (empty if none), creating the file if there is no target. The words may contain any non-space characters. |
| `cat PATH` | print the file's content as one line. Target is a directory → `Is a directory`. |
| `ls [PATH]` | PATH defaults to `.`. A directory: print its entries' names, one per line, sorted by ASCII code, each directory's name followed by `/` (an empty directory prints nothing). A file: print its name. |
| `cd PATH` | the target becomes the working directory. A file → `Not a directory`. |
| `pwd` | print the absolute path of the working directory: `/`, or `/` followed by the names from the root down joined by `/` (`/a/b`). |
| `rm PATH` / `rm -r PATH` | remove the target (with `-r`, a directory with everything inside it). Checks: the target is the working directory or one of its ancestors (the root always is) → `Device or resource busy`; then a directory without `-r` → `Is a directory`. |
| `rmdir PATH` | remove an empty directory. Checks: the target is a file → `Not a directory`; then busy as for `rm`; then it has entries → `Directory not empty`. |
| `mv SRC DST` | move or rename (see below). |
| `cp SRC DST` / `cp -r SRC DST` | copy (see below); `-r` is needed to copy a directory, which copies everything inside it. |
| `tree` | print the whole tree (see Output). |

The flag, when present, is exactly `-p` or `-r` and comes right after the command word. A line that
is not one of these forms (unknown command word, a flag the command does not take, wrong number of
arguments, an argument that is not a valid path; `write`'s words excepted) is rejected with
`bad command`.

**`mv` and `cp`.** The checks are made in this order; the first failure is the command's error:

1. Resolve SRC (its failure is reported for SRC). For `mv`: SRC's target is the working directory
   or one of its ancestors → `Device or resource busy` (for SRC). For `cp`: it is a directory and
   there is no `-r` → `Is a directory` (for SRC).
2. Apply the creating form to DST (failures reported for DST). If its target exists and is a
   directory, the destination is the entry named like SRC's target inside that directory; otherwise
   the destination is the name DST designates in its parent directory (when SRC's target is the
   root, which has no name, step 4 fails). From here on, failures are reported for DST.
3. The destination entry exists and is SRC's target itself → `Invalid argument`.
4. SRC's target is a directory and the destination's parent directory is that directory or one of
   its descendants → `Invalid argument`.
5. The destination entry exists: SRC is a file and it is a file → it is replaced; SRC is a file and
   it is a directory → `Is a directory`; SRC is a directory and it is a file → `Not a directory`;
   both are directories → `File exists`.

Then `mv` detaches SRC's target and attaches it as the destination (renamed to the destination's
name, with everything inside it), and `cp` attaches a copy there. A failed command changes nothing
(except directories already created by `mkdir -p`).

## Output

- Lines printed by `cat`, `ls`, `pwd` and `tree`, and one line for each failed command:
  `line N: CMD: PATH: MESSAGE` where CMD is the command word and PATH the path argument the failure is
  reported for, as written on the line; or `line N: bad command`. All in input order.
- `tree` prints `/`, then every entry of the file system in depth-first order: a directory's entries
  sorted by ASCII code, each directory's own line followed immediately by its contents. Each line is
  2 × depth spaces (depth 1 for an entry of the root) then the name, with `/` after a directory's
  name.

Every output line ends with `\n`. Exit code: 1 if any command failed or was rejected, 0 otherwise.

## Examples

### Example 1

Input:
```
mkdir -p /docs/old//drafts/
write docs/readme.txt hello   big world
cd /docs/old
touch notes
cp ../readme.txt drafts/copy.txt
mv notes ../..
pwd
cd ../..
ls
ls docs/old/drafts/
cat docs//old/drafts/copy.txt
mv docs/readme.txt /docs/old/drafts/copy.txt
cp -r docs/old backup
rm -r docs/old
tree
```

Output:
```
/docs/old
docs/
notes
copy.txt
hello big world
/
  backup/
    drafts/
      copy.txt
  docs/
  notes
```

Exit code: 0

### Example 2

Input:
```
mkdir a
mkdir a/b/c
touch a/f
mkdir a/f/x
cd a/f
ls a/f/..
mkdir -p a/f
cat a
rm a
mv a a/b
mv a /a
rmdir /
mkdir -p a/b/c
rmdir a/b
cd a/b
rm -r ../b
mv /a/f /a/b/c
cp -r c /a/b/c/f
mv c x y
rm -x c
cd ..
pwd
write c hi
cp -r b ..
mkdir ./
cp c b
mv zz/y b
cat c
tree
```

Output:
```
line 2: mkdir: a/b/c: No such file or directory
line 4: mkdir: a/f/x: Not a directory
line 5: cd: a/f: Not a directory
line 6: ls: a/f/..: Not a directory
line 7: mkdir: a/f: File exists
line 8: cat: a: Is a directory
line 9: rm: a: Is a directory
line 10: mv: a/b: Invalid argument
line 11: mv: /a: Invalid argument
line 12: rmdir: /: Device or resource busy
line 14: rmdir: a/b: Directory not empty
line 16: rm: ../b: Device or resource busy
line 18: cp: /a/b/c/f: Invalid argument
line 19: bad command
line 20: bad command
/a
line 25: mkdir: ./: File exists
line 26: cp: b: Is a directory
line 27: mv: zz/y: No such file or directory
hi
/
  a/
    b/
      c/
        f
    c
  b/
    c/
      f
```

Exit code: 1
