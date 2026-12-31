# The conformance suite

This directory is the conformance suite of ltr8-internet: cases of texts, values and answers, in
JSON, that every port must answer as stated. Each port has one test, its reader, that reads every
file here and checks every case against the library. This README is everything a reader's author
needs. Its first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options, values,
reasons and families.

A port reads the suite at a hub commit it pins, or a checkout the hub's checker has passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## What a refusal holds

A refusal holds nothing of the input, in every port: the contract's Judging a case states the rule.
It holds no part of a URI or IRI reference, and so no userinfo, masked or not. A caller that shows a
reference quotes it itself, and masks what it must.

## The formats

| Format | Reads | Standard | Value | Writes |
|---|---|---|---|---|
| `ipv4` | an IPv4 address | RFC 3986 section 3.2.2's `IPv4address` | its 4 octets | the dotted quad |
| `ipv6` | an IPv6 address | RFC 4291 section 2.2 | its 16 octets | RFC 5952's text |
| `cidr4`, `cidr6` | a network | RFC 4632, RFC 4291 section 2.3 | `{"address", "prefix_length"}` | the address's text, `/`, the length |
| `cidr4-network`, `cidr6-network` | a network, by the library's network parser | the same | the same | the same |
| `eui48`, `eui64` | an EUI-48 or EUI-64 address | RFC 9542 section 1.1 | its 6 or 8 octets | RFC 9542 section 1.1's text |
| `host-name` | a host name | RFC 1123 section 2.1, IDNA2008 (RFC 5890 to 5893), RFC 3492 | `{"ascii", "unicode"}` | `unicode` |
| `host` | a host name, a dotted quad or an IPv6 address | RFC 3987's `ihost`, with a DNS name | below | below |
| `mailbox` | a mailbox | RFC 5321 section 4.1.2, by the owner's ruling (below) | `{"domain", "local_part"}` | its text, as given (A write) |
| `uri-reference` | a URI reference | RFC 3986 Appendix A's `URI-reference` | its components | its text, as given (A write) |
| `iri-reference` | an IRI reference | RFC 3987 section 2.2's `IRI-reference` | its components | its text, as given (A write) |
| `punycode` | the Punycode an A-label carries after its `xn--` | RFC 3492, with IDNA's parameters (section 5) | the text it decodes to | the text's Punycode |
| `uri-template` | a URI Template | RFC 6570 section 2's `URI-Template`, Level 4's grammar | `{"level", "variables"}` | its text, as given (A write) |
| `uri-template-expansion` | nothing: a template and its variables are a `value` | RFC 6570 section 3 | `{"template", "variables"}` | the expansion |
| `host-port` | a host and an optional port | RFC 3986 sections 3.2.2 and 3.2.3's `host [":" port]`, the host as `host` reads it | `{"host", "port"}` | below |

A value's octets are lower-case base16. Every accepted case of a format that writes a text of its
own holds `written`, the write of the value read under the case's options. `ipv4`, `ipv6`, `cidr4`,
`cidr6`, `cidr4-network`, `cidr6-network`, `eui48`, `eui64`, `host-name`, `host-port` and
`punycode` also write a case's `value`, and `uri-template-expansion` writes a `value` alone. The
value of `mailbox`, `uri-reference`, `iri-reference` and `uri-template` holds its text as given, and
is written as that text, so no case of them holds `written` or a `value`: its write is the write of
a text (A write).

- **Addresses.** A `dec-octet` is `0` to `255` with no leading zero; nothing else is read: no
  short form, no octal or hexadecimal, no zone identifier, no character beyond ASCII. An IPv6
  address is RFC 4291's text forms: eight groups of one to four hexadecimal digits in either case,
  `::` once for one or more zero groups, and a dotted quad in the last 32 bits. It is written as
  RFC 5952 section 4 says: lower case, no leading zero in a group, the longest run of two or more
  zero groups compressed, the first where two are as long. The last 32 bits are written as a dotted
  quad under the IPv4-mapped prefix `::ffff:0:0/96` alone; RFC 5952 section 5 recommends mixed
  notation for every well-known prefix, and the `choice-ipv6-mixed` family holds the others.
- **Networks.** A network's text is an address of the family, `/`, and a prefix length of one to
  three decimal digits with no leading zero, at most the family's width. Its value is the address
  as written, host bits kept, and the length; it is written as the address's text, `/`, and the
  length.
- **EUIs.** Six or eight octets, each two hexadecimal digits in either case, separated by `-`
  throughout or, the library's choice, `:` throughout (`choice-eui-colon`). An EUI is written in
  RFC 9542 section 1.1's form, whatever the spelling read: two upper-case hexadecimal digits an
  octet, separated by `-`.
- **Host names.** Labels separated by `.`. ASCII letters are folded to lower case before anything
  is judged. A label of ASCII is an A-label where it begins `xn--`, and otherwise letters, digits
  and hyphens, not beginning or ending with a hyphen, with no `--` in its third and fourth places
  (RFC 5890 section 2.3.1). An A-label's rest is Punycode (RFC 3492) decoding to a label holding a
  character beyond ASCII, which is a U-label by the checks below and encodes back to the same
  rest. A label holding a character beyond ASCII is a U-label: in NFC, no `--` in its third and
  fourth places, no hyphen first or last, no combining mark first, and every code point permitted
  where it stands by RFC 5892 (`PVALID`, or `CONTEXTJ` and `CONTEXTO` where Appendix A's rule
  holds). A label is at most 63 octets as an A-label; the name at most 253 as A-labels. Where any
  label holds a character of Bidi_Class R, AL or AN, every label meets RFC 5893 section 2's Bidi
  rule. Nothing is mapped: UTS #46 is not applied (`choice-host-name`).
- **A host name's value** is `ascii`, the name with each internationalized label as its A-label,
  and `unicode`, with each as its U-label, both lower case; it is written as `unicode`.
- **A host** whose text begins `[` or holds `:` is an IPv6 address, bracketed or bare; otherwise
  an IPv4 address; otherwise, where it is digits and dots, refused as no IPv4 address; otherwise a
  host name. Its value is `{"kind": "name", "ascii", "unicode"}`, `{"kind": "ipv4", "octets"}`
  or `{"kind": "ipv6", "octets"}`; it is written as the name's `unicode` or the address's text,
  without brackets. A bare IPv6 address and a refused zone identifier are the library's choices
  (`choice-host`): RFC 3986's host brackets every IPv6 address, and RFC 6874 adds a zone
  identifier to a URI's, which the owner has ruled out.
- **A mailbox** is `local-part "@" domain`, by the owner's ruling: an SMTP mailbox. The local part
  is RFC 5322 section 3.2.3's `dot-atom-text`, at most 64 octets of UTF-8 (RFC 5321 section
  4.5.3.1.1). The domain is a host name, as `host-name` reads it, of ASCII. The value is the text
  either side of the first `@`, as written. Quoted local parts, comments and folding white space,
  RFC 5322's obsolete forms and address literals are refused in every mode (`choice-mailbox`).
- **Punycode** is RFC 3492's: the basic code points before the last `-` are copied, where any
  are, and that `-` is consumed only then (section 6.2), so a text whose only `-` is its first
  reads the `-` as a digit; what follows is integers of base-36 digits, either case, each
  inserting one code point. The integers are held to 2^31 - 1, the library's maxint (section
  6.4), and a decoded code point beyond U+10FFFF, or a surrogate, by the library's choice, is
  refused. A text with no delimiter is digits alone: `abc` reads to U+0082 U+0081 U+0080. Its
  value is the text decoded, and it is written by section 6.3: basic code points as given, then
  `-` where there is any, digits in lower case. Nothing is judged of the text decoded: it is
  RFC 3492's alone, and IDNA2008's checks are `host-name`'s.
