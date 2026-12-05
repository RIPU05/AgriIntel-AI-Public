# Infrastructure candidate data dictionary

The implemented candidate contracts are `WarehouseCandidate`, `ColdStorageStatistic` and `ColdChainProjectCandidate`.

- Warehouse candidates retain source row number, original/normalized location and district, state, facility classification, optional reference date, page/printed-page locator, warnings, quality issues and review status. They intentionally omit contact-person, phone and email fields.
- Cold-storage candidates retain reference period, state/district scope, facility category, separate statistical measure, original numeric text, exact `Decimal`, original/normalized unit, category level, page/table locators, warnings, quality issues and review status.
- Project candidates retain project name/identifier when supplied, original/normalized district, category, date, original and exact cost/grant values, monetary unit, original and normalized progress status, locators, warnings, quality issues and review status.

Missing, unresolved and literal zero remain distinct. Directory rows are not verified facilities; completed projects are not operational facilities; state statistics are not district totals. Source provenance and claim identity are persisted separately from source documents.
