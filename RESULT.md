Hosts: 6 of 7 reached; control refused

Probe: curl -sS -L -m 20 to each address, from the cloud seat, through the agent proxy.

| address | result |
|---|---|
| https://developers.home-assistant.io/docs/core/integration-quality-scale/ | redirected to https://contributors.home-assistant.io/core/quality-scale/, refused by the proxy (CONNECT 403) -- not reached |
| https://www.home-assistant.io/integrations/ | reached, 200, 221323 bytes |
| https://tvofi.github.io/heatpump_optimizer/ | reached, 200, 72982 bytes |
| https://securityscorecards.dev/ | reached, 200, 39202 bytes |
| https://slsa.dev/spec/v1.0/levels | reached, 200, 25626 bytes |
| https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf | reached, 200, 739891 bytes |
| https://owasp.org/www-project-top-ten/ | redirected to https://owasp.org/projects/top-ten, reached, 200, 89548 bytes |
| control: https://example.org/ | refused by the proxy (CONNECT 403, "this session's network settings don't allow this host") |

Decision input: the finders' web steps reach most public documentation hosts from the cloud seat; the Home Assistant developer docs host is refused because its redirect target is not on the allow list.