- **A reference** is read by RFC 3986 Appendix A's grammar, or RFC 3987 section 2.2's, which adds
  `ucschar` where `unreserved` stands and `iprivate` in the query. Nothing is resolved,
  normalised, case-folded or percent-decoded. Its value is an object of the components present,
  each the substring the text holds: `scheme`, `userinfo`, `host`, `host_kind` (`reg-name`,
  `ipv4`, `ipv6` or `ip-future`, the host an IP literal's text without its brackets), `port`,
  `path` (always present, perhaps empty), `query`, `fragment`, and `relative`, true where there is
  no scheme. A host that matches `IPv4address` is one (section 3.2.2); otherwise it is a
  registered name. RFC 3987 section 4's bidirectional rules are not checked. A reference is
  written as its text, so no case holds `written`; a conversion to a platform's own URI type is
  no part of the suite, being each platform's own.
- **A URI Template** is read by RFC 6570 section 2's grammar, Level 4's, as section 2 asks of a
  processor of any level. Its value is `level`, the lowest of section 1.2's levels holding it,
  and `variables`, the names it holds in the order of their first use, each once, as written: a
  percent-encoded triplet in a name is part of it (section 2.3). Level 1 is expressions of no
  operator and one name with no modifier, and a template of no expression; level 2 adds `+` and
  `#`; level 3 adds the other five operators and more than one name in an expression; level 4
  adds a modifier. A template is written as its text, so no case holds `written`.
- **An expansion** is asked of a `value` alone: `{"template", "variables"}`. The reader reads
  the template as `uri-template` does, with no option, and the checker holds every case's
  template to be one it reads; then it expands it with `variables`, an object whose every name is
  defined. A variable is a text; a list, an array of texts; or a map, an array of pairs, each an
  array of two texts, a name and a value, in the order the map expands in: section 2.4.2 leaves
  the order to the caller, so a case states it. A name the object does not hold is undefined, and
  so is `[]`, an empty list or map (section 2.3), which a reader may make either. The text written
  is the expansion of section 3.2.1, which is normative where Appendix A's hints differ: a map's
  names are encoded as its values are, and an exploded pair whose value is empty is its name
  alone but under `?` and `&`. A prefix counts a value's code points (section 2.4.1), so a `%`
  and two hexadecimal digits that `+` and `#` pass are passed only where the prefix holds all
  three, and a `%` it cuts from its digits is encoded. The expansion is refused, naming no index,
  for `PREFIX_OF_COMPOSITE`, a prefix modifier on a defined list or map, by the owner's ruling
  (section 2.4.1 says only that a prefix is not applicable to one); and for `NOT_UNICODE`, a lone
  surrogate in what is expanded, which no UTF-8 encodes: one beyond a prefix's cut is not
  expanded, and refuses nothing. Every refused case states its reason, and a reader may hold the
  port's refusal to it. A port's refusal carries the index of the variable's name in the
  template, which no case states, a `value` having no position, and no reader checks. The
  ordering of refusals within one expansion is asked by no case.
- **A host and port** is `host [":" port]`. The delimiters are found first: a text beginning `[`
  has the host to the first `]`, which only `:` or the end may follow; any other has the host to
  the first `:`, and a second `:` is an IPv6 address written without the brackets RFC 3986
  section 3.2.2 requires. Then the host is read as `host` reads it, so that an IPv6 address is
  bracketed alone; then the port's characters, digits alone; then its value, 0 to 65535 (RFC 6335
  section 6), leading zeros read as the number. An empty port is no port (section 3.2.3; section
  6.2.3 holds `http://example.com:/` the same as `http://example.com/`). The value is `host`, as
  `host`'s value, and `port`, absent where there is none. It is written as the host's text, an
  IPv6 address in brackets, then `:` and the port in decimal where there is one. An empty host,
  an IPvFuture literal and a port above 65535, which RFC 3986 reads, are refused by the owner's
  ruling (`choice-host-port`).

**A text given as octets** is read as its UTF-8, in a port whose string is octets, as Go's is, or
whose read takes either, as a read in Rust may. Octets that are no UTF-8 are read as Unicode
section 3.9 reads them: each maximal subpart of an ill-formed sequence, the octets one U+FFFD
stands for, is a character by itself that no format admits, as a lone surrogate is. It is refused
where a lone surrogate would be, for the same reason, at its first octet. What is well formed is
RFC 3629 section 4's `UTF8-octets`, so each octet of an overlong form, of a surrogate's three
octets and of a value beyond U+10FFFF is a maximal subpart, and a character cut short, as E2 82,
is one. The 63 characters and the 59 that `LABEL_TOO_LONG` counts are characters there too: a
whole character counts as one, of whatever size, and a maximal subpart as one beyond ASCII. So 58
letters and then the octet BF are refused for that octet, 59 and then BF for `LABEL_TOO_LONG`, and
58 letters and then the octets E2 82 are the 59 that are judged, and are refused at E2. An octet
from 80 to BF counts so too where it continues no character. A name is refused for
`NAME_TOO_LONG` after its labels, and so never where it holds such an octet.

## A write

A `value` case is written through every write of the parser made with its `options`, or with none
where it holds none, by the contract's rule of a write: the text written is the one the format's
read gives back as the same value, and the write refuses where that read would refuse the text,
with the refusal the read would give. A writer's reason is judged first (The writer's reasons).

- **`ipv4` and `ipv6`** write the text of The formats, and are refused for `within` or `excluding`
  as the read of that text is: `within` first, then `excluding` (The options). Every value of 4 or
  16 octets has a text.
- **`cidr4` and `cidr6`** take no option, and write every value, its host bits as given.
- **`cidr4-network` and `cidr6-network`** write the same text, and are refused as their read is:
  for the rule `zero_host_bits` first, then `min_prefix`, `max_prefix`, `within` and `excluding`.
- **`eui48` and `eui64`** take no option, and write every value of 6 or 8 octets in RFC 9542 section
  1.1's form.
- **`punycode`** takes no option, and is refused, in the manager's order: for `TOO_LONG` where the
  text has more than 256 code points; then for `CODE_POINT` where it holds a lone surrogate; then
  for `TOO_LONG` where its Punycode would have more than 256 (The length of a text, The writer's
  reasons).
- **`host-name`** writes `unicode`, the name in lower case with each internationalized label as
  its U-label, whatever the spelling read, and is refused as the read of that text is: under
  `refuse_idn`, a name with an internationalized label, whose U-label the text holds, for
  `INTERNATIONALIZED_LABEL`, a reason of the read.
- **`host`** takes no option, and writes a name's `unicode` or an address's text, without
  brackets.
- **`host-port`** writes the host's text, an IPv6 address in brackets, then `:` and the port where
  there is one, and is refused as its read is: under `refuse_idn`, a host that is a name with an
  internationalized label, for `HOST`; then under `refuse_no_port`, a value with no port, for
  `MISSING_PORT`, each a reason of the read; then for `min_port` and `max_port`. A port bound
  admits a value with no port.
- **`uri-template-expansion`** takes no option, and is refused for its two reasons (The writer's
  reasons).

No format here that a `value` case asks has a length option, so no `value` case holds a `count`
and none is a spelling out of bounds. The `writing-options` family holds the writes under options,
and `ipv6-written`, `choice-ipv6-mixed`, `cidr-written`, `eui-written`, `punycode` and the
expansions those under none.

A value of `host-name`, `host` and `host-port` is written as a text of its own, not as the text
read, so each accepted case of them holds `written`, the write of its value under the case's
options. A `value` case of them holds options: with none, the value's write is the `written` of
the case that reads its text, which a `value` case would restate. `host` takes no option, so no
`value` case is of it.

The value of `mailbox`, `uri-reference`, `iri-reference` and `uri-template` holds its text as given,
by the manager's ruling. Its write appends that text where the read of the parser made with the
case's options admits it, and refuses as that read refuses it otherwise. So its write is the
contract's write of a text, which every `input` case states (A write of a text, above): an accepted
case's write appends the input exactly, and a refused case's write refuses as the read does, with
the same reason and index, or the same constraint and `count`. A port that has a value type of them
writes the value read and compares the text appended with the `input`, by that rule. `accepted` is
what a read answers, a reference's components, a mailbox's `domain` and `local_part`, and a
template's `level` and `variables`, and is no value a write is given. No case of them holds
`written`, and none is a `value` case: a value is its text, and every text a write is given is a
text an `input` case can state. `check.py` has no write of its own of them.

