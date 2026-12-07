# Address policy and test cases

Read this when writing or reviewing the function that decides whether a resolved address may be connected to, or when writing the step 6 tests. Ranges and caveats below follow the OWASP SSRF Prevention Cheat Sheet; re-check it and the IANA special-purpose registries when you maintain the list, because both change.

## Ranges to refuse for arbitrary targets

A deny-list is a last resort for destinations that cannot be allow-listed. Prefer asking the language library whether an address is globally routable, then add the explicit metadata entries on top, since a library's "global" definition may lag the registry.

| Range | Why |
| --- | --- |
| 127.0.0.0/8, ::1/128 | Loopback |
| 0.0.0.0/8 | Unspecified and "this network" |
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | Private IPv4 |
| 169.254.0.0/16, fe80::/10 | Link-local, including the cloud metadata and container credential endpoints |
| fc00::/7 | IPv6 unique-local, which includes the AWS IPv6 metadata address fd00:ec2::254 |
| 100.64.0.0/10 | Carrier-grade NAT; holds Alibaba Cloud's metadata address 100.100.100.200 and is common for pod and overlay networks |
| 192.0.0.0/24, 198.18.0.0/15 | IETF protocol assignments and benchmarking |
| 224.0.0.0/4, ff00::/8 | Multicast |
| 240.0.0.0/4, 255.255.255.255/32 | Reserved and broadcast |
| ::/128 | IPv6 unspecified |
| 2002::/16, 2001::/32 | 6to4 and Teredo; both embed an IPv4 address, so extract it and judge it (or refuse the prefix) |
| ::ffff:0:0/96 | IPv4-mapped; unmap, then judge the embedded IPv4 |
| 64:ff9b::/96, 64:ff9b:1::/48 | NAT64; extract the embedded IPv4 from the first and judge it |

Addresses to block by name in addition, because a private-range rule does not catch all of them: 169.254.169.254, `metadata.google.internal`, 100.100.100.200 (Alibaba Cloud) and 168.63.129.16 (Azure WireServer, a public-range address), plus any internal DNS name your platform exposes.

## Order of operations in the check

1. Parse the URL with one well-tested parser. Reject userinfo, unexpected schemes and ports outside the allowed set.
2. Lowercase and validate the hostname with a validator that does not perform DNS lookups.
3. Resolve A and AAAA with the application's resolver. Treat timeout, SERVFAIL and NXDOMAIN as refusals worth logging; NODATA for one family is fine when the other family resolves to permitted addresses.
4. For each address, parse with the strict IP parser, unmap IPv4-mapped forms, extract NAT64-embedded IPv4, then test against policy. One bad address refuses the request, because the client may pick any of them.
5. Connect to the chosen validated address, sending the original hostname as Host and SNI and verifying the certificate against it. In curl this is the `--resolve host:port:address` option; most HTTP libraries expose a custom resolver or connect hook for the same purpose.
6. Apply the same steps to every retry, fallback address and redirect hop.

## Parser caveats

- Different parsers can read different hosts from one string. OWASP's example: `http://example.com\@evil.com` is read as host example.com under the WHATWG URL rules, while CPython's `urllib.parse` reads evil.com. Use one parser and connect using its output.
- OWASP lists .NET `IPAddress.TryParse` as accepting hex, octal and dword spellings of an address, and Java's `InetAddressValidator.isValid`, the JavaScript `ip-address` library and Ruby `IPAddr` as not exposed to them. Treat that as a point in time and test your own parser with the spellings below.

## Test case table

Each row must be refused unless marked allowed. Use a stub resolver and a local test server so no test touches a real internal service.

| Case | Input shape |
| --- | --- |
| Metadata literal | host is 169.254.169.254 |
| Mapped metadata | IPv6 literal with the mapped form of the metadata address |
| NAT64 metadata | NAT64-prefixed form of the same address |
| Azure WireServer | host is 168.63.129.16 |
| Alibaba metadata | host is 100.100.100.200 |
| Carrier-grade NAT | host in 100.64.0.0/10 |
| Embedded IPv4 | 6to4 (2002::/16) or Teredo (2001::/32) literal wrapping a private or metadata address |
| Unspecified | 0.0.0.0 and :: |
| Alternate spellings | decimal, hex and octal forms of 127.0.0.1 |
| Private resolution | public-looking name whose stub answer is a 10.x address |
| Mixed answers | one public and one private record for one name |
| Rebinding | stub returns public on the first lookup, private on the second; connection must use the first |
| Redirect | local server answers 302 to a loopback or metadata URL |
| Scheme | file, gopher, ftp and similar |
| Credentials or backslash | userinfo in the URL, or a backslash before an at sign |
| Oversize or slow body | response above the size cap, or stalled past the time cap |
| Allowed | a public address on an allowed port returns the expected body |
