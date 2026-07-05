# Real-world document fixtures

Anonymized production documents collected for future conformance promotion.

| Directory | Purpose |
|-----------|---------|
| `myopip/` | Medical / clinical report layouts |
| `invoices/` | Billing and invoice documents |
| `certificates/` | Certificate and credential layouts |
| `lab_reports/` | Laboratory result reports |

**Workflow:** Add anonymized `source.json` here first. Once validated, promote to `../spec-tests/` with golden IRs.

Do not wait for renderers to exist — fixtures exercise the compiler pipeline early.