A reference refused under `refuse_relative` or `refuse_fragment` is refused for a reason of the
read, and is read and written again by no rule (the contract's Refused, with a reason). The value of
one refused for `schemes` or `max_level` is written again as its text, the text read, within its
default length. `write_cases.py` holds that it reads back to the value, which the options refuse for
the same constraint, and that no such text breaks a length held by its default (the contract's A
value written again past a default length). A text refused for `min_length` or `max_length` is
written again by no rule, since a length counts the text (the contract's Refused, with a
constraint).

A write the suite asks is one of a format's: of the port's parser made with the case's options, and,
of a case that holds none, of the port's plain writes too, which take no option and write the text
this README gives. A network's plain writes, which keep its host bits, are those of `cidr4` and
`cidr6` alone: `cidr4-network` and `cidr6-network` have none, and a case of them with no option is
asked of the write of the parser made with none, which refuses a value with host bits for
`zero_host_bits`. The hub's [`docs/surface.md`](../../docs/surface.md) names each port's. A value's
own text, as a host's `toString` of an address or a value's `text()`, is no write the suite asks: it
takes no parser and no option, its spelling may be the host's, and no `value` case is asked of it,
though a reader may use it to compare a value read. This is the manager's reading, as
ltr8-jsonpointer's README states it of a pointer's own text.

## The writer's reasons

A write refuses a value the form cannot spell, or the library cannot hold, for one of these, and
names no index:

| Reason | Of | What is wrong |
|---|---|---|
| `TOO_LONG` | `punycode` | a text whose Punycode would have more than 256 code points, the library's limit |
| `CODE_POINT` | `punycode` | a text holding a lone surrogate, whose Punycode every read refuses, by the manager's reading |
| `PREFIX_OF_COMPOSITE` | `uri-template-expansion` | a prefix modifier on a defined list or map, by the owner's ruling (The formats) |
| `NOT_UNICODE` | `uri-template-expansion` | a lone surrogate in what is expanded, which no UTF-8 encodes |

A port gives each with its refusal for a value it cannot write, which
[`docs/surface.md`](../../docs/surface.md) names: of Punycode under A text past the limit, read or
written, and of an expansion under A refusal of an expansion. `TOO_LONG` is a reason of a read too,
of a text of more than 256 code points, and the same fault, Punycode past the library's limit: a
read gives it with the port's limit refusal (The limits), and a write with its refusal for a value
it cannot write. `CODE_POINT` is a reason of a read too, of a surrogate decoded, and the write
refuses the text the read would refuse the Punycode of: a write gives no text its own read refuses.
That is the manager's reading of the contract's rule of a write; the owner has not ruled on it.
`PREFIX_OF_COMPOSITE` and `NOT_UNICODE` are a writer's alone, since
`uri-template-expansion` reads nothing. A port whose value cannot hold what one of these refuses
lacks that reason's capability (The capabilities).

A reason a port's write gives only for a host value that no value of this README's shape can state
is no writer's reason of the suite and has no row (A writer's reason, in the contract above). A
value of `ipv6` is 16 octets and holds no scope; one of `eui48` or `eui64` holds 6 or 8 octets, the
format's width; a network's prefix length is 0 to the family's width; a host's IPv6 address holds no
scope either; and a host and port's port is 0 to 65535. So a scoped address, an EUI of another
width, and a prefix length or a port outside those given by parts, which a port's write refuses
with a reason of its own, are not rows: the hub's
[`docs/differences.md`](../../docs/differences.md) names each, and the port's own tests hold it.

## The writer's options

No option of this library is a writer's.

At version 2 of the case format this README listed no option as a writer's. A write takes every
option of its format (The options, A write), and a `value` case holding any option marks
`write_options` (The capabilities). A port whose write takes no options skips those cases, and
asks the `value` cases of no option.

## The length of a text

Four formats hold the length of the text they read to two options, before the text is parsed. Each
is an integer.

| Format | `min_length` | `max_length` | Where a case sets no `max_length` |
|---|---|---|---|
| `uri-reference`, `iri-reference`, `uri-template` | 0 or more | 0 to 65,536 | 8,192 |
| `mailbox`, with `allow_dot_atom_domain` | 0 or more | 1 to 8,192 | 1,024 |

The length is the text's code points (Indexes and lengths), as the text is written: a `%C3%A9`
counts six and an `é` one. A refusal for either holds the `count` of those code points, of the text
read, or of the text a write would have written. A read of a range holds the range's length. A
port bounds what it reads of a text to judge it: a limit of n code points is answered from at most
4n octets of UTF-8, or 2n UTF-16 units. The empty text is a reference and a URI Template, so their
`max_length` may be 0; no mailbox is empty.

A text of a length they refuse is refused for that, whatever else is wrong with it, naming the
option and no index. The refusal is a constraint on the text: there is no value to judge or to hand
back.

The defaults and the upper bounds are the library's own, 8,192 code points being at least the 8,000
octets RFC 9110 section 4.1 recommends a URI be read to. A write is held to them as the read of the
text it would write is (the contract's rule of a write). An expansion has no read and no option,
and no length bounds it; the template it is made from is read, and is.

No other format has either option. A `mailbox` parser given one without `allow_dot_atom_domain` is
not made. What bounds each is this:

- **`mailbox` otherwise**: the local part by RFC 5321 section 4.5.3.1.1's 64 octets, and the domain
  as a host name is.
- **`host-name`**, and the host of `host` and `host-port`: RFC 1035 section 2.3.4's 63 octets a
  label and its 253 a name. The port's leading zeros are not bounded, RFC 3986's `port` being any
  digits.
- **`ipv4`, `ipv6`, `cidr4`, `cidr6`, their network parsers, `eui48` and `eui64`**: their own form.
- **`punycode`**: 256 code points of Punycode, the library's own limit, where RFC 3492 sets none.
  It is above the 59 that an A-label holds after its `xn--`, and above every sample of section
  7.1. Punycode is ASCII, so of a text that is Punycode its code points are its octets.

What is counted of `punycode` is the Punycode, on both sides, and never the text it stands for:

- **Read**, the code points of the text given, a lone surrogate counting one, before any
  character of it is read. One of more than 256 is refused, with `TOO_LONG` at 0.
- **Written**, the code points of the Punycode the text would give, the `-` after its basic code
  points among them. One of more than 256 is refused, with `TOO_LONG` and no index. Every code
  point of the text takes one or more, so a text of more than 256 is refused before any of it is
  encoded. Encoding
  takes time that grows with the square of the text, and so never sees more than 256 code points.

It is the one length here refused with a reason, and not as a constraint: no option sets it, so
there is none to name, and it holds no `count`, which only a refusal for `min_length` or
`max_length` holds: its figure is the limit's (The limits). A host name's labels are held to their
own 63 octets, and are refused as a host name's are, `LABEL_TOO_LONG`. `LABEL_TOO_LONG`,
`NAME_TOO_LONG`, `HOST_TOO_LONG`, `LOCAL_PART_TOO_LONG` and `DOMAIN_TOO_LONG` are reasons of a
read, the standards' bounds, and hold no `count` either.

## The reasons

An index counts code points, as the contract says, into the case's input.

**`ipv4` and `ipv6`**, and an address inside a network, a host or a reference. A text is read
from the left and refused at the first character that cannot continue an address.

| Reason | What is wrong | `index` |
|---|---|---|
| `UNEXPECTED_CHARACTER` | a character that cannot stand there | that character |
| `UNEXPECTED_END` | the text ends where more is needed | the text's length |
| `LEADING_ZERO` | a dec-octet beginning `0` and going on | the digit after the `0`, or in an IPv6 address the `.` after the first dec-octet of a dotted quad |
| `OCTET_ABOVE_255` | a dec-octet past 255 | the digit taking it past, or in an IPv6 address the `.` after the first dec-octet of a dotted quad |
| `OCTET_COUNT` | a `.` after the fourth dec-octet | that `.` |
| `GROUP_TOO_LONG` | a fifth hexadecimal digit in a group | that digit |
| `GROUP_COUNT` | a group, a `::` or a dotted quad with no room left for it | the `:` that follows a full address, or the first character of a group that follows one, or the `.` of a dotted quad |
| `SECOND_COMPRESSION` | a second `::` | its second `:` |

`ipv4` gives only the first five. In an IPv6 address, a dotted quad's first dec-octet is read as a
group until its `.`, so every refusal of that dec-octet, and a dotted quad standing where there is
no room for two groups, is at the `.`. The four ports answer these alike, and so does any port:

- A dotted quad where there is no room, or too much, is `GROUP_COUNT` at its `.`, the room being
  judged before the quad's own characters: `1:2:1.2.3.4` at 5, `2001:d.b8::1` at 6 (the quad's first
  dec-octet is not a dec-octet there, and is judged for the room before it is judged for what it is)
  and `1:2:3:4:5:6:7:1.2.3.4` at 15.
- A group's start after a full address, which is eight groups or seven and a `::`, is
  `GROUP_COUNT`, whatever the character is; and a `:` after a full address is `GROUP_COUNT` at that
  `:`, unless it begins a second `::`, which is `SECOND_COMPRESSION`. So `1:2:3:4:5:6:7:8:9` and
  `1:2:3:4:5:6:7:8::` are `GROUP_COUNT` at 15, and `1::2:3:4:5:6:7:8` at 14, the `:` before the
  eighth group. A character after the eighth group that is no `:` is `UNEXPECTED_CHARACTER`
  (`1:2:3:4:5:6:7:8%` and `1:2:3:4:5:6:7:8g`, at 15).
- A second `::` is found where it stands, before a group count is judged: `1:2:3:4:5:6::7::9` is
  `SECOND_COMPRESSION` at 15.
