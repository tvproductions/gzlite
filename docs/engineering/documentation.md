# Documentation requirements

Maintainer direction, December 28, 2026: "gzlite needs new instructions for adopters on
documentation expectations", with manpages for commands as gzkit has them. Applies to
Python adopters in both lanes. Discussion: [issue 33](https://github.com/tvproductions/gzlite/issues/33).

**Documentation is part of the change.** A command, option or setting that nobody can look
up is unfinished work.

## What to document

| The project has | It must have | Where, unless the project already has a place |
| --- | --- | --- |
| Commands | A manpage for each command, and an index | `docs/manpages/` |
| A public Python interface | An entry for each public name | One reference page |
| Settings an operator can change | Each name, its default, its variable and what it does | Beside the [settings contract](../project-configuration.md) |
| A task that takes several steps | A how-to guide, linked from a page people already read | `docs/` |

Keep one home for each fact and link to it. An internal script with one maintainer, a
library with no commands, or a page with no settings needs no empty document.

## Rules

1. **Same change.** A change to a command, option, exit code, setting, output or public name
   changes its documentation in the same commit or pull request. Do not file it as a follow-up.
2. **A manpage for each command.** Use the [form below](#the-form-of-a-manpage).
3. **Help that stands alone.** `--help` exits 0 on every command. It shows one or two
   sentences on what the command does, the usage, every option in one line of at most 80
   characters, and at least one example.
4. **JSON.** A command that reports something offers `--json`. Record the reason where one does not.
5. **Real examples.** Run each example before it is merged and copy its output from that run.
   Use invented data. Never paste a secret, a private path or a real person's details.
6. **Honest limits.** Say on the page what is not supported and what was not tried. A limit
   that a user can meet does not belong only in an evidence record.
7. **A check.** The project's routine unittest suite [compares the manpages with the
   program](#compare-the-manpages-with-the-program) in both directions.

A reviewer judges whether the words are clear and true. The check only finds what is
missing or left over.

## The form of a manpage

Name the file after the command's words, joined with hyphens: `example-suite report build`
is in `docs/manpages/report-build.md`. Use these headings in this order.

````markdown
# example-suite report build

Builds the monthly report from the readings on file.

## Usage

```text
example-suite report build month [--output-dir DIR] [--json]
```

## Description

What it reads and writes, what it leaves alone, and what the JSON holds.

## Options

| Option | Meaning |
| --- | --- |
| `month` | The month to report, as `2026-01` |
| `--output-dir` | Where to put the report. By default, `reports` |
| `--json` | Print JSON |

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | The report was built |
| 1 | There are no readings for that month |
| 2 | Typed wrongly |

## Examples

```console
$ example-suite report build 2026-01
reports/2026-01.html: 31 readings
```

## See also

[`example-suite report list`](report-list.md)
````

`docs/manpages/index.md` lists every manpage with one line on what the command does, and
holds what is true of all of them, such as shared options and exit codes. When a command is
renamed or removed, move or delete its manpage in the same change.

These are Markdown pages. Installed `man` pages are optional.

## Compare the manpages with the program

Copy this into the project's tests and change the first two names. It reads the project's
own argparse parser, so GZ Lite needs to know nothing about it. `gzlite verify` runs it
with the rest of the suite.

```python
import argparse
import re
import unittest
from collections.abc import Iterator
from pathlib import Path

from example_suite.cli import build_parser

MANPAGES = Path("docs/manpages")
HEADINGS = ["Usage", "Description", "Options", "Exit codes", "Examples", "See also"]


def commands(
    parser: argparse.ArgumentParser, words: tuple[str, ...] = ()
) -> Iterator[tuple[tuple[str, ...], argparse.ArgumentParser]]:
    """Each command a person can run, with the words that follow the program's name."""
    groups = [item for item in parser._actions if isinstance(item, argparse._SubParsersAction)]
    if not groups:
        yield words, parser
    for group in groups:
        for word, inner in group.choices.items():
            yield from commands(inner, (*words, word))


def typed(parser: argparse.ArgumentParser) -> set[str]:
    """Long options, or the short one where there is no other, and the other words by name."""
    found = set()
    for item in parser._actions:
        if not isinstance(item, argparse._HelpAction):
            found.add(max(item.option_strings, key=len, default=str(item.metavar or item.dest)))
    return found


class ManpageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = build_parser()
        self.commands = {"-".join(words): (words, item) for words, item in commands(self.parser)}

    def test_every_command_has_a_manpage_and_none_is_left_over(self) -> None:
        pages = {path.stem for path in MANPAGES.glob("*.md")} - {"index"}
        self.assertTrue(self.commands)
        self.assertEqual(pages, set(self.commands))

    def test_each_manpage_agrees_with_its_command(self) -> None:
        index = (MANPAGES / "index.md").read_text(encoding="utf-8")
        for name, (words, parser) in self.commands.items():
            command = " ".join((self.parser.prog, *words))
            with self.subTest(command=command):
                page = (MANPAGES / f"{name}.md").read_text(encoding="utf-8")
                found = re.findall(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", page, re.S | re.M)
                self.assertTrue(page.startswith(f"# {command}\n"))
                self.assertEqual([heading for heading, _ in found], HEADINGS)
                parts = dict(found)
                listed = set(re.findall(r"^\| `([^`]+)`", parts["Options"], re.M))
                self.assertEqual(listed, typed(parser))
                self.assertIn(f"$ {command}", parts["Examples"])
                self.assertIn(f"]({name}.md)", index)
```

It uses three of argparse's internal names, because argparse offers no public way to list a
parser's commands. A command with an alias needs one manpage: leave the alias out in
`commands`. A project that builds its commands without argparse writes the same comparison
against its own list.

Prove the check once. Remove an option's row, then a whole manpage, then add a manpage for
no command, and see it fail each time.

## Take this up in an existing project

Apply the rules at once to each command that is added or changed. At the next adoption or
reconciliation, list the commands without a manpage and write the rest, then turn the check
on. Until then, report the gap as an open requirement with an owner and a date to look
again. Keep an existing documentation system and its headings if they hold the same facts,
and record that choice as an [informed departure](application-foundations.md#warnings-and-informed-departures).

## What this leaves in gzkit

The rules are adapted from gzkit at `f0f1b92a41c86d4531de3cfd6f3caa9990c46b21`: its
[command doctrine](https://github.com/tvproductions/gzkit/blob/f0f1b92a41c86d4531de3cfd6f3caa9990c46b21/.gzkit/rules/cli.md),
[documentation covenant](https://github.com/tvproductions/gzkit/blob/f0f1b92a41c86d4531de3cfd6f3caa9990c46b21/.gzkit/rules/gate5-runbook-code-covenant.md),
[manpages](https://github.com/tvproductions/gzkit/tree/f0f1b92a41c86d4531de3cfd6f3caa9990c46b21/docs/user/manpages)
and [example check](https://github.com/tvproductions/gzkit/blob/f0f1b92a41c86d4531de3cfd6f3caa9990c46b21/.gzkit/chores/test-manpage-examples/CHORE.md).
Its lanes, gates, attestation, coverage manifest, runbooks, receipts, the skill for each
command and exit code 3 stay in gzkit.
