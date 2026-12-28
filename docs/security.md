# Security and privacy notes

- Journey payloads reject unknown fields and validate text lengths, dates, distances, passenger counts, currency codes, and non-negative decimal expense values.
- SQLite statements use bound parameters. User-controlled filter text is never interpolated into SQL values.
- Repository mutations and corresponding audit events share a transaction.
- CSV text values beginning with spreadsheet formula characters are prefixed with an apostrophe on export to reduce formula-injection risk when opened in spreadsheet software.
- System-managed journey identifiers and creation timestamps cannot be supplied when creating records.
- Do not store precise home/work addresses, personal identifiers, or credentials unless the deployment has an explicit lawful purpose and suitable access controls.
- SQLite files and backups must be protected with operating-system permissions and encrypted storage where appropriate.
- No authentication, authorization, encryption-at-rest feature, external fare provider, or public HTTP endpoint is included in this release. Do not expose the local database or CLI as a network service without additional controls.