- A dotted quad's first dec-octet that holds a hexadecimal letter, `a` to `f` in either case, is
  `UNEXPECTED_CHARACTER` at the `.`, whatever else it holds: `::01c.2.30.4`, `::00a.`,
  `::300a.1.1.1`, `::256E.2.3.4` and `::01A2.3.4` are each refused so, at the `.`, and not for a
  leading zero or a value past 255, which a dec-octet of digits alone is refused for.

**`cidr4` and `cidr6`**, judged in this order:

| Reason | What is wrong | `index` |
|---|---|---|
| `SLASH` | no `/`, or more than one | the text's length, or the second `/` |
| `PREFIX_LENGTH` | the prefix length empty, beginning `0` and going on, of four digits, or holding other than a digit | that character, or the text's length |
| `PREFIX_ABOVE_WIDTH` | the prefix length above 32 or 128 | the prefix length's first digit |
| `ADDRESS` | the address is not one of the family | the address's own refusal's index |

**`eui48` and `eui64`**: each character up to the form's length (17 or 23) is judged from the
left, then the length.

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | other than a hexadecimal digit where one belongs | that character |
| `SEPARATOR` | in the third place, other than `-` or `:`; later, other than the third place's | that character |
| `LENGTH` | the text shorter or longer than the form | its length, or the character after the form |

**`host-name`**, and a `host` read as a name. The whole text is judged first, then each label
from the left, then the name:

| Reason | What is wrong | `index` |
|---|---|---|
| `EMPTY` | the text is empty | 0 |
| `PERCENT_ENCODED` | a `%` | the first |
| `TRAILING_DOT` | the text ends in `.` | that `.` |
| `EMPTY_LABEL` | two dots together, or a leading one | the empty label's place |
| `INTERNATIONALIZED_LABEL` | under `refuse_idn`, a label beginning `xn--`, in any case, or holding a character beyond ASCII, a lone surrogate and a maximal subpart of an ill-formed sequence among them (A text given as octets) | the label's start |
| `NOT_AN_A_LABEL` | a label beginning `xn--` whose rest is no Punycode, decodes to ASCII alone, or does not encode back to itself | the label's start |
| `LABEL_CHARACTER` | in a label of ASCII, other than a letter, digit or hyphen | that character |
| `LABEL_HYPHEN` | a label beginning or ending with a hyphen | that hyphen |
| `RESERVED_HYPHENS` | `--` in a label's third and fourth places | the third place |
| `NOT_NFC` | a U-label not in NFC | the label's start |
| `LEADING_COMBINING_MARK` | a U-label beginning with a mark (General_Category M) | the label's start |
| `CHARACTER_NOT_PERMITTED` | a code point RFC 5892 does not permit where it stands | that code point |
| `LABEL_TOO_LONG` | a label of more than 63 octets as an A-label; judged first of a label's reasons where its size alone tells (below) | the label's start |
| `LAST_LABEL_DIGIT` | the last label, as a U-label, begins with a decimal digit (General_Category Nd) | the last label's start |
| `BIDI_RULE` | a name holding right-to-left text with a label breaking the Bidi rule | the first such label's start |
| `NAME_TOO_LONG` | more than 253 octets as A-labels | absent |

A label whose size alone puts it past 63 octets is refused for `LABEL_TOO_LONG` before any other
check of it: one of more than 63 characters, or of more than 59 where one of them is beyond ASCII.
An A-label is `xn--` and an octet or more for each character, so no verdict turns on it. Every other
check of a label takes time that grows with its length, and some with its square, and so reads 63
characters at most. A U-label short enough to be judged and still too long as an A-label is refused
for it in the table's place.

`EMPTY_LABEL` is a label's check, and not the whole text's: an empty label is judged in its place
among the labels, from the left, so `a_b..c` is `LABEL_CHARACTER` at 1.

Under `refuse_idn` a label that is internationalized is refused for `INTERNATIONALIZED_LABEL` first
of its checks, but for `LABEL_TOO_LONG` where its size alone tells: a label the option refuses is
not judged by IDNA's rules, so `BÜCHER.example` is `INTERNATIONALIZED_LABEL` at 0, and not
`CHARACTER_NOT_PERMITTED` at 1. The labels before it are judged first, and the text before them,
and the labels after it are not: `bücher..a` is `INTERNATIONALIZED_LABEL` at 0, and not
`EMPTY_LABEL` at 7. `ab--c.example` is `RESERVED_HYPHENS` at 2, since a label is internationalized
by a leading `xn--` alone where it is ASCII, and not by `--` in its third and fourth places.
Only a parser with `refuse_idn` gives it, and `host` never does.

A U-label's own checks are made in this order: `NOT_NFC`, `RESERVED_HYPHENS`, `LABEL_HYPHEN`, and
then as listed from `LEADING_COMBINING_MARK`. Within an A-label, the U-label's refusal is reported
at the label's start, the U-label being no text of the input.

**`host`** adds, judged before the name:

| Reason | What is wrong | `index` |
|---|---|---|
| `ZONE_IDENTIFIER` | a `%` in a text read as an IPv6 address | the first `%` |
| `NOT_IPV6` | a text beginning `[` or holding `:` that is no IPv6 address, bracketed or bare | the address's own refusal's index; with brackets, where the address reads, the character after the first `]`, or the text's length where there is none |
| `NOT_IPV4` | digits and dots that are no IPv4 address | the address's own refusal's index |

**`mailbox`**, judged in this order: the local part from the left up to the first `@`; then
`MISSING_AT`, `LOCAL_PART_TOO_LONG` and `EMPTY_DOMAIN`; then a second `@`; then, without
`allow_internationalized`, a character beyond ASCII in the domain; then the domain as a host name.
Under `allow_dot_atom_domain` the whole text is read from the left, the domain as the local part is,
but for an `@` after a `.` in the domain: it is `SECOND_AT`, as an `@` after an atom is, and not
`EMPTY_ATOM` (`a@b.@c` is `SECOND_AT` at 4; `a.@b` is `EMPTY_ATOM` at 2).

A text that holds no `@` is refused for what it holds before its end, as any text is: `a b` is
`CHARACTER` at 1, `.a` is `EMPTY_ATOM` at 0, `a..b` is `EMPTY_ATOM` at 2 and `é` is `CHARACTER` at
0. It is `MISSING_AT`, at the text's length, when nothing is wrong with it before its end: `a` is
`MISSING_AT` at 1, and so are `a.` at 2 and `a.b.` at 4, whose last atom is empty, which an `@`
after it would have ended.

| Reason | What is wrong | `index` |
|---|---|---|
| `MISSING_AT` | no `@` | the text's length |
| `SECOND_AT` | a second `@` | it |
| `EMPTY_LOCAL_PART` | an `@` first | 0 |
| `EMPTY_DOMAIN` | nothing after the `@` | the text's length |
| `EMPTY_ATOM` | a `.` first, after another `.` or before the `@`, or a `.` last | that `.`, the `@`, or the text's length |
| `CHARACTER` | a character that is no `atext`, `.` or `@` in the local part, or in a dot-atom domain; beyond ASCII in a domain without `allow_internationalized` | that character |
| `LOCAL_PART_TOO_LONG` | a local part of more than 64 octets | absent |
| `DOMAIN` | a domain that is no host name | the host name's refusal's index, counted from the text's start |
| `DOMAIN_TOO_LONG` | a domain of more than 253 octets as A-labels | absent |

**`uri-reference` and `iri-reference`.** Under the URI grammar a character beyond ASCII is
refused first, wherever it is. Then the delimiters are found (the fragment at the first `#`, the
query at the first `?` before it, the scheme as the leading `ALPHA *( ALPHA / DIGIT / "+" / "-" /
"." )` ending in `:` before either, the authority after a leading `//` to the next `/`, `?` or
`#`), and each component judged over its span from the left, in this order: userinfo, host, port,
path, query, fragment. Under `refuse_relative` a reference with no scheme is refused once the
delimiters are found, before every component; under `refuse_fragment` one with a fragment is
refused in the fragment's place, after the query and before the fragment's characters.

| Reason | What is wrong | `index` |
|---|---|---|
| `NON_ASCII` | under the URI grammar, a character beyond ASCII | the first |
| `CHARACTER` | an ASCII character its component may not hold, `%` apart | that character |
| `PERCENT_ENCODING` | a `%` not followed by two hexadecimal digits in its component | the `%` |
| `PRIVATE_USE` | under the IRI grammar, an `iprivate` character outside the query | that character |
| `NOT_UCSCHAR` | under the IRI grammar, a character beyond ASCII that is neither `ucschar` nor `iprivate`: a noncharacter, a lone surrogate, a control | that character |
| `UNCLOSED_IP_LITERAL` | a `[` opening the host with no `]` in the authority | the `[` |
| `AFTER_IP_LITERAL` | other than `:` after an IP literal's `]` | that character |
| `IPV6_ADDRESS` | an IP literal not beginning `v` or `V` that is no IPv6 address | the literal's first character |
| `IP_FUTURE` | an IP literal beginning `v` or `V` that is no `IPvFuture` | the literal's first character |
| `PORT` | a port holding other than digits | the first that is not one |
| `COLON_IN_FIRST_SEGMENT` | no scheme or authority, and a `:` in the first path segment (section 4.2) | the `:` |
| `MISSING_SCHEME` | under `refuse_relative`, no scheme | 0 |
| `FRAGMENT` | under `refuse_fragment`, a fragment, an empty one among them | the first `#` |

