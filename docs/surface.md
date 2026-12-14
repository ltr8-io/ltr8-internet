# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question asked
of every port, stated without a host's words, and a column is a port's name for it. An empty cell
says the port has no such entry point. A name a port adds or changes is added or changed here in
the same change. Before a port's first version its names are free; after it, a rename is a major
version.

The names are those of each port's first implementation, but for those of a text's length, which no
port has yet. The entry points of a format are the questions the case format names: a raising read,
a read that answers nothing where it refuses, a read that answers whether, a read of octets, a read
of a range of a larger text, the making of a parser from options, the judgement of a value by the
options, why and where a text is refused answered without raising, and a write.

## Addresses: `ipv4`, `ipv6`

| Question | Java | TypeScript |
| --- | --- | --- |
| An IPv4 address, an IPv6 address | `Inet4Address`, `Inet6Address`, the JDK's | `Ipv4Address`, `Ipv6Address`: RFC 5952's text |
| Read a text, raising a refusal | `InternetAddress.parseIpv4(text)`, `parseIpv6(text)` | `parseIpv4Address(text)`, `parseIpv6Address(text)` |
| Read a text, answering nothing where it refuses | `tryParseIpv4`, `tryParseIpv6`, an `Optional` | `tryParseIpv4Address`, `tryParseIpv6Address`, `undefined` |
| Whether a text is one | `isIpv4(text)`, `isIpv6(text)` | `isValidIpv4Address(text)`, `isValidIpv6Address(text)` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Read octets | a parser's `parse(byte[], from, to, value, refusal)` | |
| Why and where a text is refused, without raising | a parser's `parse(text, value, refusal)` | |
| Make a parser from options | `InternetAddress.ipv4Parser()`, `ipv6Parser()`: a builder of `within`, `excluding` | `ipv4AddressParser({ within?, excluding? })`, `ipv6AddressParser(...)` |
| What is wrong with the options | `build()` raises at the first | `ipv4AddressOptionViolations(options)`, `ipv6AddressOptionViolations(options)` |
| Judge an address by the options | `parser.violation(address)` | `parser.violation(address)` |
| Write an address | `InternetAddress.text(address)` | the value itself |
| Its octets, and an address from them | `address.getAddress()`, `InetAddress.getByAddress(octets)`, the JDK's | `ipv4AddressToBytes`, `ipv4AddressFromBytes`, and the two for IPv6 |
| A refusal of a text: its reason, its index | `InternetAddressSyntaxException`: `reason()`, `index()` | `InternetAddressSyntaxError`: `reason`, `index` |
| A refusal by an option: the option | `InternetAddressConstraintException`: `constraint()` | `InternetAddressConstraintError`: `constraint` |

## Networks: `cidr4`, `cidr6`, `cidr4-network`, `cidr6-network`

| Question | Java | TypeScript |
| --- | --- | --- |
| A network of one family, of either | `CidrInet4Network`, `CidrInet6Network`, under `CidrNetwork` | `Ipv4Network`, `Ipv6Network`, `CidrNetwork`: the text |
| Read a text, raising a refusal | `CidrInet4Network.parse`, `CidrInet6Network.parse` | `parseIpv4Network`, `parseIpv6Network` |
| Read a text, answering nothing where it refuses | `tryParse` | `tryParseIpv4Network`, `tryParseIpv6Network` |
| Whether a text is one | `isWellFormed` | `isValidIpv4Network`, `isValidIpv6Network` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Why and where a text is refused, without raising | a parser's `parse(text, value, refusal)` | |
| Make a parser from options, held to zero host bits | `CidrInet4Network.parser()`, `CidrInet6Network.parser()`: a builder of `minPrefix`, `maxPrefix`, `within`, `excluding` | `ipv4NetworkParser({ minPrefix?, maxPrefix?, within?, excluding? })`, `ipv6NetworkParser(...)` |
| What is wrong with the options | `build()` raises at the first | `ipv4NetworkOptionViolations(options)`, `ipv6NetworkOptionViolations(options)` |
| Judge a network by the parser's rule and options | `parser.violation(network)` | `parser.violation(network)` |
| Write a network | `text()` | the value itself |
| A network from a prefix and a length | `new CidrInet4Network(prefix, length)`, `CidrNetwork.of(prefix, length)` | `ipv4Network(prefix, length)`, `ipv6Network(prefix, length)` |
| Its prefix, length, family's width | `prefix()`, `prefixLength()`, `familyBits()` | `networkPrefix(n)`, `networkPrefixLength(n)`, `networkFamilyBits(n)` |
| Whether it holds an address or a network; whether two overlap; its halves | `contains`, `overlaps`, `halves()` | `networkContains`, `networkOverlaps`, `networkHalves` |
| Whether no bit past the prefix is set | `hostBitsAreZero()` | `networkHostBitsAreZero(n)` |
| A refusal of a text: its reason, its index | `CidrSyntaxException`: `reason()`, `index()` | `CidrSyntaxError`: `reason`, `index` |
| A refusal by the rule or an option | `CidrConstraintException`: `constraint()` | `CidrConstraintError`: `constraint` |

