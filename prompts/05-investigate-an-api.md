# Investigate an API without side effects

Study the interface of <service> with its documentation and these saved answers: <files>.
Make a table: address, purpose, reads or changes, important fields, example, source.
Mark each line as documented, observed in my saved answer, or assumed.
Then write a small client with a fixed list of allowed reading requests. Everything else
raises an error. Handle: no connection, timeout, HTTP error, no JSON, missing fields.
Do not contact the real device. Test against a pretend server.