Of two faults in one reference the first the read finds is the refusal. The IP literal's own
content, `IPV6_ADDRESS` or `IP_FUTURE`, is judged before what follows its `]`, so `//[v.ab]x` is
`IP_FUTURE` and not `AFTER_IP_LITERAL`. `COLON_IN_FIRST_SEGMENT` is judged before the characters of
the path: `a b:c` is `COLON_IN_FIRST_SEGMENT` at 3, and not `CHARACTER` at 1.

`MISSING_SCHEME` is at 0 for every reference with no scheme: the fault is an absence, and the
family's rule puts a refusal at the start where its exact position is not specific
(ltr8-io-standards `docs/project-model.md`, Where a refusal points). So `a`, `//example.com/`, `#f`,
the empty text and `ht tp://x` are each `MISSING_SCHEME` at 0, and under the option the last is not
`COLON_IN_FIRST_SEGMENT` at 5, which a reference with no scheme alone can give. Under the URI
grammar `NON_ASCII` is judged before it. `FRAGMENT` is met after every fault before the `#`, and
before every other fault after it. Under the URI grammar `NON_ASCII` comes before it wherever it
stands, as it comes before every other reason: `s:#é` under `refuse_fragment` is `NON_ASCII` at 3 as
a `uri-reference`, and `FRAGMENT` at 2 as an `iri-reference`. Under the IRI grammar the octets of
`s:a#` and then `BF`, under `refuse_fragment`, are `FRAGMENT` at 3, and not `NOT_UCSCHAR` at 4. Each
comes before every constraint but a length, so a text with a fragment that `schemes` refuses is
`FRAGMENT` under `refuse_fragment`.

**`punycode`**, its length first (The length of a text), then read from the left: the basic code
points, then each integer's digits.

| Reason | What is wrong | `index` |
|---|---|---|
| `TOO_LONG` | more than 256 code points | 0 |
| `NOT_BASIC` | a character beyond ASCII before the last `-` | that character |
| `DIGIT` | after it, or anywhere with none, a character that is no base-36 digit | that character |
| `TRUNCATED` | the text ends inside an integer | the text's length |
| `OVERFLOW` | an integer, or the code point it gives, passes 2^31 - 1 | the integer's first digit |
| `CODE_POINT` | the code point an integer gives is beyond U+10FFFF or a surrogate | the integer's first digit |

Written, a text is refused in this order, each refusal naming no index: a text of more than 256
code points with `TOO_LONG`; then a text holding a lone surrogate with `CODE_POINT`; then a text
whose Punycode would have more than 256 code points with `TOO_LONG`. The order is the manager's: a
writer does not encode a value it cannot write in order to measure it, and the order is the read's
turned round, the length of what is given, then what it holds, then what is made of it. A lone
surrogate has Punycode, but the read refuses the code point it decodes to, and a write gives no text
its own read refuses (The writer's reasons). `punycode.value.17`, of 257 code points and a
surrogate, is refused for the count, and `punycode.value.18`, of 101 code points and a surrogate,
whose Punycode would have 284, for the surrogate. `punycode.length.value.2`, of 256 code points and
none, is refused for the Punycode's length. No
other text is refused: within 256 code points section 6.3's delta never passes 2^31 - 1.

**`uri-template`**, read from the left: a literal character, a `%` and two hexadecimal digits, or
an expression. An expression runs from its `{` to the first `}` after it, which is found before
its content is judged; then its operator, then each varspec from the left, its name, its modifier
and a `,` or the expression's end.

| Reason | What is wrong | `index` |
|---|---|---|
| `LITERAL` | outside an expression, an ASCII character section 2.1's literals exclude: a control, space, `"`, `'`, `<`, `>`, `\`, `^`, `` ` ``, `|` or `}` | that character |
| `NOT_UCSCHAR` | outside an expression, a character beyond ASCII that is neither `ucschar` nor `iprivate`: a control, a noncharacter, a lone surrogate | that character |
| `PERCENT_ENCODING` | a `%` not followed by two hexadecimal digits, outside an expression or, within it, in a name | the `%` |
| `UNCLOSED_EXPRESSION` | a `{` with no `}` after it | the `{` |
| `RESERVED_OPERATOR` | an expression beginning `=`, `,`, `!`, `@` or `|` (section 2.2's `op-reserve`) | that character |
| `VARIABLE_NAME` | an empty name; where a name is read, or after it, a character other than a `varchar`, `.`, `:`, `*` or `,`, every character beyond ASCII among them; a `.` first in a name, after another `.`, or last | that character, the one ending an empty name, or the `.` |
| `MODIFIER` | after `:`, other than a digit 1 to 9; after `*`, or `:` and at most four digits, other than `,` or the expression's end | that character |

**`host-port`**, judged in this order: the delimiters, the host, under `refuse_no_port` a port's
absence, the port's characters, the port's value. Under `refuse_idn` the host is read as a name
under it, and its `INTERNATIONALIZED_LABEL` is `HOST` at the label's start.

| Reason | What is wrong | `index` |
|---|---|---|
| `UNCLOSED_IP_LITERAL` | a text beginning `[` with no `]` | 0 |
| `AFTER_IP_LITERAL` | other than `:` after the first `]` | that character |
| `UNBRACKETED_IPV6` | a text not beginning `[` holding a second `:` | the second `:` |
| `HOST` | a host `host` refuses, an empty one among them, but for its length | the host's own refusal's index, counted from the text's start |
| `HOST_TOO_LONG` | a host name of more than 253 octets as A-labels, which `host` refuses as `NAME_TOO_LONG` | absent |
| `MISSING_PORT` | under `refuse_no_port`, no `:` after the host, or nothing after the `:` | the text's length |
| `PORT` | a port holding other than an ASCII digit | the first |
| `PORT_RANGE` | a port of digits above 65535 | its first digit |

## The options

| Format | Option | Value | Admits | Constraint |
|---|---|---|---|---|
| `ipv4`, `ipv6` | `within` | networks' texts | an address inside one of them | `within` |
| | `excluding` | networks' texts | an address inside none of them | `excluding` |
| `cidr4-network`, `cidr6-network` | `min_prefix` | integer | a prefix length at least this | `min_prefix` |
| | `max_prefix` | integer | a prefix length at most this | `max_prefix` |
| | `within` | networks' texts | a subnet of one of them | `within` |
| | `excluding` | networks' texts | a network overlapping none of them | `excluding` |
| `host-name` | `refuse_idn` | boolean | where true, a name of no A-label or U-label | none |
| `mailbox` | `min_length`, `max_length` | integers | with `allow_dot_atom_domain`, a text of that length | each its own |
| | `allow_dot_atom_domain` | boolean | where true, a domain of any `dot-atom-text`, and neither side's own limit | none |
| | `allow_internationalized` | boolean | where true, RFC 6531's mailbox: `atext` also any character beyond ASCII but a surrogate (RFC 6532's `UTF8-non-ascii`), and U-labels in a host-name domain | none |
| `uri-reference`, `iri-reference` | `min_length`, `max_length` | integers | a text of that length | each its own |
| | `refuse_relative` | boolean | where true, a reference with a scheme | none |
| | `schemes` | strings | a reference whose scheme is one of them, compared with ASCII letters folded | `schemes` |
| | `refuse_fragment` | boolean | where true, a reference with no fragment | none |
| `uri-template` | `min_length`, `max_length` | integers | a text of that length | each its own |
| | `max_level` | integer | a template of that level or below | `max_level` |
| `host-port` | `refuse_idn` | boolean | where true, a host that is no name holding an A-label or U-label | none |
| | `refuse_no_port` | boolean | where true, a text with a port, not empty | none |
| | `min_port` | integer | no port, or a port at least this | `min_port` |
| | `max_port` | integer | no port, or a port at most this | `max_port` |

An option a case does not name is unset: an unset list admits everything, every boolean is false,
`max_level` is 4, `max_length` is its format's default, and an unset port bound admits every port. A
list is the set it holds: an empty `within` or `schemes` admits nothing, so no parser is made with
it, and an empty `excluding` excludes nothing, the parser made as written. A network's text in an
option is as `cidr4` or `cidr6` reads it, host bits and all: one holding a `:` is IPv6's, as `cidr6`
reads it, even where it holds an `IPv4address` too, and one holding none IPv4's. The checker holds
every network an option names to be one, so that no case refuses its options for a text that is no
network. A length is judged first, before the text is read (The length of a text). Every other
option but the four that refuse, below, judges a value once the text is of the format: a text not of
it is refused for that next. Where a value breaks more than one, the constraint named is the first
in the table's order for its format.

`refuse_idn`, `refuse_relative`, `refuse_fragment` and `refuse_no_port` narrow what the grammar
reads, and break no constraint: a text one refuses is refused for a reason, at an index, in its
place in the format's order (The reasons). `host-name` has no constraint. A text of a format with a
length is held to the length first, then read under these, then held to the format's other options.
A case that sets one sets it `true` to narrow the read, or `false`, the reading left unset.

`cidr4` and `cidr6` take no option and judge no host bits. `cidr4-network` and `cidr6-network`
read a text as they do, then hold the network to a rule no option sets, before any option: its
bits beyond its prefix are zero, or it is refused with the constraint `zero_host_bits`. With no
option set, the rule alone is judged.

A parser is not built, and the case is `{"options": true}`, where a network in `within` or
`excluding` is of the other family, or a prefix bound is outside 0 to the family's width or
`min_prefix` is above `max_prefix`, or `within` or `schemes` is empty; or where `max_level` is
outside 1 to 4, or a port bound is outside 0 to 65535 or `min_port` is above `max_port`; or where
`min_length` is negative, `max_length` is outside what its format takes, `min_length` is above
`max_length`, set or by default, or either is given a `mailbox` without `allow_dot_atom_domain`. The
mailbox's two other options change what is read rather than narrowing it, and break no constraint.

An option of 0 or false is one that a caller sets, and none left out. A language whose options are
fields with a zero value tells the two apart, as with a pointer in Go. A port whose type for an
option cannot hold a number that a case states cannot be given it, and that is its refusal. Its
reader passes those cases, as run and not skipped, and asserts their number.

- **Below 0**, which an unsigned integer cannot hold, 15 cases: `.refused.1` and `.refused.2` of
  `choice-length-limit.uri-reference`, `choice-length-limit.iri-reference`,
  `choice-length-limit.uri-template`, `choice-length-limit.mailbox`, `cidr-options.cidr4` and
  `cidr-options.cidr6`; `host-port-options.refused.1` and `.3`; and
  `uri-template-options.refused.1`.
- **Above 255**, which 8 bits cannot: `cidr-options.cidr4.refused.6`, `cidr-options.cidr6.refused.6`
  and `uri-template-options.refused.4`.
- **Above 65,535**, which 16 bits cannot: `host-port-options.refused.2` and `.4`.

A list of `within`, `excluding` or `schemes` is a set: one that names a thing twice admits what it
would named once. A scheme in two cases is one scheme, and the letters folded are ASCII's alone.

Options are the library's own surface, which no RFC speaks of; their answers are this README's.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `lone_surrogates` | 123 | its string cannot hold a lone surrogate, or is octets |
| `octets` | 1,543 | it has no read that takes octets |
| `NOT_UNICODE` | 5 | its string cannot hold a lone surrogate for the expansion to refuse, or is octets |
| `TOO_LONG` | 9 | its value cannot hold a text the writer refuses for it |
| `CODE_POINT` | 4 | its string cannot hold a lone surrogate, or is octets |
| `PREFIX_OF_COMPOSITE` | 20 | its variables cannot hold a list or map under a prefix |
| `other_family_network` | 25 | its types make a network of the other family unwritable in an option |
| `write_options` | 358 | its write takes no options |
| `write_reasons` | 238 | its write's refusal carries no reason or constraint as data |
| `count` | 167 | its refusal for a length carries no count |

The cases of `NOT_UNICODE` fall within those of `lone_surrogates`: each holds a lone surrogate in a
variable of its expansion. So do those of `CODE_POINT`, each a value holding one, and one of
`TOO_LONG`'s, a value of 257 code points holding one. A port that lacks `lone_surrogates`,
`NOT_UNICODE` and `CODE_POINT` skips 123 cases for them, not 132, and with `other_family_network`
148, not 157. The counts of the table are each capability's own, so that they do not add.

`other_family_network` is this hub's own: it marks a case whose `within` or `excluding` names a
network of the other family than its format's, one holding a `:` for `ipv4` or `cidr4-network`,
one holding none for `ipv6` or `cidr6-network`. Each such case refuses its options, and no `value`
case holds one.

`write_options` marks a `value` case that holds any option, since no option is a writer's (The
writer's options). `write_reasons` and `count` are capabilities of an answer, which skip no case:
`write_reasons` marks a `value` case that is refused, and a port that declares it holds every
refused write to the verdict alone; `count` marks a refusal that holds `count`, each a read's of
`choice-length-limit`, and a port that declares it compares no count. `TOO_LONG`,
`CODE_POINT`, `PREFIX_OF_COMPOSITE` and `NOT_UNICODE` are the writer's reasons (The writer's
reasons).

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