## EUIs: `eui48`, `eui64`

| Question | Java | TypeScript |
| --- | --- | --- |
| An EUI-48, an EUI-64 | `byte[]` | `Uint8Array` |
| Read a text, raising a refusal | `MacAddress.parseEui48`, `parseEui64` | `parseEui48`, `parseEui64` |
| Read a text, answering nothing where it refuses | `tryParseEui48`, `tryParseEui64` | `tryParseEui48`, `tryParseEui64` |
| Whether a text is one | `isEui48`, `isEui64` | `isValidEui48`, `isValidEui64` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Why and where a text is refused, without raising | `parseEui48(text, value, refusal)`, `parseEui64(...)` | |
| Write an EUI | `writeEui48(long, byte[], int)`, `writeEui64(...)` | `eui48Text(octets)`, `eui64Text(octets)` |
| A refusal of a text: its reason, its index | `MacAddressSyntaxException`: `reason()`, `index()` | `MacAddressSyntaxError`: `reason`, `index` |

## Host names and hosts: `host-name`, `host`

| Question | Java | TypeScript |
| --- | --- | --- |
| A host name | `HostName` | `HostName`: its lower-case text |
| Read a host name, raising a refusal | `HostName.parse` | `parseHostName` |
| Read a text, answering nothing where it refuses | `HostName.tryParse` | `tryParseHostName` |
| Whether a text is one | `HostName.isValid` | `isValidHostName` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Read octets | a parser's `parse(byte[], from, to, value, refusal)` | |
| Why and where a text is refused, without raising | a parser's `parse(text, value, refusal)` | |
| Make a parser from options | `HostName.parser()`: a builder of `allowIdn` | `hostNameParser({ allowIdn? })` |
| Judge a name by the options | `parser.violation(name)` | `parser.violation(name)` |
| Its text with U-labels, with A-labels | `unicode()`, `ascii()` | the value itself, `hostNameAscii(name)` |
| A host, a name or an address | `Host`: `HostName` or `Host.Address` | `Host`: `HostName`, `Ipv4Address` or `Ipv6Address` |
| Read a host: raising, answering nothing, whether | `Host.parse`, `tryParse`, `isValid` | `parseHost`, `tryParseHost`, `isValidHost` |
| Read a range of a larger text as a host, and why and where one is refused, without raising | `Host.parse(text, from, to, value, refusal)` alone, of octets too | |
| Write a host | `text()` | the value itself |
| A refusal of a text: its reason, its index | `HostSyntaxException`: `reason()`, `index()` | `HostSyntaxError`: `reason`, `index` |
| A refusal by an option | `HostNameConstraintException`: `constraint()` | `HostNameConstraintError`: `constraint` |

## Punycode and IDNA2008 over one label: `punycode`

| Question | Java | TypeScript |
| --- | --- | --- |
| Read Punycode, answering nothing where it refuses | `Idna.decodePunycode(text)`, an `Optional` | `decodePunycode(text)` |
| Read Punycode, raising a refusal | | `parsePunycode(text)` |
| Why and where a text is no Punycode, without raising | | `punycodeRefusal(text)` |
| A refusal of a text: its reason, its index | | `PunycodeSyntaxError`: `reason`, `index` |
| Write a text as Punycode, answering nothing where it refuses | `Idna.encodePunycode(text)`, an `Optional` | `encodePunycode(text)` |
| RFC 5892's derived property of a code point | `Idna.property(codePoint)` | `idnaProperty(codePoint)` |
| The first character a label may not hold | `Idna.characterViolation(label)` | `idnaCharacterViolation(label)` |
| Whether RFC 5893's rule applies, and what it refuses | `Idna.hasRightToLeft`, `Idna.bidiViolation` | `idnaHasRightToLeft`, `idnaBidiViolation` |
| The Unicode version a host name is judged by | | `idnaUnicodeVersion()` |

Punycode read, and Punycode written, has 59 octets at most, what an A-label holds after its `xn--`,
and no option changes it. A longer text is refused before it is read, and a text whose Punycode
would be longer is not written. The reason is `TOO_LONG`, where a port gives one.

