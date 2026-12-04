# Document extraction workflow

## Scope

The document preparation workbench is a local, read-only preview for a registered source. It
accepts a PDF, CSV or XLSX upload from a loopback client, validates the source context and file
before parsing, produces candidate records in temporary storage, compares them with persisted
claims, and discards the temporary file after the response. It does not call the import service.

## Supported capabilities

- **PDF:** the registered source-specific SFAC text layout, using the existing conservative
  numbered-row parser and page locators. Generic layouts, scanned documents and OCR are not
  supported.
- **CSV:** UTF-8 structured rows with the registered page, row, state, district, organization and
  registration-date columns.
- **XLSX:** the active worksheet with the same required columns. Formula cells are rejected;
  values are never evaluated as formulas.

Original field values, normalized candidates, extraction warnings and page/row locators remain
separate. Missing or ambiguous values remain unresolved. Normalization is a suggestion for review,
not a factual correction.

## Safety boundary

The endpoints are loopback-only, bounded by file size, row count and PDF page count. XLSX archives
are checked for unsafe paths, entry counts, uncompressed size and extreme compression ratios.
Filenames are reduced to their basename; uploads are written to a temporary generated path; URLs,
arbitrary filesystem paths, archives, public upload access and persistent document retention are
not supported. The genuine database is only queried for comparison and is never written.

## API

- `GET /api/v1/extraction/readiness`
- `POST /api/v1/extraction/preview` with multipart `source_id` and `document`

The response is explicitly `preview_only`; candidate rows are not persisted or human verified.