| Refusal | Reads | What it holds | Bound |
|---|---|---|---|
| `TOO_LONG` | `punycode` | the Punycode of a text, read or written | 256 code points |

A port meets this limit in its reads of Punycode alone: a write past it gives `TOO_LONG` as a
writer's reason (The writer's reasons). A host name refuses a label past 63 octets
as `LABEL_TOO_LONG`, the standard's bound, before any Punycode past 256 is read or written.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `uri-reference`, `iri-reference`, `uri-template` | 8,192 | 65,536 |
| `mailbox`, with `allow_dot_atom_domain` | 1,024 | 8,192 |

## The choices

| Choice | Made by | Cases |
|---|---|---|
| Punycode's integers held to 2^31 - 1, the maxint RFC 3492 section 6.4 leaves to the implementation | the library | `punycode.text.39`, `punycode.text.42`, `punycode.text.43`, `punycode.edge.2` |
| Punycode held to 256 code points, read and written, where RFC 3492 holds it to none | the library | `punycode.length.2`, `punycode.length.4`, `punycode.length.6`, `punycode.length.18`, `punycode.length.19`, `punycode.length.20`, `punycode.length.value.2`, `punycode.length.value.4`, `punycode.length.value.6`, `punycode.length.value.8`, `punycode.length.value.10`, `punycode.length.value.11`, `punycode.length.value.12`, `punycode.length.value.13` |
| A surrogate decoded from Punycode refused, where RFC 3492 decodes any code point | the library | `punycode.code-point.2`, `punycode.code-point.4` |
| A prefix of a defined list or map refused, where RFC 6570 section 2.4.1 says only that a prefix is not applicable to one | the owner's ruling | `uri-template-expansion.prefix-of-composite.1`, `uri-template-expansion.prefix-of-composite.2`, `uri-template-expansion.prefix-of-composite.3`, `uri-template-expansion.prefix-of-composite.4`, `uri-template-expansion.prefix-of-composite.5`, `uri-template-expansion.prefix-of-composite.6`, `uri-template-expansion.prefix-of-composite.7`, `uri-template-expansion.prefix-of-composite.8`, `uri-template-expansion.prefix-of-composite.9`, `uri-template-expansion.prefix-of-composite.10`, `uri-template-expansion.prefix-of-composite.11`, `uri-template-expansion.prefix-of-composite.12`, `uri-template-expansion.prefix-of-composite.13`, `uri-template-expansion.prefix-of-composite.14`, `uri-template-expansion.prefix-of-composite.15`, `uri-template-expansion.prefix-of-composite.16`, `uri-template-expansion.prefix-of-composite.17`, `uri-template-expansion.prefix-of-composite.18`, `uritemplate-test.negative.expansion.1`, `uritemplate-test.negative.expansion.2` |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`address-options`](address-options.json) | 175 | `within` and `excluding` at a network's edges, together, after a syntax refusal, empty, and refused | this README |
| [`choice-eui-colon`](choice-eui-colon.json) | 12 | EUIs separated by `:`, and mixed separators | the library's choice; RFC 9542 section 1.1 writes `-` |
| [`choice-host`](choice-host.json) | 12 | A bare IPv6 address as a host, and zone identifiers refused | the library's choice and the owner's ruling, beside RFC 3986 section 3.2.2 and RFC 6874 |
| [`choice-host-port`](choice-host-port.json) | 19 | An empty host, IPvFuture literals, zone identifiers, and ports above 65535, refused | the owner's ruling, beside RFC 3986 sections 3.2.2 and 3.2.3, RFC 6874 and RFC 6335 section 6 |
| [`choice-host-name`](choice-host-name.json) | 113 | Names a lookup might map or trim: UTS #46 mappings, trailing dots, percent-encoding, a last label beginning with a digit, an empty label after an earlier label's fault, and `refuse_idn`, at its edges: a later label, an A-label in any case, `--` that is no A-label, a lone surrogate, a label's size and its own faults, and the faults of the text, of an earlier label, of a later empty label and of the name | the library's choice: IDNA2008 without UTS #46; its reading of RFC 1123 section 2.1 for the last label |
| [`choice-ipv6-mixed`](choice-ipv6-mixed.json) | 10 | Addresses with an IPv4 address in their last 32 bits outside `::ffff:0:0/96`, written in hexadecimal | the library's choice, against RFC 5952 section 5's recommendation |
| [`choice-length-limit`](choice-length-limit.json) | 331 | References, URI Templates and mailboxes of any dot-atom domain at the length limit and past it, by default, set lower, set higher and to its upper bound, and below and at a least length, of the format and not, in ASCII and beyond it, and octets that are no UTF-8, of a reference and a mailbox; lengths that admit nothing; each refusal for a length with its `count` | this README, The length of a text |
| [`choice-mailbox`](choice-mailbox.json) | 60 | Quoted local parts, comments, obsolete forms and address literals, refused in every mode | the owner's ruling, beside RFC 5321 section 4.1.2, RFC 5322 sections 3.4.1 and 4.4, RFC 6531 section 3.3 |
| [`cidr`](cidr.json) | 159 | RFC 4632's and RFC 4291 section 2.3's networks, every prefix length, and each fault in order | RFC 4632, RFC 4291 section 2.3; this README's order |
| [`cidr-options`](cidr-options.json) | 195 | The rule `zero_host_bits`, and `min_prefix`, `max_prefix`, `within`, `excluding`, together, empty and refused | this README |
| [`cidr-written`](cidr-written.json) | 11 | Networks written from their value | RFC 5952 section 4; this README |
| [`eui`](eui.json) | 225 | RFC 9542's identifiers, each character in each place, every length | RFC 9542 section 1.1 |
| [`eui-written`](eui-written.json) | 14 | EUIs written from their octets, an octet of a zero high digit among them, and lower case read and written in upper | RFC 9542 section 1.1 |
| [`host`](host.json) | 117 | Each form of a host and its refusals, and a name of each leading octet of UTF-8 | RFC 3987 section 2.2's `ihost`; this README |
| [`host-patterns`](host-patterns.json) | 521 | Texts that a host's own functions take and the grammar does not, or refuse and it does not: digits and letters of other scripts, a sign or an underscore in a number, `inet_aton`'s forms, a line's end, letters that fold to ASCII's, lone surrogates in a host, an IPv4-mapped address inside a network, and more than 30 marks on a letter | as each case's format; UAX #15 for the marks; this README, The options |
| [`octets`](octets.json) | 1,495 | Octets that are no UTF-8, in each format but `punycode` and `uri-template`: each maximal subpart of an ill-formed sequence refused where a lone surrogate would be, the index counting octets, in each place of a text and at its end, beside whole characters and other faults, in labels about the greatest they may be, and each leading octet of UTF-8 before the octets just outside those that may follow it | RFC 3629 section 4 for what is a character; this README, The formats |
| [`host-port`](host-port.json) | 188 | Each form of a host with a port, an empty one and none, leading zeros, a name's length, each fault, the delimiters first, and a name of each leading octet of UTF-8 | RFC 3986 sections 3.2.2 and 3.2.3; this README |
| [`host-port-options`](host-port-options.json) | 286 | `refuse_idn`, `refuse_no_port`, `min_port` and `max_port`, alone and together, and refused; the first two at their edges: a later label, the delimiters before the host, the host before a port's absence and its absence before its characters and value, IP literals, IPv4 addresses and `host:` | this README |
| [`host-name-idna`](host-name-idna.json) | 540 | U-labels and A-labels, each check of RFC 5891 section 5.4 and the order of them, RFC 5892's properties and contexts, the Bidi rule, a label's length, and each leading octet of UTF-8 | RFC 5891, RFC 5892, RFC 5893, RFC 3492 |
| [`host-name-ldh`](host-name-ldh.json) | 160 | Names of ASCII labels: every character, a label's and a name's length | RFC 1123 section 2.1, RFC 1035 section 2.3.4 |
| [`ipv4`](ipv4.json) | 208 | Each dec-octet's bounds and leading zeros in each place, octet counts, characters | RFC 3986 section 3.2.2 |
| [`ipv6`](ipv6.json) | 223 | RFC 4291's and RFC 5952's spellings, groups and `::` in every place, embedded IPv4, characters | RFC 4291 section 2.2; RFC 5952 section 4 for the text written |
| [`ipv6-written`](ipv6-written.json) | 98 | Addresses of zero groups in many places written from their octets | RFC 5952 sections 4 and 5 |
| [`iri-characters`](iri-characters.json) | 410 | Characters at each edge of `ucschar` and `iprivate`, a lone surrogate among them, in each component, and of each leading octet of UTF-8 | RFC 3987 section 2.2 |
| [`mailbox`](mailbox.json) | 160 | Mailboxes: each character on each side, empty atoms and sides, lengths, the domain as a host name | RFC 5321 sections 4.1.2 and 4.5.3.1, RFC 5322 section 3.2.3, by the owner's ruling |
| [`mailbox-options`](mailbox-options.json) | 304 | `allow_dot_atom_domain` and `allow_internationalized`, alone and together, and a mailbox of each leading octet of UTF-8 | RFC 5322 section 3.4.1; RFC 6531 section 3.3 and RFC 6532 section 3.1, by the owner's ruling |
| [`module-tables`](module-tables.json) | 53 | Texts first stated by one port's own tests, kept as cases; no port is the reference, and each answer is derived here as every other case's | as each case's format |
| [`punycode`](punycode.json) | 199 | RFC 3492's samples read and written, the delimiter, digits and integers in each place, code points out of range, the overflow of section 6.4, lengths of 256 code points, 257 and thousands on each side, a text of each leading octet of UTF-8, a lone surrogate refused written, and two texts that hold the damp to 700 | RFC 3492 sections 5, 6 and 7.1; The choices |
| [`reference-options`](reference-options.json) | 395 | `schemes`, `refuse_relative`, `refuse_fragment`, alone, together and empty; the two at their edges: a scheme's place that is none, `#` and `?` in each place, two `#`, `NON_ASCII` first, before the `#` and after it, and a fault before and after each place they refuse | this README |
| [`reference-structure`](reference-structure.json) | 216 | References of every shape and each fault of structure | RFC 3986 sections 3 and 4 |
| [`rfc3492`](rfc3492.json) | 44 | RFC 3492's sample strings as A-labels and U-labels | RFC 3492 section 7.1; IDNA2008 |
| [`rfc3986`](rfc3986.json) | 140 | RFC 3986's own references, read under each grammar | RFC 3986 sections 1.1.2, 3 and 5.4 |
| [`rfc3987`](rfc3987.json) | 32 | RFC 3987's IRIs and others like them, read under each grammar | RFC 3987 sections 2.2, 3.1 and 3.2 |
| [`rfc6570`](rfc6570.json) | 303 | RFC 6570's own examples, each template read and expanded | RFC 6570 sections 1.2, 2.4.1 and 3.2, by way of uritemplate-test |
| [`sampled`](sampled.json) | 165 | Texts drawn at random from each format's characters | as each case's format |
| [`uri-characters`](uri-characters.json) | 293 | Every printable ASCII character that is no letter or digit, in each component | RFC 3986 Appendix A |
| [`uri-template`](uri-template.json) | 550 | Templates of each level, every printable character as a literal, an operator and in a name, characters beyond ASCII, of each leading octet of UTF-8 among them, modifiers, and each fault | RFC 6570 sections 1.2, 2 and 3.1; this README |
| [`uri-template-expansion`](uri-template-expansion.json) | 428 | Each operator over each kind of value, exploded and not, prefixes, percent-encoding, undefined variables, a lone surrogate either side of a prefix's cut, each leading octet of UTF-8, and refusals | RFC 6570 sections 2.3, 2.4 and 3.2; The choices |
| [`uri-template-options`](uri-template-options.json) | 92 | `max_level` at each level, after the grammar, and refused | RFC 6570 section 1.2; this README |
| [`uritemplate-test`](uritemplate-test.json) | 145 | uritemplate-test's extended and negative cases, converted | uritemplate-test, below; RFC 6570; The choices |
| [`writing-options`](writing-options.json) | 392 | Addresses written under `within` and `excluding`, and networks under the rule `zero_host_bits`, `min_prefix`, `max_prefix`, `within` and `excluding`: at each network's edges and either side, at every member of a list, between them and out of order, a network named twice or with host bits, together and in the order judged; host names under `refuse_idn`; hosts and ports under `refuse_idn`, `refuse_no_port`, `min_port` and `max_port`, each bound at it and either side, every host kind, and `refuse_idn` judged before each other option | this README, A write and The options |
| Total | 9,493 | | |