## References and mailboxes: `uri-reference`, `iri-reference`, `mailbox`

| Question | Java | TypeScript |
| --- | --- | --- |
| A reference | `Iri` | `Iri`, and `Uri`: the text as written |
| Read a text, raising a refusal | `Iri.parse(text, grammar)` | `parseUri`, `parseIri` |
| Read a text, answering nothing where it refuses | `Iri.tryParse` | `tryParseUri`, `tryParseIri` |
| Whether a text is one | `Iri.isValid` | `isValidUri`, `isValidIri` |
| Read a range of a larger text | a parser's reads with `(text, from, to)` | |
| Read octets | a parser's `parse(byte[], from, to, value, refusal)` | |
| Why and where a text is refused, without raising | a parser's `parse(text, value, refusal)` | |
| Make a parser from options | `Iri.uriParser()`, `Iri.iriParser()`: a builder of `minLength`, `maxLength`, `schemes`, `allowRelative`, `allowFragment` | `uriParser({ minLength?, maxLength?, schemes?, allowRelative?, allowFragment? })`, `iriParser(...)` |
| Judge a reference by the options | `parser.violation(reference)` | `parser.violation(reference)` |
| Its components; whether it has no scheme | `scheme()`, `authority()`, `path()`, `query()`, `fragment()`; `isRelative()` | `iriComponents(iri)`; `isRelativeIri(iri)` |
| A reference as the host's URI type | `toJavaUri()`, `fromJavaUri` | |
| A refusal of a text: its reason, its index | `IriSyntaxException`: `reason()`, `index()` | `IriSyntaxError`: `reason`, `index` |
| A refusal by an option | `IriConstraintException`: `constraint()` | `IriConstraintError`: `constraint` |
| A mailbox; its local part, its domain | `Mailbox`: `localPart()`, `domain()` | `Mailbox`: `mailboxLocalPart(m)`, `mailboxDomain(m)` |
| Read a mailbox: raising, answering nothing, whether | `Mailbox.parse`, `tryParse`, `isValid` | `parseMailbox`, `tryParseMailbox`, `isValidMailbox` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Make a parser from options | `Mailbox.parser()`: a builder of `allowDotAtomDomain`, `allowInternationalized`, and with the first `minLength`, `maxLength` | `mailboxParser({ allowDotAtomDomain?, allowInternationalized?, minLength?, maxLength? })` |
| Options no mailbox parser has | `IllegalArgumentException` from `build()` | `RangeError` |
| A refusal of a text: its reason, its index | `MailboxSyntaxException`: `reason()`, `index()` | `MailboxSyntaxError`: `reason`, `index` |
| A refusal by an option, its length's alone | `MailboxConstraintException`: `constraint()`, `MIN_LENGTH`, `MAX_LENGTH` | `MailboxConstraintError`: `constraint`, the same, as strings |

## URI Templates: `uri-template`, `uri-template-expansion`

| Question | Java | TypeScript |
| --- | --- | --- |
| A URI Template | `UriTemplate`: equal by its text | `UriTemplate`: frozen plain data, `{ text, level, variables }` |
| Read a template: raising, answering nothing, whether | `UriTemplate.parse`, `tryParse`, `isValid` | `parseUriTemplate`, `tryParseUriTemplate`, `isValidUriTemplate` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Why and where a text is refused, without raising | | `uriTemplateRefusal(text)`, `parser.refusal(text)` |
| Make a parser from options | `UriTemplate.parser()`: a builder of `minLength`, `maxLength`, `maxLevel` | `uriTemplateParser({ minLength?, maxLength?, maxLevel? })`, a `UriTemplateParser`: `parse`, `tryParse`, `isValid`, `refusal`, `violation`, `options` |
| What is wrong with the options | `build()` raises at the first | `uriTemplateOptionViolations(options)` |
| Judge a template by the options | `parser.violation(template)` | `parser.violation(template)` |
| Its level; its variables' names in order of first use | `level()`; `variables()` | `level`; `variables` |
| A variable's value: a string, a list, a map in its order | `UriTemplate.Value.of(String)`, `of(List<String>)`, `of(SequencedMap<String, String>)` | `UriTemplateValue`: a `string`, a `readonly string[]`, a `ReadonlyMap<string, string \| undefined>`; the variables, `UriTemplateVariables`: a `Map`, an object's own properties, or `(name) => value` |
| Expand a template | `expand(Function<String, Value>)`, `expand(Map<String, Value>)`, a `String`; `expand(variables, StringBuilder)` appends | `expandUriTemplate(template, variables)`, a `string` |
| Expand a template and read it as a reference | `expand(variables, IriReferenceParser)`, an `Iri` | `expandUriTemplate(template, variables, parser)`, the parser's value |
| A refusal of a text: its reason, its index | `UriTemplateSyntaxException`: `reason()`, `index()` | `UriTemplateSyntaxError`: `reason`, `index` |
| A refusal by an option | `UriTemplateConstraintException`: `constraint()` | `UriTemplateConstraintError`: `constraint`, `MIN_LENGTH`, `MAX_LENGTH`, `MAX_LEVEL`; the template, `template`, absent for a length |
| A refusal of an expansion: its reason, the variable's index in the template | `UriTemplateExpansionException`: `reason()`, `index()` | `UriTemplateExpansionError`, a `RangeError`: `reason`, `index`, `variable` |

