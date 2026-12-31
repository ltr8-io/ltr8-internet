# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question asked
of every port, stated without a host's words, and a column is a port's name for it. An empty cell
says the port has no such entry point. A name a port adds or changes is added or changed here in
the same change. Before a port's first version its names are free; after it, a released name is
renamed only where the ruling quoted in ltr8-io/ltr8-internet#80 says so, in the next minor version
agreed in every port.

The names are those of each port at `main`. Every port has released 1.0.0, so a name that a port
released is renamed only where the ruling quoted in ltr8-io/ltr8-internet#80 says so, in the next
minor version agreed in every port. Every port's `main` has replaced its parsers with formats,
in no release yet, and each column names the formats. The Java's `CHANGELOG.md`, Unreleased, What
the formats replace, the README of the Python and the Go, What the formats replace, and the README
of the TypeScript and the Rust, From 1.0, list what each replaces.
The suite states four options that narrow a read by the names `refuse_idn`, `refuse_no_port`,
`refuse_relative` and `refuse_fragment`, each false where unset and refusing as syntax, with a
reason and an index (ltr8-io/ltr8-internet#80). Every port's `main` pins `fca64b7`, a commit of this
hub's `main` that states them, and holds the four by the names below, on its `main` and in no
release. The constraints that 1.0.0 refused them by are removed in every port: the host name's
constraint error, the `constraint` of a host name's and a host and port's refusal interfaces where a
port had one, and the four constraints `ALLOW_IDN`, `ALLOW_NO_PORT`, `ALLOW_RELATIVE` and
`ALLOW_FRAGMENT`. The TypeScript's factories, and `hostPortOptionViolations` and
`iriOptionViolations`, throw a `TypeError` for a removed key of any value but `undefined`,
`allowIdn is removed: refuseIdn takes its place` and the like, before any other option is read; the
Python raises a `TypeError` for an unknown keyword, as for any.

A refusal for `INTERNATIONALIZED_LABEL`, `MISSING_PORT`, `MISSING_SCHEME` or `FRAGMENT` says what
its reason says and nothing of the rest of the text. Each option is judged in its place in the
grammar, and the read stops there, so the text may be wrong elsewhere too: under `refuse_relative`,
`: : :` is `MISSING_SCHEME` at 0, though it is no reference at all and the read without the option
refuses it as `COLON_IN_FIRST_SEGMENT` at 0; under `refuse_idn`, `bücher..a` is
`INTERNATIONALIZED_LABEL` at 0, though it has an empty label (`choice-host-name.options-edges.53`
and `.54`). A caller's message for one of the four does not say that the text is otherwise well
formed.

Where the ports differ in a question's answer or its shape, beside its name,
[`differences.md`](differences.md) says so. The types each port takes from its host, and why, are
below, under The types each port takes. The entry points of a format are the questions the case
format names: a raising read, a read that answers nothing where it refuses, a read that answers
whether, a read of octets, a read of a range of a larger text, the making of a parser from options,
the judgement of a value by the options, why and where a text is refused answered without raising,
and a write.

## Addresses: `ipv4`, `ipv6`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| An IPv4 address, an IPv6 address | `Inet4Address`, `Inet6Address`, the JDK's | `Ipv4Address`, `Ipv6Address`: RFC 5952's text | `ipaddress.IPv4Address`, `IPv6Address`, the standard library's | `netip.Addr`, the standard library's, for either | `std::net::Ipv4Addr`, `Ipv6Addr`, the standard library's |
| Read a text, raising a refusal | a format's `readInet4Address(text)`, `readInet6Address(text)`, of `Ipv4AddressFormat` and `Ipv6AddressFormat`; `readValue(text, value)` and `readString(text)` beside each | a format's `read(text)`, of `Ipv4AddressFormat` and `Ipv6AddressFormat`; `readValue(text, value)` and `readString(text)` beside each | a format's `read(text)`, of `Ipv4AddressFormat` and `Ipv6AddressFormat`; `read_value(text, value)` and `read_str(text)` beside each | a format's `Parse(text)`, of `StandardIPv4Address` and `StandardIPv6Address`, and an `error`; `ParseString(text)`, and `ParseIPv4AddressValue(format, text, value)` and `ParseIPv6AddressValue`, beside it | a format's `read(text)`, of `Ipv4AddressFormat::STANDARD` and `Ipv6AddressFormat::STANDARD`, a `Result`; `read_value(text, value)` and `read_str(text)` beside it |
| Read a text, answering nothing where it refuses | `tryReadInet4Address`, `tryReadInet6Address`, `tryReadValue`, `tryReadString`, each an `Optional` | `tryRead`, `tryReadValue`, `tryReadString`, each `undefined` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses | `TryParse`, `TryParseString`, `TryParseIPv4AddressValue` and the like, each with `false` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses |
| Whether a text is one | a format's `isValid(text)` | a format's `isValid(text)` | a format's `is_valid(text)` | a format's `Valid(text)` | a format's `is_valid(text)` |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Read octets | each read with `(byte[], from, to)` |  | each read of its UTF-8 as `bytes`, a `bytearray` or a `memoryview`, the type `Octets`; an index counts octets | `ParseBytes(octets, from, to)` and the like of each read: a `string` holds any octets | the same reads, of octets |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `Ipv4AddressFormat.builder()`, `Ipv6AddressFormat.builder()`: `within`, `excluding`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none | `ipv4AddressFormat({ within?, excluding?, readRefusal?, writeRefusal? })`, `ipv6AddressFormat(...)`; `STANDARD_IPV4_ADDRESS_FORMAT`, `STANDARD_IPV6_ADDRESS_FORMAT`, of none | `Ipv4AddressFormat(within=..., excluding=..., read_refusal=..., write_refusal=...)`, `Ipv6AddressFormat(...)`, each by keyword; `STANDARD`, of none | `NewIPv4AddressFormat(IPv4AddressOptions{Within: ...})`, `NewIPv6AddressFormat(...)`, and an `error`: `Within`, `Excluding`, `ReadRefusal`, `WriteRefusal`; `StandardIPv4Address`, `StandardIPv6Address`, of none | `Ipv4AddressFormat::builder()`, `Ipv6AddressFormat::builder()`: `within`, `excluding`, then `build()`, a `Result`; `STANDARD`, of none |
| What is wrong with the options | `build()` raises at the first | `ipv4AddressOptionViolations(options)`, `ipv6AddressOptionViolations(options)`; the factory throws a `RangeError` at the first | the `ValueError` raised, or a `TypeError` for a wrong type | an `*OptionError`, which names the option: `Option` | the `BuildError` of `build()` |
| Judge an address by the options | none: a format's `isWritable(address)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(address)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(address)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(address)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(address)` answers whether its write, which the options judge, succeeds |
| Write an address | `InternetAddress.text(address)`, which takes no option | the value itself | `address_text(address)` | `AddrText(address)`, and an `error` | `address.to_string()`, the host's |
| Its octets, and an address from them | `address.getAddress()`, the JDK's; of IPv4 `InetAddress.getByAddress(octets)`, and of IPv6 `Inet6Address.getByAddress(null, octets, -1)` or `InternetAddress.inet6Address(high, low)`, since the JDK's `getByAddress(octets)` answers an `Inet4Address` for an IPv4-mapped address | `ipv4AddressToBytes`, `ipv4AddressFromBytes`, and the two for IPv6 | `address.packed`, `IPv4Address(octets)`, the host's | `address.AsSlice()`, `netip.AddrFromSlice(octets)`, the host's | `address.octets()`, `Ipv4Addr::from(octets)`, the host's |
| A refusal of a text: its reason, its index | `InternetAddressSyntaxException`: `reason()`, `index()` | `InternetAddressSyntaxError`: `reason`, `index` | `AddressSyntaxError`: `reason`, `index` | `*AddressSyntaxError`: `Reason`, `Index` | `AddressParserError::Syntax`: `reason`, `index` |
| A refusal by an option: the option | `InternetAddressConstraintException`: `constraint()`, `WITHIN` or `EXCLUDING`, and no bound, since each is a set | `InternetAddressConstraintError`: `constraint`, and no `bound`, since each is a set | `AddressConstraintError`: `constraint`; `bound`, `None`, since each is a set | `*AddressConstraintError`: `Constraint`; `Bound`, an `int64`, -1, since each is a set | `AddressParserError::Constraint`: `constraint`, and no bound |
| Every refusal of a parse | `InternetAddressParserException`, sealed and abstract, an `IllegalArgumentException`: an `InternetAddressSyntaxException` or an `InternetAddressConstraintException`, and no other; a `switch` over it needs no default | `InternetAddressParserError`, the type `InternetAddressSyntaxError \| InternetAddressConstraintError`, and `isInternetAddressParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `AddressParserError`, a `ValueError`: an `AddressSyntaxError` or an `AddressConstraintError`, and no other; an `InternetError`, as each family's base is | `AddressParserError`, an interface that `*AddressSyntaxError` and `*AddressConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `AddressParserError`, the enum of `Syntax` and `Constraint`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Write an address under the options, refused as its text's read is | a format's `write(sink, address)`, `write(sink, int)` of IPv4, `write(sink, long, long)` of IPv6, `write(byte[], offset, …)`, and `write(sink, String)`, of the text as given; `isWritable` of each | a format's `write(address)`, `writeParts(bits)`, a `number` of IPv4 and a `bigint` of IPv6, and `writeString(text)`, of the text as given, each a `string`; `isWritable`, `isWritableParts` and `isWritableString` | a format's `write(address)`, `write_value(bits)`, of an `int`, and `write_str(text)`, of the text as given, each a `str`; `is_writable`, `is_writable_value` and `is_writable_str` | a format's `Append(dst, address)`, `AppendBits(dst, bits)`, a `uint32` of IPv4 and two `uint64` of IPv6, and `AppendString(dst, text)`, of the text as given, each answering the destination and an `error`; `Writable`, `WritableBits` and `WritableString` | a format's `write(sink, address)`, `write_parts(sink, bits)`, a `u32` of IPv4 and a `u128` of IPv6, and `write_str(sink, text)`, of the text as given, into a `String` or a `Vec<u8>`; `is_writable`, `is_writable_parts` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax` of a `String`, `constraint`, handed the text that would have been written, and of IPv6 `unwritable`, `SCOPED_ADDRESS`; by default the read's exceptions, and an `InternetTextException` | the format's `writeRefusal`: `syntax` of a text written as given and `constraint`, handed the text that would have been written; by default the read's errors. It has no `unwritable`: an address is a text, which holds no scope | the format's `WriteRefusal`: `syntax` of a text written as given, `constraint`, handed the text that would have been written, and of IPv6 `unwritable`, `SCOPED_ADDRESS`; by default the read's exceptions, and an `InternetTextError` | the format's `WriteRefusal`: `Syntax` of a text written as given and `Constraint`, handed the text that would have been written, and `Unwritable`, `SCOPED_ADDRESS` and `ZERO_ADDRESS`; by default the read's errors, and a `*TextError` | the `Err`: `AddressParserError::Syntax` of a text written as given and `Constraint`, as the read gives them. An `Ipv4Addr` and an `Ipv6Addr` hold no scope, so no address is unwritable |

## Networks: `cidr4`, `cidr6`, `cidr4-network`, `cidr6-network`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A network of one family, of either | `CidrInet4Network`, `CidrInet6Network`, under `CidrNetwork` | `Ipv4Network`, `Ipv6Network`, `CidrNetwork`: the text | `ipaddress.IPv4Interface`, `IPv6Interface`, the standard library's: each holds the host bits, and is what `parse_ipv4_network` and `parse_ipv6_network` answer. A network format answers `IPv4Network`, `IPv6Network`, which hold none | `netip.Prefix`, the standard library's, for either: it holds the host bits | `Ipv4Network`, `Ipv6Network`, each a struct whose fields are private |
| Read a text, raising a refusal | `CidrInet4Network.parse`, `CidrInet6Network.parse`, host bits kept; a format's `readCidrInet4Network(text)`, `readCidrInet6Network(text)`, of `Ipv4NetworkFormat` and `Ipv6NetworkFormat`, with `readValue` and `readString` | `parseIpv4Network`, `parseIpv6Network`, host bits kept; a format's `read(text)`, of `Ipv4NetworkFormat` and `Ipv6NetworkFormat`, with `readValue` and `readString` | `parse_ipv4_network(text)`, `parse_ipv6_network(text)`, host bits kept; a format's `read(text)`, of `Ipv4NetworkFormat` and `Ipv6NetworkFormat`, with `read_value` and `read_str` | `ParseIPv4Network(text)`, `ParseIPv6Network(text)`, host bits kept, and an `error`; a format's `Parse(text)`, of `StandardIPv4Network` and `StandardIPv6Network`, with `ParseString` and `ParseIPv4NetworkValue` and `ParseIPv6NetworkValue` | `Ipv4Network::parse(text)`, `Ipv6Network::parse(text)`, host bits kept, a `Result`, and `FromStr`; a format's `read(text)`, of `Ipv4NetworkFormat::STANDARD` and `Ipv6NetworkFormat::STANDARD`, with `read_value` and `read_str` |
| Read a text, answering nothing where it refuses | `tryParse`; a format's `tryRead…`, each an `Optional` | `tryParseIpv4Network`, `tryParseIpv6Network`; a format's `tryRead`, `tryReadValue`, `tryReadString`, each `undefined` where it refuses | `try_parse_ipv4_network`, `try_parse_ipv6_network`; a format's `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses | a format's `TryParse`, `TryParseString`, `TryParseIPv4NetworkValue` and the like, each with `false` where it refuses | `.ok()` of a plain read's `Result`; a format's `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses |
| Whether a text is one | `isWellFormed`; a format's `isValid` | `isValidIpv4Network`, `isValidIpv6Network`; a format's `isValid` | `is_ipv4_network`, `is_ipv6_network`; a format's `is_valid` | `ValidIPv4Network`, `ValidIPv6Network`; a format's `Valid` | `Ipv4Network::is_valid`, `Ipv6Network::is_valid`; a format's `is_valid` |
| Read a range of a larger text | each read with `(text, from, to)` | each read of a format with `(text, from, to)`; `parseIpv4Network` and the rest read no range | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read of a format, an index counting from the whole text's start; of a plain read, a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options, held to zero host bits | `Ipv4NetworkFormat.builder()`, `Ipv6NetworkFormat.builder()`: `minPrefix`, `maxPrefix`, `within`, `excluding`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none; each reads octets with `(byte[], from, to)` | `ipv4NetworkFormat({ minPrefix?, maxPrefix?, within?, excluding?, readRefusal?, writeRefusal? })`, `ipv6NetworkFormat(...)`; `STANDARD_IPV4_NETWORK_FORMAT`, `STANDARD_IPV6_NETWORK_FORMAT`, of none | `Ipv4NetworkFormat(min_prefix=..., max_prefix=..., within=..., excluding=..., read_refusal=..., write_refusal=...)`, `Ipv6NetworkFormat(...)`; `STANDARD`, of none; each read of a format, and `parse_ipv4_network` and `parse_ipv6_network` and their `try_parse_` and `is_` forms, takes octets too | `NewIPv4NetworkFormat(IPv4NetworkOptions{MinPrefix: ...})`, `NewIPv6NetworkFormat(...)`, and an `error`: `MinPrefix`, `MaxPrefix`, each an `*int64`, `Within`, `Excluding`, `ReadRefusal`, `WriteRefusal`; `StandardIPv4Network`, `StandardIPv6Network`, of none; each read of a format has its `Bytes` form, of octets | `Ipv4NetworkFormat::builder()`, `Ipv6NetworkFormat::builder()`: `min_prefix`, `max_prefix`, `within`, `excluding`, then `build()`, a `Result`; `STANDARD`, of none; each read takes octets too |
| What is wrong with the options | `build()` raises at the first | `ipv4NetworkOptionViolations(options)`, `ipv6NetworkOptionViolations(options)`; the factory throws a `RangeError` at the first | the `ValueError` raised, or a `TypeError` for a wrong type | an `*OptionError`, which names the option: `Option` | the `BuildError` of `build()` |
| Judge a network by the parser's rule and options | none: a format's `isWritable(network)` answers whether its write, which the rule and the options judge, succeeds | none: a format's `isWritable(network)` answers whether its write, which the rule and the options judge, succeeds | none: a format's `is_writable(network)` answers whether its write, which the rule and the options judge, succeeds; an `IPv4Interface` or `IPv6Interface` is a `TypeError` to it | none: a format's `Writable(network)` answers whether its write, which the rule and the options judge, succeeds | none: a format's `is_writable(network)` answers whether its write, which the rule and the options judge, succeeds |
| Write a network, its host bits kept: the plain write of `cidr4` and `cidr6` alone, since `cidr4-network` and `cidr6-network` have none | `CidrInet4Network.writeText(address, length, sink)` and `(…, byte[], offset)`, `CidrInet6Network.writeText(high, low, length, byte[], offset)`, which take no option | the value itself | `network_text(network)` | `NetworkText(network)`, and an `error` | `Display`, `network.to_string()` |
| A network from a prefix and a length | `new CidrInet4Network(prefix, length)`, `CidrNetwork.of(prefix, length)` | `ipv4Network(prefix, length)`, `ipv6Network(prefix, length)` | `IPv4Interface((octets, length))`, the host's | `netip.PrefixFrom(address, length)`, the host's | `Ipv4Network::new(address, length)`, a `Result` |
| Its prefix, length, family's width | `prefix()`, `prefixLength()`, `familyBits()` | `networkPrefix(n)`, `networkPrefixLength(n)`, `networkFamilyBits(n)` | `network.ip`, `network.network.prefixlen`, `network.max_prefixlen`, the host's | `network.Addr()`, `network.Bits()`, `network.Addr().BitLen()`, the host's | `network.address()`, `network.prefix_length()`, `Ipv4Network::BITS` |
| Whether it holds an address or a network; whether two overlap; its halves, of the network's block with no host bit | `contains`, `overlaps`, `halves()` | `networkContains`, `networkOverlaps`, `networkHalves` | `in`, `overlaps`, `subnets()` of `network.network`, the host's | `network.Contains(address)`, `network.Overlaps(other)`, the host's; `NetworkContains(outer, inner)` and `NetworkHalves(p)`, which answers `(lower, upper, ok)`, the halves of the network's block with no host bit, the lower first, and is `ok` false at the full width | `contains`, `contains_network`, `overlaps`, `halves()` |
| Whether no bit past the prefix is set | `hostBitsAreZero()` | `networkHostBitsAreZero(n)` | `network.ip == network.network.network_address`, the host's | `network == network.Masked()`, the host's | `network.host_bits_are_zero()` |
| A refusal of a text: its reason, its index | `CidrSyntaxException`: `reason()`, `index()` | `CidrSyntaxError`: `reason`, `index` | `NetworkSyntaxError`: `reason`, `index` | `*NetworkSyntaxError`: `Reason`, `Index` | `NetworkParserError::Syntax`: `reason`, `index` |
| A refusal by the rule or an option | `CidrConstraintException`: `constraint()`; `bound()`, a `long`: the format's `minPrefix` or `maxPrefix` for `MIN_PREFIX` and `MAX_PREFIX`, and -1 for `ZERO_HOST_BITS`, `WITHIN` and `EXCLUDING` | `CidrConstraintError`: `constraint`; `bound?`, a `number`: the format's `minPrefix` or `maxPrefix` for `MIN_PREFIX` and `MAX_PREFIX`, and absent for `ZERO_HOST_BITS`, `WITHIN` and `EXCLUDING` | `NetworkConstraintError`: `constraint`; `bound`, an `int`: the format's `min_prefix` or `max_prefix` for `MIN_PREFIX` and `MAX_PREFIX`, and `None` for `ZERO_HOST_BITS`, `WITHIN` and `EXCLUDING` | `*NetworkConstraintError`: `Constraint`; `Bound`, an `int64`: the format's `MinPrefix` or `MaxPrefix` for `MIN_PREFIX` and `MAX_PREFIX`, and -1 for `ZERO_HOST_BITS`, `WITHIN` and `EXCLUDING` | `NetworkParserError::HostBits`, of the rule; `NetworkParserError::Bound`: `constraint`, `bound`, of `min_prefix` and `max_prefix`; `NetworkParserError::Constraint`: `constraint`, of `within` and `excluding` |
| Every refusal of a parse | `CidrNetworkParserException`, sealed and abstract, an `IllegalArgumentException`: a `CidrSyntaxException` or a `CidrConstraintException`, and no other; a `switch` over it needs no default | `CidrNetworkParserError`, the type `CidrSyntaxError \| CidrConstraintError`, and `isCidrNetworkParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `NetworkParserError`, a `ValueError`: a `NetworkSyntaxError` or a `NetworkConstraintError`, and no other | `NetworkParserError`, an interface that `*NetworkSyntaxError` and `*NetworkConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `NetworkParserError`, the enum of `Syntax`, `HostBits`, `Bound`, `Constraint` and `Unwritable`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Write a network under the rule and the options, refused as its text's read is | a format's `write(sink, network)`, `write(sink, int, int)` of IPv4, `write(sink, long, long, int)` of IPv6, `write(byte[], offset, …)`, and `write(sink, String)`; `isWritable` of each | a format's `write(network)`, `writeParts(bits, prefixLength)`, and `writeString(text)`; `isWritable`, `isWritableParts` and `isWritableString` | a format's `write(network)`, of an `IPv4Network` or `IPv6Network`, `write_value(bits, prefix_length)`, and `write_str(text)`, each a `str`; `is_writable`, `is_writable_value` and `is_writable_str` | a format's `Append(dst, network)`, `AppendBits(dst, bits, prefixLength)`, and `AppendString(dst, text)`; `Writable`, `WritableBits` and `WritableString` | a format's `write(sink, network)`, `write_parts(sink, bits, prefix_length)`, and `write_str(sink, text)`; `is_writable`, `is_writable_parts` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax` of a `String`, `hostBits`, handed the prefix length, `bound`, of `MIN_PREFIX` and `MAX_PREFIX`, handed the prefix length and the bound, `constraint`, of `WITHIN` and `EXCLUDING`, and `unwritable`, `PREFIX_LENGTH`; each but `unwritable` handed the text that would have been written; by default the read's exceptions, and an `InternetTextException` | the format's `writeRefusal`: `syntax` of a text written as given, `hostBits`, handed the prefix length, `bound`, of `MIN_PREFIX` and `MAX_PREFIX`, handed the prefix length and the bound, `constraint`, of `WITHIN` and `EXCLUDING`, and `unwritable`, `PREFIX_LENGTH`; each but `unwritable` handed the text that would have been written; by default the read's errors, and an `InternetTextError` | the format's `WriteRefusal`: `syntax` of a text written as given, `host_bits`, handed the prefix length, `bound`, of `MIN_PREFIX` and `MAX_PREFIX`, handed the prefix length and the bound, `constraint`, of `WITHIN` and `EXCLUDING`, and `unwritable`, `PREFIX_LENGTH`, and of IPv6 `SCOPED_ADDRESS`; each but `unwritable` handed the text that would have been written; by default the read's exceptions, and an `InternetTextError` | the format's `WriteRefusal`: `Syntax` of a text written as given, `HostBits`, handed the prefix length, `Bound`, of `MIN_PREFIX` and `MAX_PREFIX`, handed the prefix length and the bound, `Constraint`, of `WITHIN` and `EXCLUDING`, and `Unwritable`, `PREFIX_LENGTH` and `ZERO_ADDRESS`; each but `Unwritable` handed the text that would have been written; by default the read's errors, and a `*TextError` | the `Err`: `NetworkParserError::Syntax` of a text written as given, `HostBits`, `Bound` and `Constraint`, as the read gives them, and `Unwritable`, `UnwritableReason::PrefixLength`, of a prefix length given by parts past the width |

## EUIs: `eui48`, `eui64`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| An EUI-48, an EUI-64 | `byte[]`, or its number in a `long` | `Uint8Array` | `bytes` | a `[]byte` of its width, or its number in a `uint64` | a `Vec<u8>` of its width, or its number in a `u64` |
| Read a text, raising a refusal | an `EuiFormat`'s `readBytes(text)`, `readLong(text)`: `STANDARD` reads an EUI-48, and `EuiFormat.builder().width(Width.EUI_64).build()` an EUI-64 | an `EuiFormat`'s `read(text)`, a `Uint8Array`, and `readValue(text, value)`, handed a `bigint`, with `readString(text)`: `STANDARD_EUI_FORMAT` reads an EUI-48, and `euiFormat({ width: 'EUI_64' })` an EUI-64 | an `EuiFormat`'s `read(text)`, `bytes`, and `read_int(text)`, an `int`, with `read_value(text, value)`, handed the `int`, and `read_str(text)`: `STANDARD` reads an EUI-48, and `EuiFormat(width="eui64")` an EUI-64 | an `EUIFormat`'s `Parse(text)`, a `[]byte`, and `ParseUint64(text)`, a `uint64`, with `ParseString(text)` and `ParseEUIValue(format, text, value)`, handed the `uint64`: `StandardEUI` reads an EUI-48, and `StandardEUI64`, `NewEUIFormat(EUIOptions{Width: EUI64})`, an EUI-64 | an `EuiFormat`'s `read(text)`, a `Vec<u8>`, and `read_u64(text)`, a `u64`, with `read_value(text, value)`, handed the `u64`, and `read_str(text)`: `EuiFormat::STANDARD` reads an EUI-48, and `EuiFormat::new(EuiWidth::Eui64)` an EUI-64 |
| Read a text, answering nothing where it refuses | `tryReadBytes`, an `Optional`, `tryReadLong`, an `OptionalLong` | `tryRead`, `tryReadValue`, `tryReadString`, each `undefined` where it refuses | `try_read`, `try_read_int`, `try_read_value`, `try_read_str`, each `None` where it refuses | `TryParse`, `TryParseUint64`, `TryParseString`, `TryParseEUIValue`, each with `false` where it refuses | `try_read`, `try_read_u64`, `try_read_value`, `try_read_str`, each `None` where it refuses |
| Whether a text is one | a format's `isValid` | a format's `isValid` | a format's `is_valid` | a format's `Valid` | a format's `is_valid` |
| Read a range of a larger text | each read with `(text, from, to)`, and of octets with `(byte[], from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start; each read takes octets too, an index counting octets | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start; each read takes octets too, as `ParseBytes(octets, from, to)` | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Write an EUI | a format's `write(sink, octets)`, `write(sink, long)`, `write(byte[], offset, long)`, and `write(sink, String)`; `isWritable` of each; an EUI of another width refused at the `WriteRefusal`'s `unwritable`, `EUI_WIDTH`, by default an `InternetTextException` | a format's `write(octets)`, `writeParts(bits)`, of a `bigint`, and `writeString(text)`; `isWritable`, `isWritableParts` and `isWritableString`; an EUI of another width refused at the `writeRefusal`'s `unwritable`, `EUI_WIDTH`, by default an `InternetTextError` | a format's `write(octets)`, of `bytes`, a `bytearray` or a `memoryview` of one-octet items in one run, `write_int(bits)`, which `write_value` is, and `write_str(text)`; `is_writable` of each; an EUI of another width refused at the `WriteRefusal`'s `unwritable`, `EUI_WIDTH`, by default an `InternetTextError`; a view of wider items, or of no one run, is a `TypeError`, as a read's is | a format's `Append(dst, octets)`, `AppendUint64(dst, eui)`, and `AppendString(dst, text)`; `Writable`, `WritableUint64` and `WritableString`; an EUI of another width refused at the `WriteRefusal`'s `Unwritable`, `EUI_WIDTH`, by default a `*TextError` | a format's `write(sink, octets)`, `write_parts(sink, eui)`, of the `u64`, and `write_str(sink, text)`; `is_writable`, `is_writable_parts` and `is_writable_str`; an EUI of another width refused as `EuiError::Unwritable`, `UnwritableReason::EuiWidth` |
| A refusal of a text: its reason, its index | `MacAddressSyntaxException`: `reason()`, `index()` | `MacAddressSyntaxError`: `reason`, `index` | `EuiSyntaxError`: `reason`, `index` | `*EUISyntaxError`: `Reason`, `Index` | `EuiError::Syntax`: `reason`, `index` |

## Host names and hosts: `host-name`, `host`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A host name | `HostName` | `HostName`: its lower-case text | `HostName`, a class that does not change | `HostName`, a struct whose fields are not exported | `HostName`, a struct whose fields are private |
| Read a host name, raising a refusal | `HostNameFormat`'s `readHostName(text)`; `readValue(text, value)` and `readString(text)` beside it | `HostNameFormat`'s `read(text)`; `readValue(text, value)` and `readString(text)` beside it | `HostNameFormat`'s `read(text)`; `read_value(text, value)` and `read_str(text)` beside it | `HostNameFormat`'s `Parse(text)`, of `StandardHostName`, and an `error`; `ParseString(text)` and `ParseHostNameValue(format, text, value)` beside it | `HostNameFormat`'s `read(text)`, of `HostNameFormat::STANDARD`, a `Result`; `read_value(text, value)` and `read_str(text)` beside it; `FromStr`, which reads as `STANDARD` does |
| Read a text, answering nothing where it refuses | `tryReadHostName`, `tryReadValue`, `tryReadString`, each an `Optional` | `tryRead`, `tryReadValue`, `tryReadString`, each `undefined` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses | `TryParse`, `TryParseString`, `TryParseHostNameValue`, each with `false` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses |
| Whether a text is one | a format's `isValid(text)` | a format's `isValid(text)` | a format's `is_valid(text)` | a format's `Valid(text)` | a format's `is_valid(text)` |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Read octets | each read with `(byte[], from, to)` |  | each read of its UTF-8 as `bytes`, a `bytearray` or a `memoryview`; an index counts octets | `ParseBytes(octets, from, to)` and the like of each read | each read, of octets |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `HostNameFormat.builder()`: `refuseIdn`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none | `hostNameFormat({ refuseIdn?, readRefusal?, writeRefusal? })`; `STANDARD_HOST_NAME_FORMAT`, of none | `HostNameFormat(refuse_idn=..., read_refusal=..., write_refusal=...)`; `STANDARD`, of none | `NewHostNameFormat(HostNameOptions{RefuseIDN: true})`, and an `error`: `RefuseIDN`, a `bool`, `ReadRefusal`, `WriteRefusal`; `StandardHostName`, of none | `HostNameFormat::builder()`: `refuse_idn`, then `build()`; `STANDARD`, of none |
| Judge a name by the options | none: a format's `isWritable(name)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(name)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(name)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(name)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(name)` answers whether its write, which the options judge, succeeds |
| Its text with U-labels, with A-labels | `unicode()`, `ascii()` | the value itself, `hostNameAscii(name)` | `name.unicode`, which `str(name)` is, and `name.ascii` | `name.Unicode()`, which `String()` is, and `name.ASCII()` | `name.unicode()`, which `Display` writes, and `name.ascii()` |
| Whether a label of the name is internationalized, written as an A-label or a U-label | `isIdn()` | `isIdnHostName(name)` | | | `name.is_internationalized()` |
| A host, a name or an address | `Host`: `HostName` or `Host.Address` | `Host`: `HostName`, `Ipv4Address` or `Ipv6Address` | `Host`: `HostName \| IPv4Address \| IPv6Address`, the union | `Host`, a struct: `host.Name()`, `host.Addr()`, each with whether it is one; `HostOfName(name)`, `HostOfAddr(address)`, each with an `error` | `Host`, an enum: `Name(HostName)`, `Ipv4(Ipv4Addr)`, `Ipv6(Ipv6Addr)` |
| Read a host: raising, answering nothing, whether | `HostFormat`'s `readHost`, `tryReadHost`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them; `HostFormat.builder()`, of `readRefusal` and `writeRefusal`, and `STANDARD` | `HostFormat`'s `read`, `tryRead`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them; `hostFormat({ readRefusal?, writeRefusal? })`, and `STANDARD_HOST_FORMAT` | `HostFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them; `HostFormat(read_refusal=..., write_refusal=...)`, and `STANDARD` | `HostFormat`'s `Parse`, `TryParse`, `Valid`, with `ParseString` and `ParseHostValue` and their `TryParse` beside them; `NewHostFormat(HostOptions{...})`, of `ReadRefusal` and `WriteRefusal`, and `StandardHost` | `HostFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them; `HostFormat::STANDARD`, of no option, and no builder; `FromStr` |
| Read a range of a larger text as a host, and why and where one is refused, without raising | each read of `HostFormat` with `(text, from, to)` or `(byte[], from, to)`; a refusal through the format's `ReadRefusal`, as of a host name | each read of `HostFormat` with `(text, from, to)`; a refusal through the format's `readRefusal`, as of a host name | `pos` and `endpos` of each read of `HostFormat`, of a `str` or of octets; a refusal through the format's `read_refusal`, as of a host name | each read of `HostFormat` in its `Range` form, `(text, from, to)`, or its `Bytes` form, of octets; a refusal through the format's `ReadRefusal`, as of a host name | a slice of the text or of its bytes; the `Err` of every read |
| Write a host | `HostFormat`'s `write(sink, host)`, `write(sink, Host.Address)`, `write(sink, int)` of IPv4, `write(sink, long, long)` of IPv6, and `write(sink, String)`, of the text as given; `isWritable` of each; `text()`, the value's own text, which takes no option | `HostFormat`'s `write(host)`, `writeIpv4(bits)`, `writeIpv6(bits)`, and `writeString(text)`; `isWritable`, `isWritableIpv4`, `isWritableIpv6` and `isWritableString` | `HostFormat`'s `write(host)`, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `HostFormat`'s `Append(dst, host)`, `AppendIPv4Bits(dst, bits)`, `AppendIPv6Bits(dst, high, low)`, and `AppendString(dst, text)`, of the text as given; `Writable`, `WritableIPv4Bits`, `WritableIPv6Bits` and `WritableString`; `host.String()`, the value's own text | `HostFormat`'s `write(sink, host)`, `write_parts(sink, parts)`, of `HostParts`, and `write_str(sink, text)`, of the text as given; `is_writable`, `is_writable_parts` and `is_writable_str`; `Display`, the value's own text |
| Write a host name under the options, refused as its text's read is | `HostNameFormat`'s `write(sink, name)`, which appends `unicode()`, and `write(sink, String)`, of the text as given; `isWritable` of each | `HostNameFormat`'s `write(name)`, which answers the name, and `writeString(text)`, of the text as given; `isWritable` and `isWritableString` | `HostNameFormat`'s `write(name)`, which answers `name.unicode`, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `HostNameFormat`'s `Append(dst, name)`, which appends `name.Unicode()`, and `AppendString(dst, text)`, of the text as given; `Writable` and `WritableString` | `HostNameFormat`'s `write(sink, name)`, which appends `name.unicode()`, and `write_str(sink, text)`, of the text as given; `is_writable` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: of a name `syntax` alone, handed a `String` written as given or the text a name's write would have appended, and the index into it; of a host `syntax` and `unwritable`, `SCOPED_ADDRESS`; by default the read's exceptions, and an `InternetTextException` | the format's `writeRefusal`: of a name `syntax` alone, handed a text written as given or a name's canonical text, and the index into it; of a host `syntax` of a text written as given, and no `unwritable`; by default the read's errors | the format's `WriteRefusal`: of a name `syntax` alone, handed a text written as given or a name's U-labels, which its write would have made, and the index into it; of a host `syntax` of a text written as given, and `unwritable`, `SCOPED_ADDRESS`; by default the read's exceptions, and an `InternetTextError` | the format's `WriteRefusal`: of a name `Syntax` alone, handed a text written as given or a name's U-labels, which its write would have appended, and the index into it; of a host `Syntax` of a text written as given, and no `Unwritable`; by default the read's errors | the `Err`: of a name `HostNameParserError::Syntax`, with the index into a text written as given or into the name's U-labels, which its write would have appended; of a host `HostError::Syntax` of a text written as given or of a name's parts; no host value is unwritable |
| A refusal of a text: its reason, its index | `HostSyntaxException`: `reason()`, `index()` | `HostSyntaxError`: `reason`, `index` | `HostSyntaxError`: `reason`, `index` | `*HostSyntaxError`: `Reason`, `Index` | `HostNameParserError::Syntax` of a host name, `HostError::Syntax` of a host: `reason`, `index` |
| The reason of `refuse_idn` | `HostSyntaxException.Reason.INTERNATIONALIZED_LABEL` | `'INTERNATIONALIZED_LABEL'`, of `HostSyntaxReason` | `'INTERNATIONALIZED_LABEL'`, of `HostReason` | `ReasonInternationalizedLabel` | `HostNameReason::InternationalizedLabel`, and of a host `HostReason::InternationalizedLabel`, which `HostFormat` never gives |
| A refusal by an option | none: a name has no constraint, and `HostNameConstraintException`, its `Constraint` and the `constraint` of `ReadRefusal` and `WriteRefusal` are removed | none: a name has no constraint, and `HostNameConstraintError`, `HostNameConstraint` and the `constraint` of `HostNameReadRefusal` and `HostNameWriteRefusal` are removed | none: a name has no constraint, and `HostNameConstraintError` and the `constraint` of `ReadRefusal` and `WriteRefusal` are removed | none: a name has no constraint, and `HostNameConstraintError`, `ConstraintAllowIDN` and the `Constraint` of `HostNameReadRefusal` and `HostNameWriteRefusal` are removed | none: a name has no constraint, and `HostNameParserError::Constraint` is removed |
| Every refusal of a parse | `HostParserException`, sealed and abstract, an `IllegalArgumentException`: a `HostSyntaxException`, and no other; a `switch` over it needs no default | `HostParserError`, the type `HostSyntaxError`, and `isHostParserError(e)`, a guard that stands for catching the base; a later minor version may add a kind, so a caller keeps a default arm | `HostParserError`, a `ValueError`: a `HostSyntaxError`, and no other | `HostParserError`, an interface that `*HostSyntaxError` alone implements, the target of `errors.As`; a type switch over it has a `default` | `HostNameParserError`, the enum of `Syntax` alone, `#[non_exhaustive]`, so a `match` on it has an arm for the rest; `HostError`, of a host, has `Syntax` alone |

## Punycode and IDNA2008 over one label: `punycode`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| Read Punycode, answering nothing where it refuses | `Idna.decodePunycode(text)`, an `Optional` | `decodePunycode(text)` | `try_decode_punycode(text)` | | `.ok()` of the `Result`, the language's |
| Read Punycode, raising a refusal | `Idna.readPunycode(text)` | `parsePunycode(text)` | `decode_punycode(text)` | `DecodePunycode(text)`, and an `error` | `decode_punycode(text)`, a `Result<String, PunycodeError>` |
| Why and where a text is no Punycode, without raising | | `punycodeRefusal(text)` | | the `error` of every read | the `Err` of every read |
| A refusal of a text: its reason, its index | `PunycodeSyntaxException`: `reason()`, `index()` | `PunycodeSyntaxError`: `reason`, `index` | `PunycodeSyntaxError`: `reason`, `index` | `*PunycodeSyntaxError`: `Reason`, `Index` | `PunycodeError::Syntax`: `reason`, `index` |
| A text past the limit, read or written: which, its figure, and where | `PunycodeLimitException`: `limit()`, `TOO_LONG`, of `PunycodeLimitException.Limit`; `bound()`, a `long`, 256; `index()`, 0 of a text read and -1 of a text written; `Idna.decodePunycode` and `Idna.encodePunycode` answer an empty `Optional` past it | `PunycodeLimitError`, a `RangeError`: `limit`, `'TOO_LONG'`; `bound`, a `number`, 256; `index?`, 0 of a text read and absent of a text written; in the data, `PunycodeLimitRefusal`; `decodePunycode` and `encodePunycode` answer `undefined` past it | `PunycodeLimitError`: `limit`, `TOO_LONG`, whose type is `PunycodeLimit`; `bound`, an `int`; `index`, an `int`, or `None` of a text written | `*PunycodeLimitError`: `Limit`, `LimitTooLong`, whose text is `TOO_LONG`; `Bound`, an `int64`; `Index`, -1 of a text written | `PunycodeError::Limit`: `limit`, `PunycodeLimit::TooLong`; `bound`, an `i64`; `index`, an `Option<usize>`, `None` of a text written |
| Every refusal of a read or a write | `PunycodeParserException`, sealed and abstract, an `IllegalArgumentException`: a `PunycodeSyntaxException` or a `PunycodeLimitException`, and no other; a write's refusal of a lone surrogate is an `InternetTextException`, which is neither | `PunycodeParserError`, the type `PunycodeSyntaxError \| PunycodeLimitError`, with the guard `isPunycodeParserError(e)`; `instanceof` narrows over it, and a caller keeps a default arm; a write's refusal of a lone surrogate is an `InternetTextError`, which is neither | `PunycodeError`, a `ValueError`: a `PunycodeSyntaxError` or a `PunycodeLimitError`, and no other; a write's refusal of a lone surrogate is an `InternetTextError`, which is neither | `PunycodeError`, an interface that `*PunycodeSyntaxError` and `*PunycodeLimitError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `PunycodeError`, the enum of `Syntax` and `Limit`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Write a text as Punycode, answering nothing where it refuses | `Idna.encodePunycode(text)`, an `Optional` | `encodePunycode(text)` |  |  | `.ok()` of the `Result`, the language's |
| Write a text as Punycode, raising a refusal | `Idna.writePunycode(text)`: a `PunycodeLimitException` past the limit, and an `InternetTextException` of `CODE_POINT` for a text holding a lone surrogate | `writePunycode(text)`: a `PunycodeLimitError` past the limit, and an `InternetTextError` of `'CODE_POINT'` for a text holding a lone surrogate | `encode_punycode(text)`: a `PunycodeLimitError` past the limit, and an `InternetTextError` of `CODE_POINT` for a text holding a lone surrogate | `EncodePunycode(text)`, and an `error` | `encode_punycode(text)`, a `Result` |
| RFC 5892's derived property of a code point | `Idna.property(codePoint)` | `idnaProperty(codePoint)` | `idna_property(character)`, its name | `IDNAPropertyOf(r)` | `idna_property(character)`, an `IdnaProperty` |
| The first character a label may not hold | `Idna.characterViolation(label)`, an `Optional<Idna.Violation>`: `rule()`, `index()`, `message()` | `idnaCharacterViolation(label)`, an `IdnaCharacterViolation` or `undefined`: `rule`, `index`, `message` | `idna_character_violation(label)`, the character's index, an `int`, or `None` | `IDNACharacterViolation(label)`, the character's index in bytes, and whether there is one | `idna_character_violation(label)`, an `Option` of its place in bytes |
| Whether RFC 5893's rule applies, and what it refuses | `Idna.hasRightToLeft`, `Idna.bidiViolation`, an `Optional<Idna.Violation>` of rule `BIDI_RULE_1` to `BIDI_RULE_6` | `idnaHasRightToLeft`, `idnaBidiViolation`, an `IdnaViolation` of rule `'BIDI_RULE_1'` to `'BIDI_RULE_6'`, or `undefined` | `idna_has_right_to_left(label)`, `idna_bidi_violation(label)`, the condition's number, 1 to 6, or `None` | `IDNAHasRightToLeft(label)`, `IDNABidiViolation(label)`, the condition's number, 1 to 6, and whether there is one | `idna_has_right_to_left(label)`, `idna_bidi_violation(label)`, an `Option<IdnaBidiRule>` |
| The Unicode version a host name is judged by | | `idnaUnicodeVersion()` | `unicodedata.unidata_version`, the standard library's | `unicode.Version`, the standard library's | `idna_unicode_version()` |

Punycode read, and Punycode written, has 256 code points at most, and no option changes it. A longer
text is refused before it is read, and a text whose Punycode would be longer is not written. In the
suite the refusal is the reason `TOO_LONG`: of a read, a reason of the format, and of a write, a
writer's reason (`conformance/cases/README.md`, The writer's reasons). In a port it is a limit, a
kind of refusal of its own beside syntax and a constraint (ltr8-io-standards `docs/limits.md`),
whose limit a reader compares with the case's reason: every port refuses a read with its limit
error, with the figure, 256, so `TOO_LONG` is no reason of its syntax error. Every port refuses a
write with the same limit error, with no index. The Java's and the TypeScript's forms that answer
nothing where they refuse, `Idna.decodePunycode` and `Idna.encodePunycode`, and `decodePunycode`
and `encodePunycode`, answer an empty `Optional` and `undefined`, and give no reason.

A text holding a lone surrogate is refused written too, with the writer's reason `CODE_POINT`, since
every read refuses the code point its Punycode decodes to; this is the manager's reading, on which
the owner has not ruled. A write refuses in the manager's order: a text of more than 256 code points
for `TOO_LONG`, then a lone surrogate for `CODE_POINT`, before any of it is encoded, then a
Punycode of more than 256 code points for `TOO_LONG`. On its `main`, not released, the Java's
`Idna.writePunycode` refuses it with an `InternetTextException`, and the TypeScript's
`writePunycode` and the Python's `encode_punycode` with an `InternetTextError`, each of the reason
`CODE_POINT`. The Go's and the Rust's strings cannot hold one.

## References and mailboxes: `uri-reference`, `iri-reference`, `mailbox`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A reference | `Iri` | `Iri`, and `Uri`: the text as written | `Iri`, a class that does not change | `IRI`, a struct whose fields are not exported | `Iri`, a struct that holds the text and where its parts stand |
| Read a text, raising a refusal | `IriFormat`'s `readIri(text)`, of `IriFormat.builder().grammar(Iri.Grammar.URI).build()` for a URI and `IriFormat.STANDARD` for an IRI; `readValue(text, value)` and `readString(text)` beside it | `IriFormat`'s `read(text)`, of `STANDARD_URI_FORMAT` or `iriFormat({ grammar: 'URI' })` for a URI and `STANDARD_IRI_FORMAT` for an IRI; `readValue(text, value)` and `readString(text)` beside it | `IriFormat`'s `read(text)`, of `IriFormat(grammar="uri")` for a URI and `IriFormat.STANDARD` for an IRI; `read_value(text, value)` and `read_str(text)` beside it | `IRIFormat`'s `Parse(text)`, of `StandardURI` or `NewIRIFormat(IRIOptions{Grammar: GrammarURI})` for a URI and `StandardIRI` for an IRI, and an `error`; `ParseString(text)` and `ParseIRIValue(format, text, value)` beside it | `IriFormat`'s `read(text)`, of `IriFormat::new(IriGrammar::Uri)` for a URI and `IriFormat::STANDARD` for an IRI, a `Result`; `read_value(text, value)` and `read_str(text)` beside it |
| Read a text, answering nothing where it refuses | `tryReadIri`, `tryReadValue`, `tryReadString`, each an `Optional` | `tryRead`, `tryReadValue`, `tryReadString`, each `undefined` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses | `TryParse`, `TryParseString`, `TryParseIRIValue`, each with `false` where it refuses | `try_read`, `try_read_value`, `try_read_str`, each `None` where it refuses |
| Whether a text is one | a format's `isValid(text)` | a format's `isValid(text)` | a format's `is_valid(text)` | a format's `Valid(text)` | a format's `is_valid(text)` |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Read octets | each read with `(byte[], from, to)` |  | each read of its UTF-8 as `bytes`, a `bytearray` or a `memoryview`; an index counts octets | `ParseBytes(octets, from, to)` and the like of each read | the same reads, of octets |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `IriFormat.builder()`: `grammar`, `minLength`, `maxLength`, `schemes`, `refuseRelative`, `refuseFragment`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none, the IRI grammar; a format's `maxLengthCeiling()`, a `long`, 65,536, the greatest `maxLength` the builder takes | `iriFormat({ grammar?, minLength?, maxLength?, schemes?, refuseRelative?, refuseFragment?, readRefusal?, writeRefusal? })`; `STANDARD_IRI_FORMAT`, of none, the IRI grammar, and `STANDARD_URI_FORMAT`; `iriOptionViolations(options)` | `IriFormat(grammar=..., min_length=..., max_length=..., schemes=..., refuse_relative=..., refuse_fragment=..., read_refusal=..., write_refusal=...)`, each by keyword; `STANDARD`, of none, the IRI grammar | `NewIRIFormat(IRIOptions{Schemes: ...})`, and an `error`: `Grammar`, `MinLength`, `MaxLength`, `Schemes`, `RefuseRelative`, `RefuseFragment`, `ReadRefusal`, `WriteRefusal`; `StandardIRI`, of none, the IRI grammar, and `StandardURI` | `IriFormat::builder()`: `grammar`, `min_length`, `max_length`, `schemes`, `refuse_relative`, `refuse_fragment`, then `build()`, a `Result`; `STANDARD`, of none, the IRI grammar, and `IriFormat::new(grammar)` |
| Judge a reference by the options | none: a format's `isWritable(reference)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(reference)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(reference)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(reference)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(reference)` answers whether its write, which the options judge, succeeds |
| Its components; whether it has no scheme | `scheme()`, `authority()`, `path()`, `query()`, `fragment()`; `isRelative()` | `iriComponents(iri)`; `isRelativeIri(iri)` | `iri.scheme`, `iri.userinfo`, `iri.host`, `iri.host_kind`, `iri.port`, `iri.path`, `iri.query`, `iri.fragment`, each a `str` or `None` but the kind; `iri.is_relative` | `iri.Scheme()`, `iri.Query()` and the rest, each with whether it is present, `iri.Path()`; `iri.IsRelative()` | `iri.scheme()` and the rest, each an `Option<&str>`, `iri.path()`; `iri.is_relative()` |
| Write a reference under the options, refused as its text's read is | `IriFormat`'s `write(sink, reference)`, which appends `text()`, and `write(sink, String)`, of the text as given; `isWritable` of each | `IriFormat`'s `write(reference)`, which answers its text, and `writeString(text)`, of the text as given; `isWritable` and `isWritableString` | `IriFormat`'s `write(reference)`, which answers its text, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `IRIFormat`'s `Append(dst, reference)`, which appends its text, and `AppendString(dst, text)`, of the text as given; `Writable` and `WritableString` | `IriFormat`'s `write(sink, reference)`, which appends its text, and `write_str(sink, text)`, of the text as given; `is_writable` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax`; `length`, handed the text's length in code points; and `constraint`; by default the read's exceptions | the format's `writeRefusal`: `syntax`; `length`, handed the text's length in code points; and `constraint`; by default the read's errors | the format's `WriteRefusal`: `syntax`; `length`, handed the text's length in code points; and `constraint`, handed the index past the scheme; by default the read's exceptions | the format's `WriteRefusal`: `Syntax`; `Length`, handed the text's length in code points and the bound; and `Constraint`, handed where the scheme ends; by default the read's errors | the `Err`: `IriParserError::Syntax`, `Length` and `Constraint`, as the read gives them |
| A reference as the host's URI type | `toJavaUri()`, which refuses with `JavaUriConversionException`, an `IllegalArgumentException` directly, outside every base; and `fromJavaUri(uri, format)`, which refuses as the format refuses the `URI`'s text | | | | |
| A refusal of a text: its reason, its index | `IriSyntaxException`: `reason()`, `index()` | `IriSyntaxError`: `reason`, `index` | `IriSyntaxError`: `reason`, `index` | `*IRISyntaxError`: `Reason`, `Index` | `IriParserError::Syntax`: `reason`, `index` |
| The reasons of `refuse_relative` and `refuse_fragment` | `IriSyntaxException.Reason.MISSING_SCHEME` and `FRAGMENT` | `'MISSING_SCHEME'` and `'FRAGMENT'`, of `IriSyntaxReason` | `'MISSING_SCHEME'` and `'FRAGMENT'`, of `IriReason` | `ReasonMissingScheme` and `ReasonFragment` | `IriReason::MissingScheme` and `IriReason::Fragment` |
| A refusal by an option | `IriConstraintException`: `constraint()`, `bound()`, the figure a length was held to, and `count()`, the text's length in code points, each a `long`, -1 for every other constraint | `IriConstraintError`: `constraint`; `error.bound?`, a `number`: the figure a length was held to, and `error.count?`, a `number`: the text's length in code points, each absent for every other constraint | `IriConstraintError`: `constraint`, `bound`, the figure a length was held to, and `count`, the text's length in code points, each an `int`, and `None` for every other constraint | `*IRIConstraintError`: `Constraint`, `Count`, the text's length in code points, and `Bound`, the figure a length was held to, each an `int64`, -1 for every other constraint | `IriParserError::Length`: `constraint`, `count`, the text's length in code points, and `bound`, the figure a length was held to, each a `u64`; `IriParserError::Constraint`: `constraint` and `scheme_end`, of `schemes` alone |
| Every refusal of a parse | `IriReferenceParserException`, sealed and abstract, an `IllegalArgumentException`: an `IriSyntaxException` or an `IriConstraintException`, and no other; a `switch` over it needs no default | `IriReferenceParserError`, the type `IriSyntaxError \| IriConstraintError`, and `isIriReferenceParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `IriParserError`, a `ValueError`: an `IriSyntaxError` or an `IriConstraintError`, and no other | `IRIParserError`, an interface that `*IRISyntaxError` and `*IRIConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `IriParserError`, the enum of `Syntax`, `Length` and `Constraint`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| A mailbox; its local part, its domain | `Mailbox`: `localPart()`, `domain()` | `Mailbox`: `mailboxLocalPart(m)`, `mailboxDomain(m)` | `Mailbox`: `mailbox.local_part`, `mailbox.domain` | `Mailbox`: `mailbox.LocalPart()`, `mailbox.Domain()` | `Mailbox`: `mailbox.local_part()`, `mailbox.domain()` |
| Read a mailbox: raising, answering nothing, whether | `MailboxFormat`'s `readMailbox`, `tryReadMailbox`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them | `MailboxFormat`'s `read`, `tryRead`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them | `MailboxFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them | `MailboxFormat`'s `Parse`, `TryParse`, `Valid`, with `ParseString` and `ParseMailboxValue` and their `TryParse` beside them | `MailboxFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Read octets | each read with `(byte[], from, to)` |  | each read of its UTF-8 as `bytes`, a `bytearray` or a `memoryview`; an index counts octets | `ParseBytes(octets, from, to)` and the like of each read | each read, of octets |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `MailboxFormat.builder()`: `allowDotAtomDomain`, `allowInternationalized`, and with the first `minLength`, `maxLength`; `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none; a format's `maxLengthCeiling()`, a `long`, 8,192, the greatest `maxLength` the builder takes | `mailboxFormat({ allowDotAtomDomain?, allowInternationalized?, minLength?, maxLength?, readRefusal?, writeRefusal? })`, the lengths with the first alone; `STANDARD_MAILBOX_FORMAT`, of none | `MailboxFormat(allow_dot_atom_domain=..., allow_internationalized=..., min_length=..., max_length=..., read_refusal=..., write_refusal=...)`, the lengths with the first alone; `STANDARD`, of none | `NewMailboxFormat(MailboxOptions{...})`, and an `error`: `AllowDotAtomDomain`, `AllowInternationalized`, and with the first `MinLength`, `MaxLength`; `ReadRefusal`, `WriteRefusal`; `StandardMailbox`, of none | `MailboxFormat::builder()`: `allow_dot_atom_domain`, `allow_internationalized`, `min_length`, `max_length`, then `build()`, a `Result`; `STANDARD`, of none |
| Judge a mailbox by the options | none: a format's `isWritable(mailbox)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(mailbox)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(mailbox)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(mailbox)` answers whether its write, which judges the mailbox's text as its read would, succeeds | none: a format's `is_writable(mailbox)` answers whether its write, which the options judge, succeeds |
| Options no mailbox parser has | `IllegalArgumentException` from `build()` | `RangeError` | `ValueError` | an `*OptionError` of `NewMailboxFormat` | `BuildError` from `build()` |
| Write a mailbox under the options, refused as its text's read is | `MailboxFormat`'s `write(sink, mailbox)`, which appends its text, `toString()`, and `write(sink, String)`, of the text as given; `isWritable` of each | `MailboxFormat`'s `write(mailbox)`, which answers its text, and `writeString(text)`, of the text as given; `isWritable` and `isWritableString` | `MailboxFormat`'s `write(mailbox)`, which answers its text, `str(mailbox)`, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `MailboxFormat`'s `Append(dst, mailbox)`, which appends its text, and `AppendString(dst, text)`, of the text as given; `Writable` and `WritableString` | `MailboxFormat`'s `write(sink, mailbox)`, which appends its text, and `write_str(sink, text)`, of the text as given; `is_writable` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax`; and `length`, handed the text's length in code points; by default the read's exceptions | the format's `writeRefusal`: `syntax`; and `length`, handed the text's length in code points; by default the read's errors | the format's `WriteRefusal`: `syntax`; and `length`, handed the text's length in code points; by default the read's exceptions | the format's `WriteRefusal`: `Syntax`; and `Length`, handed the text's length in code points and the bound; by default the read's errors | the `Err`: `MailboxParserError::Syntax` and `Length`, as the read gives them |
| A refusal of a text: its reason, its index | `MailboxSyntaxException`: `reason()`, `index()` | `MailboxSyntaxError`: `reason`, `index` | `MailboxSyntaxError`: `reason`, `index` | `*MailboxSyntaxError`: `Reason`, `Index` | `MailboxParserError::Syntax`: `reason`, `index` |
| A refusal by an option, its length's alone | `MailboxConstraintException`: `constraint()`, `MIN_LENGTH`, `MAX_LENGTH`, `bound()`, the figure the length was held to, and `count()`, the text's length in code points, each a `long` | `MailboxConstraintError`: `constraint`, the same, as strings; `error.bound?`, a `number`: the figure a length was held to, and `error.count?`, a `number`: the text's length in code points, each absent for every other constraint | `MailboxConstraintError`: `constraint`, `bound`, the figure a length was held to, and `count`, the text's length in code points, each an `int` | `*MailboxConstraintError`: `Constraint`, `Count`, the text's length in code points, and `Bound`, the figure the length was held to, each an `int64` | `MailboxParserError::Length`: `constraint`, `count`, the text's length in code points, and `bound`, the figure the length was held to, each a `u64` |
| Every refusal of a parse | `MailboxParserException`, sealed and abstract, an `IllegalArgumentException`: a `MailboxSyntaxException` or a `MailboxConstraintException`, and no other; a `switch` over it needs no default | `MailboxParserError`, the type `MailboxSyntaxError \| MailboxConstraintError`, and `isMailboxParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `MailboxParserError`, a `ValueError`: a `MailboxSyntaxError` or a `MailboxConstraintError`, and no other | `MailboxParserError`, an interface that `*MailboxSyntaxError` and `*MailboxConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `MailboxParserError`, the enum of `Syntax` and `Length`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |

## URI Templates: `uri-template`, `uri-template-expansion`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A URI Template | `UriTemplate`: equal by its text | `UriTemplate`: frozen plain data, `{ text, level, variables }` | `UriTemplate`, a class that does not change | `URITemplate`, a struct whose fields are not exported | `UriTemplate`, a struct whose fields are private |
| Read a template: raising, answering nothing, whether | `UriTemplateFormat`'s `readUriTemplate`, `tryReadUriTemplate`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them; it reads no octets | `UriTemplateFormat`'s `read`, `tryRead`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them | `UriTemplateFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them; it reads no octets | `URITemplateFormat`'s `Parse`, `TryParse`, `Valid`, with `ParseString` and `ParseURITemplateValue` and their `TryParse` beside them; it reads no octets | `UriTemplateFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason and the index, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason and the index, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason and the index, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason and the index, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `UriTemplateFormat.builder()`: `minLength`, `maxLength`, `maxLevel`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none; a format's `maxLengthCeiling()`, a `long`, 65,536, the greatest `maxLength` the builder takes | `uriTemplateFormat({ minLength?, maxLength?, maxLevel?, readRefusal?, writeRefusal? })`, a `UriTemplateFormat`; `STANDARD_URI_TEMPLATE_FORMAT`, of none | `UriTemplateFormat(min_length=..., max_length=..., max_level=..., read_refusal=..., write_refusal=...)`; `STANDARD`, of none | `NewURITemplateFormat(URITemplateOptions{MaxLevel: new(2)})`, and an `error`: `MinLength`, `MaxLength`, `MaxLevel`, `ReadRefusal`, `WriteRefusal`; `StandardURITemplate`, of none | `UriTemplateFormat::builder()`: `min_length`, `max_length`, `max_level`, then `build()`, a `Result`; `STANDARD`, of none |
| What is wrong with the options | `build()` raises at the first | `uriTemplateOptionViolations(options)`; the factory throws a `RangeError` at the first | the `ValueError` raised | an `*OptionError` of `NewURITemplateFormat` | the `BuildError` of `build()` |
| Judge a template by the options | none: a format's `isWritable(template)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(template)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(template)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(template)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(template)` answers whether its write, which the options judge, succeeds |
| Its level; its variables' names in order of first use | `level()`; `variables()` | `level`; `variables` | `template.level`; `template.variables`, a tuple | `template.Level()`; `template.Variables()`, a new `[]string` | `template.level()`; `template.variables()`, an iterator of `&str`, which knows its length |
| A variable's value: a string, a list, a map in its order | `UriTemplate.Value.of(String)`, `of(List<String>)`, `of(SequencedMap<String, String>)` | `UriTemplateValue`: a `string`, a `readonly string[]`, a `ReadonlyMap<string, string \| undefined>`; the variables, `UriTemplateVariables`: a `Map`, an object's own properties, or `(name) => value` | a `str`; a `list` or a `tuple` of `str`; a `Mapping` of `str` in its order | `Value`, of `StringValue(s)`, `ListValue(s...)`, `PairsValue(pairs...)`: a Go `map` has no order | `Value`, an enum of owned values: `String(String)`, `List(Vec<String>)`, `Map(Vec<(String, String)>)` |
| Expand a template | `expand(Function<String, Value>)`, `expand(Map<String, Value>)`, a `String`; `expand(variables, StringBuilder)` appends | `expandUriTemplate(template, variables)`, a `string` | `template.expand(variables)`, of a `Mapping` or of a function of a name | `template.Expand(func(name string) (Value, bool))`, and an `error`; `ExpandMap(map[string]Value)` | `template.expand(variables)`, of a function of a name to an `Option<Value>`, a `Result` |
| Expand a template and read it as a reference | `expand(variables, IriFormat)`, an `Iri` | `expandUriTemplate(template, variables, format)`, of an `IriFormat`, the format's value |  |  |  |
| Write a template under the options, refused as its text's read is | `UriTemplateFormat`'s `write(sink, template)`, which appends `text()`, and `write(sink, String)`, of the text as given; `isWritable` of each | `UriTemplateFormat`'s `write(template)`, which answers its text, and `writeString(text)`, of the text as given; `isWritable` and `isWritableString` | `UriTemplateFormat`'s `write(template)`, which answers its text, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `URITemplateFormat`'s `Append(dst, template)`, which appends its text, and `AppendString(dst, text)`, of the text as given; `Writable` and `WritableString` | `UriTemplateFormat`'s `write(sink, template)`, which appends its text, and `write_str(sink, text)`, of the text as given; `is_writable` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax`; `length`, handed the text's length in code points; and `bound`, of the level; by default the read's exceptions | the format's `writeRefusal`: `syntax`; `length`, handed the text's length in code points; and `bound`, of the level; by default the read's errors | the format's `WriteRefusal`: `syntax`; `length`, handed the text's length in code points; and `bound`, of the level; by default the read's exceptions | the format's `WriteRefusal`: `Syntax`; `Length`, handed the text's length in code points and the bound; and `Bound`, of the level; by default the read's errors | the `Err`: `UriTemplateParserError::Syntax`, `Length` and `Bound`, of the level, as the read gives them |
| A refusal of a text: its reason, its index | `UriTemplateSyntaxException`: `reason()`, `index()` | `UriTemplateSyntaxError`: `reason`, `index` | `UriTemplateSyntaxError`: `reason`, `index` | `*URITemplateSyntaxError`: `Reason`, `Index` | `UriTemplateParserError::Syntax`: `reason`, `index` |
| A refusal by an option | `UriTemplateConstraintException`: `constraint()`, `bound()`, the figure the length was held to, or of `MAX_LEVEL` the format's `maxLevel`, and `count()`, the text's length in code points, -1 of `MAX_LEVEL`, each a `long` | `UriTemplateConstraintError`: `constraint`, `MIN_LENGTH`, `MAX_LENGTH`, `MAX_LEVEL`; `error.bound?`, a `number`: the figure a length was held to, or of `MAX_LEVEL` the format's `maxLevel`; and `error.count?`, a `number`: the text's length in code points, absent of `MAX_LEVEL` | `UriTemplateConstraintError`: `constraint`, `bound`, the figure a length was held to, or of `MAX_LEVEL` the format's `max_level`, and `count`, the text's length in code points, `None` of `MAX_LEVEL`, each an `int` | `*URITemplateConstraintError`: `Constraint`, `Count`, the text's length in code points, -1 of `MAX_LEVEL`, and `Bound`, the figure the length was held to, or of `MAX_LEVEL` the format's `MaxLevel`, each an `int64` | `UriTemplateParserError::Length`: `constraint`, `count`, the text's length in code points, and `bound`, the figure the length was held to, each a `u64`; `UriTemplateParserError::Bound`: `constraint` and `bound`, of the level |
| Every refusal of a parse | `UriTemplateParserException`, sealed and abstract, an `IllegalArgumentException`: a `UriTemplateSyntaxException` or a `UriTemplateConstraintException`, and no other; a `switch` over it needs no default | `UriTemplateParserError`, the type `UriTemplateSyntaxError \| UriTemplateConstraintError`, and `isUriTemplateParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `UriTemplateParserError`, a `ValueError`: a `UriTemplateSyntaxError` or a `UriTemplateConstraintError`, and no other; an expansion's error is none of them | `URITemplateParserError`, an interface that `*URITemplateSyntaxError` and `*URITemplateConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `UriTemplateParserError`, the enum of `Syntax`, `Length` and `Bound`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| A refusal of an expansion: its reason, the variable's index in the template | `UriTemplateExpansionException`: `reason()`, `index()`; it extends `IllegalArgumentException` directly, outside the base | `UriTemplateExpansionError`, a `RangeError`: `reason`, `index`, and no `variable`; it stays outside every union | `UriTemplateExpansionError`: `reason`, `index`, and no `variable`: the index is where the variable's name stands in the template, in code points | `*ExpansionError`: `Reason`, `Index`, and no `Variable`: the index is where the variable's name stands, in bytes | `ExpansionError::Refused`: `reason`, `index`, and no `variable`: the index is where the variable's name stands in the template, in bytes; the enum is `#[non_exhaustive]` |

The Python, the Go and the Rust do not expand a template and read the result as a reference in one
call: a caller expands to a text and reads it, in the Python with an `IriFormat`, and in the Go and
the Rust with a parser ([#73](https://github.com/ltr8-io/ltr8-internet/issues/73)).

## Hosts and ports: `host-port`

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A host and an optional port | `HostPort(Host host, OptionalInt port)` | `HostPort`: its canonical text, a branded `string` | `HostPort`: `host`, `port`, an `int` or `None` | `HostPort`, a struct whose fields are not exported | `HostPort`, a struct whose fields are private |
| Read a text: raising, answering nothing, whether | `HostPortFormat`'s `readHostPort`, `tryReadHostPort`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them | `HostPortFormat`'s `read`, `tryRead`, `isValid`, with `readValue` and `readString` and their `tryRead` beside them | `HostPortFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them | `HostPortFormat`'s `Parse`, `TryParse`, `Valid`, with `ParseString` and `ParseHostPortValue` and their `TryParse` beside them | `HostPortFormat`'s `read`, `try_read`, `is_valid`, with `read_value` and `read_str` and their `try_read_` beside them, and `FromStr` |
| Read a range of a larger text | each read with `(text, from, to)` | each read with `(text, from, to)` | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | `ParseRange(text, from, to)` and the like of each read; an index counts from the whole text's start | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Read octets | each read with `(byte[], from, to)` |  | each read of its UTF-8 as `bytes`, a `bytearray` or a `memoryview`; an index counts octets | `ParseBytes(octets, from, to)` and the like of each read | the same read |
| Why and where a text is refused, without raising | none: a format built with `readRefusal(refusal)` is handed the reason, the index and the host's reason, an `Optional<HostSyntaxException.Reason>`, and answers the exception the read throws | none: a format made with `readRefusal` is handed the reason, the index and the host's reason, `hostReason`, a `HostSyntaxReason` or `undefined`, and answers the error the read throws | none: a format made with `read_refusal` is handed the reason, the index and the host's reason, `host`, a `HostReason` or `None`, by position, and answers the exception the read raises | the `error` of every read; a format made with a `ReadRefusal` is handed the reason, the index and the host's reason, `hostReason`, `""` where there is none, and answers the error the read gives | the `Err` of every read |
| Make a parser from options | `HostPortFormat.builder()`: `refuseIdn`, `refuseNoPort`, `minPort`, `maxPort`, `readRefusal`, `writeRefusal`, then `build()`; `STANDARD`, of none | `hostPortFormat({ refuseIdn?, refuseNoPort?, minPort?, maxPort?, readRefusal?, writeRefusal? })`, a `HostPortFormat`; `STANDARD_HOST_PORT_FORMAT`, of none | `HostPortFormat(refuse_idn=..., refuse_no_port=..., min_port=..., max_port=..., read_refusal=..., write_refusal=...)`; `STANDARD`, of none | `NewHostPortFormat(HostPortOptions{MinPort: new(1024)})`, and an `error`: `RefuseIDN`, `RefuseNoPort`, `MinPort`, `MaxPort`, `ReadRefusal`, `WriteRefusal`; `StandardHostPort`, of none | `HostPortFormat::builder()`: `refuse_idn`, `refuse_no_port`, `min_port`, `max_port`, then `build()`, a `Result`; `STANDARD`, of none |
| What is wrong with the options | `build()` raises at the first | `hostPortOptionViolations(options)`; the factory throws a `RangeError` at the first | the `ValueError` raised | an `*OptionError` of `NewHostPortFormat` | the `BuildError` of `build()` |
| Judge a host and port by the options | none: a format's `isWritable(hostPort)` answers whether its write, which the options judge, succeeds | none: a format's `isWritable(hostPort)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(host_port)` answers whether its write, which the options judge, succeeds | none: a format's `Writable(hostPort)` answers whether its write, which the options judge, succeeds | none: a format's `is_writable(host_port)` answers whether its write, which the options judge, succeeds |
| Write a host and port | `text()`, the value's own text, which takes no option | the value itself | `str(host_port)` | `hostPort.String()` | `Display` |
| Write a host and port under the options, refused as its text's read is | `HostPortFormat`'s `write(sink, hostPort)`, `write(sink, int, int)` of an IPv4 address and a port, `write(sink, long, long, int)` of IPv6, -1 being no port, and `write(sink, String)`, of the text as given; `isWritable` of each | `HostPortFormat`'s `write(hostPort)`, `writeIpv4(bits, port)` of an IPv4 address and a port, `writeIpv6(bits, port)` of IPv6, `undefined` being no port, and `writeString(text)`, of the text as given; `isWritable`, `isWritableIpv4`, `isWritableIpv6` and `isWritableString` | `HostPortFormat`'s `write(host_port)`, which answers `str(host_port)`, and `write_str(text)`, of the text as given; `is_writable` and `is_writable_str` | `HostPortFormat`'s `Append(dst, hostPort)`, `AppendIPv4Bits(dst, bits, port)` of an IPv4 address and a port, `AppendIPv6Bits(dst, high, low, port)` of IPv6, -1 being no port, and `AppendString(dst, text)`, of the text as given; `Writable`, `WritableIPv4Bits`, `WritableIPv6Bits` and `WritableString` | `HostPortFormat`'s `write(sink, host_port)`, `write_parts(sink, parts, port)`, of `HostParts` and an `Option<u16>`, and `write_str(sink, text)`, of the text as given; `is_writable`, `is_writable_parts` and `is_writable_str` |
| A write's refusal | the format's `WriteRefusal`: `syntax` of a `String` and `bound`, handed the text that would have been written, and the index into it, `syntax` the host's reason too, and `unwritable`, `SCOPED_ADDRESS` and `PORT`; by default the read's exceptions, and an `InternetTextException` | the format's `writeRefusal`: `syntax` of a text written as given and `bound`, handed the text that would have been written, and the index into it, `syntax` the host's reason too, and `unwritable`, `PORT`; by default the read's errors, and an `InternetTextError` | the format's `WriteRefusal`: `syntax` of a text written as given and `bound`, handed the text that would have been written, and the index into it, `syntax` the host's reason too; no `unwritable`, since a `HostPort` refuses a zone and a port outside 0 to 65535 when it is made; by default the read's exceptions | the format's `WriteRefusal`: `Syntax` of a text written as given and `Bound`, handed the text that would have been written, and the index into it, `Syntax` the host's reason too, and `Unwritable`, `PORT`; by default the read's errors, and a `*TextError` | the `Err`: `HostPortParserError::Syntax` of a text written as given or of a name's parts, and `Bound`, as the read gives them, with the index into the text that `write` or `write_parts` would have appended; a port is a `u16`, so none is unwritable |
| A host and port from a host and a port; its host, its port | `HostPort.of(host, port)`, `of(host)`; `host()`, `port()` | `hostPort(host, port?)`; `hostPortHost(value)`, `hostPortPort(value)` | `HostPort(host, port=None)`; `host_port.host`, `host_port.port` | `NewHostPort(host, port)`, `NewHostNoPort(host)`; `hostPort.Host()`, `hostPort.Port()`, with whether there is one | `HostPort::new(host, port)`; `.host()`, `.port()`, an `Option<u16>` |
| A refusal of a text: its reason, its index | `HostPortSyntaxException`: `reason()`, `index()`; `getCause()`, the host's `HostSyntaxException` | `HostPortSyntaxError`: `reason`, `index?`; its `cause`, the host's `HostSyntaxError` | `HostPortSyntaxError`: `reason`, `index`; its `__cause__`, the host's `HostSyntaxError` | `*HostPortSyntaxError`: `Reason`, `Index`; `Unwrap()`, the host's | `HostPortParserError::Syntax`: `reason`, `index`; the host's refusal is data of the reason, `HostPortReason::Host(HostReason)`, and the error has no `source()` |
| The reasons of `refuse_idn` and `refuse_no_port` | `HostPortSyntaxException.Reason.HOST`, whose cause is the host's `INTERNATIONALIZED_LABEL`, and `MISSING_PORT`; a caller's refusal is handed the host's reason; `HostPortSyntaxException.detail(text, from, to, reason, index, host)` words a refusal's detail of it, and replaces 1.0.1's five-argument `detail` | `'HOST'`, whose `cause` is the host's `'INTERNATIONALIZED_LABEL'`, and `'MISSING_PORT'`, of `HostPortSyntaxReason`; a caller's refusal is handed the host's reason | `'HOST'`, whose `__cause__` is the host's `'INTERNATIONALIZED_LABEL'`, and `'MISSING_PORT'`, of `HostPortReason`; a caller's refusal is handed the host's reason | `ReasonHost`, which unwraps to the host's `ReasonInternationalizedLabel`, and `ReasonMissingPort`; a caller's refusal is handed the host's reason | `HostPortReason::Host(HostReason::InternationalizedLabel)` and `HostPortReason::MissingPort` |
| A refusal by an option | `HostPortConstraintException`: `constraint()`, `MIN_PORT` or `MAX_PORT`; `bound()`, a `long`, the format's `minPort` or `maxPort` | `HostPortConstraintError`: `constraint`, `MIN_PORT` or `MAX_PORT`; `bound`, a `number`, the format's `minPort` or `maxPort` | `HostPortConstraintError`: `constraint`, `MIN_PORT` or `MAX_PORT`; `bound`, an `int`, the format's `min_port` or `max_port` | `*HostPortConstraintError`: `Constraint`, `MIN_PORT` or `MAX_PORT`; `Bound`, an `int64`, the format's `MinPort` or `MaxPort` | `HostPortParserError::Bound`: `constraint` and `bound`, of `min_port` and `max_port`; `HostPortParserError::Constraint` is removed |
| Every refusal of a parse | `HostPortParserException`, sealed and abstract, an `IllegalArgumentException`: a `HostPortSyntaxException` or a `HostPortConstraintException`, and no other; a `switch` over it needs no default | `HostPortParserError`, the type `HostPortSyntaxError \| HostPortConstraintError`, and `isHostPortParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `HostPortParserError`, a `ValueError`: a `HostPortSyntaxError` or a `HostPortConstraintError`, and no other | `HostPortParserError`, an interface that `*HostPortSyntaxError` and `*HostPortConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `HostPortParserError`, the enum of `Syntax` and `Bound`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |

On every port's `main`, in no release, a host and port format that takes a caller's refusal hands
its `syntax`, of a read and of a write, the host's reason, last: for `HOST` the reason the host is
refused for under the format's own options, `refuse_idn` among them, for `HOST_TOO_LONG`
`NAME_TOO_LONG`, and none for every other reason. So `xn--zz:80` is `HOST` at 0, handed
`NOT_AN_A_LABEL` where `refuse_idn` is unset and `INTERNATIONALIZED_LABEL` where it is set, and a
caller's refusal tells the two causes at one index apart by that argument, without reading the text
again. The Rust takes no caller's refusal, and its `HostPortReason::Host` holds the host's reason.

`HOST_TOO_LONG` is a reason of the host and port, and the Java and the TypeScript attach the host's
`NAME_TOO_LONG` to it as the cause. The Rust attaches none: `HostPortReason::HostTooLong` has no
inner reason, and `HostPortReason::Host` holds the host's own reason for every other refusal of the
host.

## A write

A write the suite asks is a format's, of the port's format made with the case's options, refused as
the read of the text it would write is refused, and of a case with no option the port's plain
write too (`conformance/cases/README.md`, A write). A value's own text, as the Java's
`CidrInet4Network.text()` and `toString()`, is no write the suite asks. A network's plain writes,
the Java's `CidrInet4Network.writeText` and `CidrInet6Network.writeText`, the Python's
`network_text`, the Go's `NetworkText` and the Rust's `Display`, keep the host bits, and are the
plain writes of `cidr4` and `cidr6` alone: `cidr4-network` and `cidr6-network` have none, and their
write is the format's, which refuses host bits for `zero_host_bits`.

Every port writes under options, through its formats, on its `main` and in no release. The Java's
write of an address, a network, an EUI, a host name and a host and port is refused as the read of
the text it would have written is, for its syntax or a constraint. Its write of a reference, a
mailbox and a URI Template appends the value's text as given, which is the text read, and refuses as
the read of that text refuses, so that the write of the value read is the write of a text of its
`input` (`conformance/cases/README.md`, A write). It refuses a value that no text spells at
`unwritable`, with a reason of `InternetTextException`: an IPv6 address with a scope,
`SCOPED_ADDRESS`; an EUI of another width than the format's, `EUI_WIDTH`; a prefix length outside 0
to the family's width, given by parts, `PREFIX_LENGTH`; and a port outside -1 to 65535, `PORT`. No
value of the suite's shape is one of them, so no case asks them ([`differences.md`](differences.md),
Of the surface). The Java's Punycode is written by `Idna.writePunycode`, which throws a
`PunycodeLimitException` past the limit and an `InternetTextException` of `CODE_POINT` of a text
holding a lone surrogate, and by `Idna.encodePunycode`, which answers an empty `Optional` for
either (Punycode and IDNA2008 over one label, above).

The TypeScript's formats refuse as the read of the text refuses. Its value is its canonical text,
which holds no scope, so it has no `SCOPED_ADDRESS`: it refuses at `unwritable`, with a reason of
`InternetTextError`, an EUI of another width than the format's, `EUI_WIDTH`; a prefix length given
by parts that is no integer of 0 to the family's width, `PREFIX_LENGTH`; and a port given by parts
that is no integer of 0 to 65535 nor `undefined`, `PORT`. Its `writePunycode` on its `main` throws a
`PunycodeLimitError` past the limit and an `InternetTextError` of `CODE_POINT` of a text holding a
lone surrogate, and its `encodePunycode` answers `undefined` for either.

The Python's formats write a value, the parts of an address, a network and an EUI, and a text as
given, and refuse as the read of the text refuses. Its write of a host name answers the name's
U-labels, and its write of a reference, a mailbox, a URI Template and a host and port answers
`str(value)`, the value's text, each refused as the read of that text refuses. It refuses at
`unwritable`, with a reason of `InternetTextError`, an IPv6 address with a zone identifier, alone,
in a network or as a host, `SCOPED_ADDRESS`; an EUI of another width than the format's, `EUI_WIDTH`;
and a prefix length given by parts outside 0 to the family's width, `PREFIX_LENGTH`. It has no
`PORT`: a `HostPort` refuses a port outside 0 to 65535 when it is made, and no write is given a port
by parts. Its `encode_punycode` refuses a text holding a lone surrogate with an `InternetTextError`
of `CODE_POINT`, and gives that reason (Punycode and IDNA2008 over one label, above).

The Go's formats append a value, the parts of an address, a network, an EUI, a host and a host and
port, and a text as given, to a destination, and refuse as the read of the text refuses. Its write
of a host name appends the name's U-labels, and its write of a reference, a mailbox and a URI
Template the value's text. It refuses at `Unwritable`, by default with a `*TextError` of a
`TextReason`: the zero `Addr` or `Prefix`, `ZERO_ADDRESS`; an address with a zone, `SCOPED_ADDRESS`;
an EUI of another width than the format's, `EUI_WIDTH`; a prefix length given by parts outside 0 to
the family's width, `PREFIX_LENGTH`; and a port given by parts outside -1 to 65535, `PORT`. Its
plain writes, which take no option, are `AddrText`, `NetworkText` and each value's `MarshalText`.

The Rust's formats write a value, its parts and a text as given, into a `String` or a `Vec<u8>`, and
refuse as the read of the text refuses, with the read's error; a refused write appends nothing. Its
write of a host name appends the name's U-labels, of a host as `Display` writes it, an IPv6 address
unbracketed, and of a host and port with an IPv6 address bracketed. It refuses as `Unwritable`, of
an `UnwritableReason`, an EUI of another width than the format's, `EuiWidth`, and a prefix length
given by parts above the address's width, `PrefixLength`. An `Ipv6Addr` holds no scope and a port is
a `u16`, so it has no other.

## The length of a text

A reference, a URI Template and a mailbox of any dot-atom domain are held to a greatest length, in
code points, by every read above: 8,192 for the first two and 1,024 for the last, unless a format
sets `maxLength`, to 65,536 and 8,192 at most. A text of a length refused is a refusal by the
option, `MIN_LENGTH` or `MAX_LENGTH`, whose value is empty or absent. Every other format is bounded
by its standard or its form, and has no such option.

A refusal by an option carries as its bound the figure of the option that was broken, wherever that
figure is a whole number, the default's where the option is unset, and none for a set and for a
rule (ltr8-io-standards `docs/limits.md`, What a port answers). On every port's `main`, in no
release, that is the figure of `min_length` or `max_length` for a length, of `max_level` for a
template's level, of `min_prefix` or `max_prefix` for a network's prefix length, and of `min_port`
or `max_port` for a host and port's port. There is none for `within` and `excluding`, of an address
and of a network, for a reference's `schemes`, and for a network's host bits: -1 in the Java and
the Go, `None` in the Python, and absent in the TypeScript; the Java's
`InternetAddressConstraintException` and the TypeScript's `InternetAddressConstraintError` have no
bound at all.
The Rust refuses a length as a variant of its own, `Length`, and a level, a prefix length and a
port as `Bound`, of the template, the network and the host and port; its `HostBits` and
`Constraint` carry no bound. No refusal holds a figure read from the text: a port, a prefix length
or a level. A caller's refusal is handed the same bound, beside the figure read (The caller's own
functions, below). A host name and a host have no option of a figure.

Beside a length's bound, and only there, every port gives the text's length in code points as
`count`: `count()`, -1 otherwise, in the Java, `count`, absent otherwise, in the TypeScript,
`count`, `None` otherwise, in the Python, `Count`, -1 otherwise, in the Go, and `count` of `Length`
in the Rust.

A `MAX_LENGTH` refusal whose bound is the format's ceiling, 65,536 or 8,192, cannot be moved by
raising the option. The Java's `IriFormat`, `UriTemplateFormat` and `MailboxFormat` answer it as
`maxLengthCeiling()`, a `long`, on its `main` and in no release.

## The caller's own functions

In the Java a read is given what makes the value, and a format's builder what answers a refusal, so
that the caller builds its own of each. `readValue(text, value)` and `tryReadValue` answer what the
value function makes. A value function may not answer null: every read through it, `readValue` and
`tryReadValue` alike, of a text or of octets, throws a `NullPointerException` whose message is
`the value function answered null`, so an empty `tryReadValue` is always a refusal
(ltr8-io-standards `docs/project-model.md`, A format, The reads). A format's builder takes a
`ReadRefusal` by `readRefusal(refusal)` and a `WriteRefusal` by `writeRefusal(refusal)`, each an
interface nested in the format, whose every method answers the exception the read or the write
throws; `throwing()` of each is the library's, which throws the exceptions the tables name.
`tryRead…` never calls the refusal, and `isValid` and `isWritable` call neither function.

The TypeScript's `main` has the same, as options of a format's factory: `readValue(text, value)`
and `tryReadValue` answer what the value function makes, and one that answers `null` or `undefined`
is a `TypeError`, of `readValue` and `tryReadValue` alike. `readRefusal` and `writeRefusal` are
objects of the methods the table names, each answering the error the read or the write throws, and
the library's own are frozen:
`IPV4_ADDRESS_READ_REFUSAL`, `IPV4_ADDRESS_WRITE_REFUSAL` and the like. Its value functions are
`Ipv4AddressValue`, `Ipv6AddressValue`, `Ipv4NetworkValue`, `Ipv6NetworkValue`, `EuiValue`,
`HostNameValue`, `HostValue`, `IriValue`, `MailboxValue`, `HostPortValue` and
`UriTemplateValueFunction`, and an address's and a host's write refusal has no `unwritable`.

The Python's `main` has the same, as keywords of a format's constructor: `read_value(text, value)`
and `try_read_value` answer what the value function makes, which is handed the parts by position,
once, and only for a text read, and one that answers `None` is a `TypeError`, of `read_value` and
`try_read_value` alike, of a `str` or of octets. A reference's value function is handed its eight
components as `Iri` names them, and `HostFormat` and `HostPortFormat` take three functions, of a
name, of an IPv4 address's bits and of an IPv6 address's, each of a host and port handed the port
too. `read_refusal` and `write_refusal` are objects of the methods each
format's `ReadRefusal` and `WriteRefusal`, protocols nested in it, name, called by position, each
answering the exception the read or the write raises; a format refuses one that lacks a method with
a `TypeError` when it is made. The library's own are each format's `DEFAULT_READ_REFUSAL` and
`DEFAULT_WRITE_REFUSAL`. The methods are the table's, spelled `host_bits` for `hostBits`, but that a
host and port's write refusal has no `unwritable`. A `try_` read never calls the refusal, and
`is_valid` and `is_writable` call neither function.

| Format | What makes the value | What answers a read's refusal | What answers a write's refusal |
| --- | --- | --- | --- |
| `Ipv4AddressFormat`, `Ipv6AddressFormat` | `Inet4AddressValue`, `Inet6AddressValue` | `syntax`, `constraint` | `syntax`, `constraint`, and of IPv6 `unwritable` |
| `Ipv4NetworkFormat`, `Ipv6NetworkFormat` | `CidrInet4NetworkValue`, `CidrInet6NetworkValue` | `syntax`, `hostBits`, `bound`, `constraint` | the same, and `unwritable` |
| `EuiFormat` | `MacAddressValue` | `syntax` | `syntax`, `unwritable` |
| `HostNameFormat` | `HostNameValue` | `syntax` | `syntax` |
| `HostFormat` | `HostValue` | `syntax` | `syntax`, `unwritable` |
| `IriFormat` | `IriValue` | `syntax`, `length`, `constraint` | `syntax`, `length`, `constraint` |
| `MailboxFormat` | `MailboxValue` | `syntax`, `length` | `syntax`, `length` |
| `HostPortFormat` | `HostPortValue` | `syntax`, `bound` | the same, and `unwritable` |
| `UriTemplateFormat` | `UriTemplateValue` | `syntax`, `length`, `bound` | `syntax`, `length`, `bound` |

A read's refusal is handed the text the read was given, with its range, and the format that refused.
A host and port's `syntax`, of a read and of a write, is handed the host's reason too, last (Hosts
and ports, above). A `length` is handed the text's length in code points and the bound, and a
`bound` the figure read, a level, a prefix length or a port, and the bound, the option's figure,
which the library's own refusal carries as its bound (The length of a text). No format has a
`limit`: Punycode's limit is met by functions that take no caller's refusal. A write's refusal is
handed the caller's own `String`, or the text the write of a value would have appended, and never a
value; a write's `length` is handed no text.
`unwritable(format, reason)` is handed nothing of the value: its reason, `SCOPED_ADDRESS`,
`EUI_WIDTH`, `PREFIX_LENGTH` or `PORT`, is of a value no text spells (A write). The TypeScript's is
handed the same, but that a position that is absent is `undefined` where the Java hands -1: an
`IriValue`'s `schemeEnd`, `userinfoEnd`, `hostFrom`, `hostTo`, `portAt`, `queryAt` and `fragmentAt`,
a reference's `constraint` refusal's `schemeEnd`, and the index of a `syntax` refusal whose reason
names no position. The Python's is handed the very object the read was given, a `str` or octets, and
`None` where the Java hands -1: a reference's `constraint` refusal's `scheme_end`, and the index of
a `syntax` refusal whose reason names no position.

The Go's `main` has the same, as fields of a format's options: `ReadRefusal` and `WriteRefusal` are
interfaces whose every method answers the error the read or the write gives, and the library's own
answers where the field is nil. `ParseIPv4AddressValue(format, text, value)` and its kin, with their
`TryParse` forms, are generic functions that hand a caller's function the parts and answer what it
makes. The Rust's `read_value` and `try_read_value` hand a caller's function the parts, and a format
takes no caller's refusal: a refusal is the `Err` the tables name.

A refusal by an option names the option, in the port's own casing, as the case format says. A
refusal whose reason names no position has no index: `-1` in Java and in Go, an absent
`index` in TypeScript, `None` in Rust, and `None` in Python.

Each refusal is a `ValueError` in the Python.

## The types each port takes

The owner has settled that each language has a type of its own for an IP address, and that a host
name is judged through ltr8-unicode-identifier. This section is what the Python, the Go and the Rust
take from their hosts, and why.

### The types

| Value | Python | Go | Rust |
| --- | --- | --- | --- |
| An address | `ipaddress.IPv4Address`, `IPv6Address` | `netip.Addr` | `std::net::Ipv4Addr`, `Ipv6Addr` |
| A network | `ipaddress.IPv4Interface`, `IPv6Interface` from a plain read, `parse_ipv4_network` and `parse_ipv6_network`, and `IPv4Network`, `IPv6Network` from a network format | `netip.Prefix` | our own |
| An EUI | `bytes` | a `[]byte` of its width, or a `uint64` | a `Vec<u8>` of its width, or a `u64` |
| A host name, a mailbox, a reference, a URI Template, a host and port | our own | our own | our own |
| A host | a union of the three | our own | our own, an enum |

- **A network's value is an address with its host bits, and a length.** Python's `IPv4Network`
  refuses the host bits or drops them, so it cannot hold `10.0.0.1/8`. `IPv4Interface` holds it, and
  its `network` is the `IPv4Network` of the same prefix. A plain read, `parse_ipv4_network`,
  answers the interface, and `network_text` writes either. A network format holds the host bits to
  zero, so it answers the `IPv4Network`, and writes an `IPv4Network` alone: an interface is a
  `TypeError` to its write. `netip.Prefix` holds it too. Rust's
  standard library has no type for one.
- **Go's `net.HardwareAddr` is not taken for an EUI.** An EUI is a `[]byte` of the format's width,
  or its number in a `uint64`, and `net.HardwareAddr(octets)` converts the first.
- **No host's type holds a reference exactly.** Python's `SplitResult` and Go's `*url.URL` hold an
  empty query or fragment as none, so neither writes `//h/p?#` back as it was, and `url.URL` decodes
  the path. **Nor a mailbox**: Go's `mail.Address` holds a display name beside it, and Python's
  `Address` of `email.headerregistry` the same.

### What the host answers rightly, and what it does not

Each was run over the texts of the suite that have no options, with Python 3.12 and 3.15, Go 1.27.5
and Rust 1.85 and 1.100.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| An IPv4 address: 48 read, 175 refused | right for all | right for all | right for all |
| An IPv6 address: 100 read, 138 refused | right but for two: it takes `fe80::1%eth0` | right but for two, the same | right for all |
| An address written, 249 | right for all | right for all | right for all |
| A network: 87 read, 110 refused | `IPv4Interface` takes 11 of those refused: a text with no `/`, a length of `024`, a zone | `netip.ParsePrefix` is right for all | none |
| An EUI: 29 read, 241 refused | none | `net.ParseMAC` takes `00005E005301`, and writes lower case and `:` | none |
| A URI reference: 287 read, 264 refused | `urlsplit` takes 244 of those refused, and loses a delimiter of 18 | `url.Parse` takes 128 of 258 refused, and refuses 7 that are read, or writes 18 otherwise | none |
| A mailbox: 49 read, 142 refused | not tried | `mail.ParseAddress` takes 64 of those refused | none |
| A host name | no: the `idna` codec is IDNA2003's. It takes 360 of 453 refused, and writes `straße` as `strasse` | none | none |
| Punycode: 43 read, 45 refused | the `punycode` codec takes 10 of those refused: a `-` alone, a surrogate, a longer text | none | none |
| A host and port | not tried | `net.SplitHostPort` refuses a host with no port, and judges neither part | `SocketAddr` is of an address alone |

No host says why a text is refused, or where, in the suite's words. So each port reads every text by
itself, and takes from the host the types and what is right for all.

### What a host name asks of ltr8-unicode-identifier

ltr8-internet carries no table of Unicode of its own. What a host name's verdict reads is below,
with who answers it in each language. **The library** is ltr8-unicode-identifier, whose
`docs/surface.md` names each question.

| What is asked | For | Python | Go | Rust |
| --- | --- | --- | --- | --- |
| Whether a text is in NFC | a U-label | the library | the library | the library |
| `NFKC_Casefold` of a code point | RFC 5892 section 2.2, Unstable | the library | the library | the library |
| `Default_Ignorable_Code_Point`, `White_Space` | section 2.3, IgnorableProperties | the library | the library | the library |
| `Joining_Type`, and whether it is a virama | Appendix A.1 and A.2, U+200C and U+200D | the library | the library | the library |
| The script of a code point, of Greek, Hebrew, Hiragana, Katakana and Han | Appendix A.4 to A.7 | the library | the library | the library |
| `General_Category`: Cn; Ll, Lu, Lo, Nd, Lm, Mn, Mc; the marks, Mn, Mc, Me; Nd | sections 2.1 and 2.10; a label's first character; the last label's | `unicodedata.category` | the tables of `unicode` | the library |
| `Bidi_Class`: L, R, AL, AN, EN, ES, CS, ET, ON, BN, NSM, and any other | RFC 5893 section 2 | `unicodedata.bidirectional` | the library | the library |
| The version of all of these | The Unicode version, and a message | the library | the library | the library |

- **One version answers all of them.** In Python and Go the category is the host's, and the
  library's answers are of the host's version. In Rust the library's version is the only one, and
  `idna_unicode_version()` gives it.
- **`NFKC_Casefold` serves for RFC 5892's own formula**, NFKC of the case fold of NFKC. The two
  change the same code points, but for those `Default_Ignorable_Code_Point` holds, which are
  `DISALLOWED` by the next rule. This was run over every code point of Unicode 15.1.
- **Every port answers by UAX #15 of any number of marks in a row**, the Go too. An A-label holds up
  to 55 such marks. `golang.org/x/text/unicode/norm` answers that a text of 31 is not in NFC, where
  UAX #15 says that it is. ltr8-unicode-identifier's Go answers rightly for a run of any length, in
  the forms and in whether a text is in one. The Go port of this library takes its answer, and never
  `norm`'s.
- **`Bidi_Class` of a code point that is unassigned is not asked**: a label that holds one is
  refused before.
- What RFC 5892 fixes is no table of Unicode, and is here: its Exceptions, the three blocks of
  section 2.4, the old Hangul Jamo of section 2.9, and the noncharacters.

### The Python

- It is imported as `ltr8.internet`. Its oldest Python is 3.12, as ltr8-unicode-identifier's is.
  Its Unicode is the host's: 15.0 in 3.12, 15.1 in 3.13, 16.0 in 3.14 and 17.0 in 3.15.
- The port declares that it lacks nothing. Its reader reads the suite at version 3, at its pin of
  `fca64b7`, a commit of this hub's `main`, and answers all 9,493 cases, the 1,543 of `octets` among
  them.
- A text is a `str`, whose index counts code points, or its UTF-8 as `bytes`, a `bytearray` or a
  `memoryview` of one-octet items in one run, the type `Octets`, whose index counts octets. A URI
  Template's read and `decode_punycode` take a `str` alone. Each maximal subpart of octets that is
  no UTF-8 is read as one character that no format admits, refused at its first octet. It asks the
  cases of a lone surrogate, since a `str` holds one.
- Each type is read and written by a format, an immutable object made of its options by keyword,
  whose `STANDARD` is the one of no option. A format reads with the bare `read` and writes with the
  bare `write`, with `read_str`, `read_value` and `write_str` beside them, a `try_` form of each
  read, `is_valid` and `is_writable`. `parse_ipv4_network` and `parse_ipv6_network`, with their
  `try_parse_` and `is_` forms, read a network's host bits, which a format refuses, and
  `network_text` writes them; they and `address_text`, which writes an address held to no format,
  are functions of the module. A type of the library's own has slots, and does not change.
- A caller's object is told by its own type, never by what its `__class__` claims: a subclass of
  `str`, `bytes`, `bytearray` or `int` is read as the plain value, through the built-in type's own
  methods and buffer. An `ipaddress` value is written by what it holds: its bits and zone are read
  from the host's slots, and a network's or an interface's fields from the instance dict the host's
  class gives it, and no method of a caller's subclass is asked.
- A character is judged against ASCII's, and never by `str.isdigit`, `str.isalnum`, `int` or
  `re.IGNORECASE`, which take letters and digits of other scripts. `int` takes `+80` and `8_0` as
  well. `$` matches before a line feed that ends the text, so a pattern ends in `\Z`.
- An `IPv6Address` with a `scope_id`, an `IPv6Network` of such an address and an `IPv6Interface`
  with one are refused wherever a value is taken: a format's write refuses one as unwritable, by
  default an `InternetTextError` of `SCOPED_ADDRESS`, and `address_text`, `network_text`,
  `HostPort` and the networks of a format's options raise a `ValueError`. Each is a `ValueError`,
  since a zone identifier is no part of any format here.
- An `IPv4Interface` or an `IPv6Interface` is an address to `ipaddress`, and no address here:
  `address_text`, `HostPort` and a format's write refuse it with a `TypeError`, and never drop its
  length.
- A refusal of an expansion has the reason and the index, and no `variable`. The reasons, the
  constraints and `Host` are public types.
- A list for an option is any iterable of networks or of `str`, but a `str`, which is a `TypeError`.
  `schemes` compares ASCII letters alone, and never by `casefold`, by which `ſ` is an `s`.
- An option is unset where it is `None`, and a 0 is set. A `bool` is no number, and a number no
  `bool`: each is a `TypeError`.
- A variable that is a `str` is a string and never a list of characters. A `None` in a mapping of
  variables is a name that is not defined.

### The Go

- The package is `internet`, in the module `ltr8.io/internet`. The standard
  library has none of that name.
- A text is a `string`, which holds any bytes, and an index counts bytes. Each read of a format has
  a form of a `string`, of a range of one, and of a range of octets, a `[]byte`, but a URI
  Template's, which reads no octets. The port declares that it lacks `lone_surrogates`,
  `NOT_UNICODE` and `CODE_POINT`. An expansion refuses for `NOT_UNICODE` a variable that is no
  UTF-8, and the port tests that itself.
- A `range` over a `string` gives U+FFFD for each octet of no character, and an internationalized
  mailbox admits U+FFFD itself. `utf8.DecodeRuneInString` tells the two apart: its size is 1 for
  such an octet, and 3 for the character.
- `netip.Addr` and `netip.Prefix` are each of either family, so a read of one family answers a value
  that a caller may give to the other's format. A format refuses a network of the other family in
  its options, and the port asks the cases of `other_family_network`.
- `netip.Addr{}` and `netip.Prefix{}` are no address and no network, and an `Addr` may have a zone.
  `AddrText` and `NetworkText` answer an `error` of each, and so does the making of a `Host`.
  `::ffff:192.0.2.1` is IPv6's, as `Is4In6` says, and is inside no network of IPv4.
- A `Within` or a `Schemes` is unset where it is `nil`. One that is empty and not `nil` admits
  nothing, and is refused. Every other option is a pointer, unset where it is `nil`, since a 0 and a
  `false` are each one that a caller sets, but four whose zero value is the default: a mailbox's
  `AllowDotAtomDomain` and `AllowInternationalized`, each a `bool`, a reference's `Grammar`, whose
  zero is `GrammarIRI`, and an EUI's `Width`, whose zero is `EUI48`.
- `strings.EqualFold` and `strings.ToLower` fold beyond ASCII: the first finds `K`, the Kelvin sign,
  equal to `k`. Neither is used for a scheme or a label.
- The values of the library's own are comparable by `==`, but for `URITemplate`, which holds a
  slice. Its text is what makes two equal.
- The reasons and the constraints are named by kind: `Reason` and `Constraint` are string types,
  and a constant of each is `ReasonCharacter`, `ConstraintMaxLength`. An IDNA property is
  `IDNAProperty`, of `IDNAPValid`, `IDNADisallowed`, `IDNAUnassigned`, `IDNAContextJ` and
  `IDNAContextO`.
- A format is made by its `New…Format` of its options, and is a pointer beside an `*OptionError`,
  nil beside the error. `Parse`, `TryParse`, `ParseString`, `TryParseString`, `Valid`, `Append`,
  `AppendString`, `Writable` and `WritableString` are the methods of every format, and each option
  has an accessor. A `Value` has no text form: `MarshalText` answers `ErrNoText`, so that
  `encoding/json` does not write one as `{}`. The zero `HostName`, `Host`, `HostPort` and `Mailbox`
  are no value: `MarshalText` answers `ErrZero`, and `IsZero` of a `HostName` and a `Host` says so.
  The zero `IRI` and `URITemplate` are the empty reference and the empty template.
- A `*HostPortSyntaxError` of reason `HOST` unwraps to a `*HostSyntaxError`, and one of
  `HOST_TOO_LONG` to a `*HostSyntaxError` of `NAME_TOO_LONG`. No other error wraps one.
- `UnmarshalText` of a reference or a template reads to the default length, and judges the length
  before it copies the text. That of a host name, a host, a host and port and a mailbox has no
  total length to judge first: it copies the text, then reads it as long as it is, as `Parse` does.
- `MinPrefix` and `MaxPrefix` are each an `*int64`, which holds every figure the suite states,
  9007199254740991 among them.

### The Rust

- **A network and a name, a reference, a template and a mailbox are the library's own types.** No
  `IpNetwork` enum joins the two networks: a caller holds the family it reads.
- **An address is `core::net`'s**, and so is nothing else: an EUI is a `Vec<u8>` of its octets or
  its number in a `u64`, and a format of options that holds no list (a name, a host, a host and
  port, a mailbox, a template) is `Copy` and may be made in a `const`.
- **A template's expansion is asked of a function** from a variable's name to `Option<Value>`, and
  a value is owned. A list or a map that is empty is a variable that is not defined, as RFC 6570
  section 2.3 has it.
- **`idna_property`, `idna_unicode_version`, `idna_character_violation`, `idna_has_right_to_left`
  and `idna_bidi_violation` are public**, the version being ltr8-unicode-identifier's, Unicode 18.0
  at the commit the port pins.
- **A bad octet is a character of no code point.** Each maximal subpart of ill-formed UTF-8
  (Unicode section 3.9) is one character, of the value `0xD800` plus its first octet, so no property
  holds it, and a refusal puts it where it stands.
- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port declares that it lacks `lone_surrogates`,
  `NOT_UNICODE`, `CODE_POINT` and `other_family_network`.
- `String::from_utf8_lossy` writes U+FFFD for octets of no character, and an internationalized
  mailbox admits U+FFFD itself. So no read goes through it.
- The options of an IPv4 format take an `Ipv4Network`, so a network of the other family is not
  written, and the port declares that it lacks `other_family_network`.
- A prefix length is a `u8`, a port a `u16`, a template's level a `u8` and a length a `u64`, each
  unset where the builder is not given it. The contract's section The options says what the reader
  does with the cases that state a number none of them holds.
- `std::net` needs no `std`: both addresses are in `core::net` from Rust 1.77. The crate needs
  `alloc` alone.
- `u16::from_str` takes `+80`, so no port or prefix length is read by it.