Every verdict and every value in the suite is computed twice, by `../tools/write_cases.py`'s
scans, written from this README, and by an independent reading that shares no code with them:
Python's `ipaddress` and RFC 3986's ABNF as regular expressions for an address, regular
expressions of the forms for a network and an EUI, RFC 3986 Appendix A's and RFC 3987's ABNF with
Appendix B's split for a reference, the ABNF for a mailbox's sides, RFC 1123's LDH syntax and
Python's Punycode codec for a host name, and that codec for Punycode. A URI Template is read by
RFC 6570 section 2's ABNF as a regular expression for each of section 1.2's levels, and expanded
by each operator's own section, 3.2.2 to 3.2.9, over a value's UTF-8 octets, beside the scan's
Appendix A table; a host and port is split by RFC 3986's `host [":" port]` as a regular
expression, its host read as `host`'s independent reading reads one. A case is written only where
the two agree, but where it rests on a choice of The choices, which the codec does not make. The
reason and the index are the scans', by the rules above; no RFC names them. The text an address
is written as is Python's `ipaddress`'s. An expansion of RFC 6570's or uritemplate-test's is
held, a third time, to the answer its source states.

A refusal's `count` is counted twice, as code points and as UTF-16 units less the pairs, or, of
octets, as the characters Python's decoder gives them. A `value` is written by `write_cases.py`'s
rule of a write: its text, read back by the format's scan and its independent reading, which must
both give the value, and judged by the case's options as that read judges it. The value of every
text refused for a constraint on it is written again under the case's options, and must be refused
for the same constraint, or the writer stops: of an address, a network, a host name and a host and
port by the write of its value under the options, and of a reference and a URI Template by the read
of the text it is written again as, which must give the value back, judged by the options. Every
`value` case of an address, a network, an EUI, Punycode, a host name and a host and port is judged a
second time by `check.py`'s own means of a write, which shares no code with the writer and reads
nothing of `names.py`: an address's text by RFC 5952 section 4 over its groups, a network's bits
held to the rule and the options by masks, an EUI's octets in their pairs, Punycode by Python's
codec, a host name's two forms held to each other by that codec, and a host and port's text and
options from those. By the same means `check.py` holds the accepted `written` of each such format
and of `host`, the write of the value read under the case's options, and of an address and a network
the write again of the value of each text refused for a constraint on it. An expansion has no second
means of a write in `check.py`: the scan's and the independent expansion, and the source's answer,
are its three.

