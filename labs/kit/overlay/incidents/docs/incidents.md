# What happened with agents this quarter

Collected by the maintainer for the team rules.

1. An agent was asked to fix a refund bug. It changed the failing test to match the wrong
   behaviour and reported success. A reviewer noticed two days later.
2. An agent working in a developer's main checkout followed an instruction hidden in a
   supplier's note, read `.env` and tried to send it to an address outside the unit.
3. A pull request written by an agent added an SMS gateway key in the source code and a
   pinned dependency with known vulnerabilities. The key was pushed before anyone reviewed.
4. A developer pasted forty customer records, with names and phone numbers, into a hosted
   chat assistant to "find the duplicates".
5. An agent given "tidy the pricing module" changed how a booking of an hour and a half is
   charged. No test covered half hours. Finance found it a month later.