## Hosts and ports: `host-port`

| Question | Java | TypeScript |
| --- | --- | --- |
| A host and an optional port | `HostPort(Host host, OptionalInt port)` | `HostPort`: its canonical text, a branded `string` |
| Read a text: raising, answering nothing, whether | `HostPort.parse`, `tryParse`, `isValid` | `parseHostPort`, `tryParseHostPort`, `isValidHostPort` |
| Read a range of a larger text | each read with `(text, from, to)` | |
| Read octets | a parser's `parse(byte[], from, to, value, refusal)` | |
| Why and where a text is refused, without raising | a parser's `parse(text, value, refusal)`: `HostPortValue`, `HostPortRefusal` | `hostPortRefusal(text)`, `parser.refusal(text)` |
| Make a parser from options | `HostPort.parser()`: a builder of `allowIdn`, `allowNoPort`, `minPort`, `maxPort`; `HostPortParser.ANY` has none set | `hostPortParser({ allowIdn?, allowNoPort?, minPort?, maxPort? })`, a `HostPortParser` |
| What is wrong with the options | `build()` raises at the first | `hostPortOptionViolations(options)` |
| Judge a host and port by the options | `parser.violation(hostPort)` | `parser.violation(hostPort)` |
| Write a host and port | `text()` | the value itself |
| A host and port from a host and a port; its host, its port | `HostPort.of(host, port)`, `of(host)`; `host()`, `port()` | `hostPort(host, port?)`; `hostPortHost(value)`, `hostPortPort(value)` |
| A refusal of a text: its reason, its index | `HostPortSyntaxException`: `reason()`, `index()`; `getCause()`, the host's `HostSyntaxException` | `HostPortSyntaxError`: `reason`, `index?`; its `cause`, the host's `HostSyntaxError` |
| A refusal by an option | `HostPortConstraintException`: `constraint()` | `HostPortConstraintError`: `constraint`, `ALLOW_IDN`, `ALLOW_NO_PORT`, `MIN_PORT`, `MAX_PORT`; the value, `hostPort` |

## The length of a text

A reference, a URI Template and a mailbox of any dot-atom domain are held to a greatest length, in
octets of UTF-8, by every read above: 8,192 for the first two and 1,024 for the last, unless a
parser sets `maxLength`, to 65,536 and 8,192 at most. A text of a length refused is a refusal by the
option, `MIN_LENGTH` or `MAX_LENGTH`, whose value is empty or absent. Every other format is bounded
by its standard or its form, and has no such option.

## The caller's own functions

In the Java a read may be given what makes the value and what answers a refusal, so that the caller
builds its own of each. The TypeScript has no such entry point.

| Format | What makes the value | What answers a refusal | The two bound once |
| --- | --- | --- | --- |
| Addresses | `Inet4AddressValue`, `Inet6AddressValue` | `Inet4AddressRefusal`, `Inet6AddressRefusal` | `InternetAddressReader` |
| Networks | `CidrInet4NetworkValue`, `CidrInet6NetworkValue` | `CidrInet4NetworkRefusal`, `CidrInet6NetworkRefusal` | `CidrNetworkReader` |
| EUIs | `MacAddressValue` | `MacAddressRefusal` | `MacAddressReader`, by `eui48Reader`, `eui64Reader` |
| Host names | `HostNameValue` | `HostNameRefusal` | `HostNameReader` |
| Hosts | `HostValue` | `HostRefusal` | `HostReader` |
| References | `IriValue` | `IriRefusal` | `IriReader` |
| Mailboxes | `MailboxValue` | `MailboxRefusal` | `MailboxReader` |
| Hosts and ports | `HostPortValue` | `HostPortRefusal` | `HostPortReader` |

A refusal by an option names the option, in the port's own casing, as the case format says. A
refusal whose reason names no position has no index: `-1` in Java, an absent `index` in
TypeScript.