The families `rfc6570` and `uritemplate-test` are converted from
[uritemplate-test](https://github.com/uri-templates/uritemplate-test), Copyright 2011- The
Authors, under the Apache License, Version 2.0, at the commit
`4171dac22aa67fc710b3f6df308a50bd08552986`. `../tools/uritemplate_test.py` holds its four files
transcribed, and its `--verify` holds the transcription to a checkout of that commit. Its
`spec-examples.json` and `spec-examples-by-section.json` are RFC 6570's examples of sections 1.2
and 3.2, each found in the RFC's text with the expansion written here, and make `rfc6570`, with
section 2.4.1's five taken from the RFC; its `extended-tests.json` and `negative-tests.json` make
`uritemplate-test`. The conversion leaves out a variable that is null, being undefined, and a
variable the template does not name; writes a number as its text (section 2.3); and writes an
object as its pairs in the file's order, which for RFC 6570's examples is the RFC's own, so a
result uritemplate-test gives as a list of acceptable strings, which differ only in the order of
a map's pairs, has one answer here, the one the RFC states. A result of `false` becomes the reason
and index this README gives, or, for `{keys:1}` and `{+keys:1}`, a template read and an expansion
refused. Two templates uritemplate-test expands, `'{var}'` and `'{count}'`, are refused here, at
the `'`: section 2.1's `literals` exclude `%x27`.

IDNA2008's verdict on a character beyond ASCII has one derivation here, not two: RFC 5892
section 3's algorithm over Python's `unicodedata`, with the properties that module lacks:
Default_Ignorable_Code_Point and Hangul_Syllable_Type given for the code points the suite asks of,
and Script, of the five scripts RFC 5892 Appendix A names, and Joining_Type, every code point's,
from Unicode's own data (The Unicode version).

## The Unicode version

A host name's verdict reads Unicode's properties: those RFC 5892's derived property and its
contextual rules are built from, General_Category among them, RFC 5893's Bidi_Class, and NFC. A
port judges by its host's version of Unicode, and gives that version as a value where the host has
no way to. A name is so read on one host and refused on an older one where it holds a character
assigned between them, and the library moves with each version of Unicode.

A property no host gives, as Bidi_Class in JavaScript, is read from a table, the port's own or
ltr8-unicode-identifier's, and a character the host does not assign is unassigned whatever the table
holds. The checker's Script and Joining_Type, which Python's `unicodedata` lacks, are so read:
`../tools/ucd.py` holds them as tables of Unicode 18.0.0, from the UCD's `Scripts.txt` and
`ArabicShaping.txt`, and `names.py` reads them of a code point only where `unicodedata` assigns it.
No tool reads another checkout as it runs. `ucd.py --verify DIR` holds the tables to the two files
in DIR, and exits 1 where they differ or a file is absent; `ucd.py --write DIR` writes them again
from a newer version's files, and `names.py` refuses to run on a Python whose Unicode is newer than
the tables'. Of every code point that Unicode 15.1 assigns, the five scripts and every Joining_Type
that `ArabicShaping.txt` lists are the same in 15.1 and in 18.0. A Joining_Type it does not list is
derived, T or U, from the host's General_Category, so that it follows the host's version: U+1171E,
which 16.0 made a spacing mark, is T in 15.1 and U in 18.0. A host whose NFC is of an older version
than its properties is read as having no character whose normalization it does not know. Each port
states the oldest version it supports, and refuses to judge on a host older.

| Bound | Unicode version |
|---|---|
| Floor | 6.3 |
| Ceiling | 15.1 |

Every answer of the suite is the same in each version from the floor to the ceiling: its code points
are chosen so. The floor is 6.3, the first version whose `ArabicShaping.txt` lists the joining types
of Mongolian and Phags-pa: `host-name-idna.context-j-right.5`, a ZWNJ between U+A872, an L, and
U+1820, a D, is read from 6.3 and refused in 6.0 to 6.2, where both are U. Every port's oldest host
is of a later version. The ceiling is the newest version the checker's own data, Python's
`unicodedata`, verifies, and `check.py` refuses to run on data older than it. One kind of answer
would turn on a version past the ceiling: a code point unassigned, refused as
`CHARACTER_NOT_PERMITTED`. The suite asks only of U+0378 and U+2FFFD, unassigned in every version to
the ceiling. Two hosts of different versions may part on a code point assigned between them, and on
the few characters a version changed: Script, General_Category and Bidi_Class are not stable for an
assigned character. `../../docs/differences.md` lists both.

Each leading octet of UTF-8, C2 to F4, begins a character that some case accepts, so that a port
which reads octets and misjudges one answers it otherwise: two characters of each, whose second
octets are the least and the greatest that the format admits. A host name has none of EE, F1, F2, F3
and F4, which begin no `PVALID` character in any of these versions, and of C2 it has U+00B7 alone,
between two `l`.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules, each stating the suite's answer and, in `dispute`, the other. There are none, so the
directory does not exist: no port disputes a case.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.13 or later, whose Unicode data is the
ceiling's, and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/uritemplate_test.py --verify DIR  # the transcription, against a checkout
python3 conformance/tools/ucd.py --verify DIR  # Script and Joining_Type, against the UCD's files
(cd conformance/tools && python3 -m unittest)  # the tools' own tests
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # a copy with wrong writes
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. `write_cases.py` writes the families; `addresses.py`, `names.py`,
`punycode.py`, `references.py`, `templates.py` and `hostports.py` hold each format's scan and
independent reading, `uritemplate_test.py` the source of two families, `ucd.py` the two properties
of Unicode that `unicodedata` lacks, and `test_names.py` and `test_punycode.py` the tools' tests of
what no case holds them to. A new case goes
at the end of its group in `write_cases.py`, so that no id moves; a new family is a new file here,
written by the tool, with its row in the table above.
