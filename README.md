# Property statements with a clear cutover path

The decision in this example is to keep statement rules in the Python service and use Infrai for the two remote operations that should remain replaceable: rendering the statement as a PDF and reading the account's metered usage. One `INFRAI_API_KEY` and the same base URL cover both calls, so the incumbent in-house renderer can be retired without moving lease logic into an HTTP integration.

## What the example decides

`statement_service.py` accepts a typed `AccountStatementRequest` containing a property, tenant, charges, maintenance requests, tenant documents, and inspection reminders. It includes every charge in the statement, marks the account `attention_required` when an inspection reminder is overdue, and produces Markdown that is sent to `pdf.generate`. The usage call is deliberately part of the returned result: the operator can see the account's metered numbers beside the document job rather than guessing from a local counter.

The small reusable boundary is `InfraiClient`. It sends `Authorization: Bearer ...`, sets an explicit method, decodes `{ok, data, error, metadata}` before interpreting the HTTP status, and retries a 429 with exponential delay while respecting `Retry-After`. Write calls accept an idempotency key in the domain request so a caller can safely repeat a submission; this sample uses that key as the PDF request's `store` value only when storage is enabled by the caller.

## Run the local decision

The focused test uses no network and proves the business choice: an overdue inspection changes the statement status and its rendered Markdown contains the reminder. Run:

```bash
python3 -m pytest -q
```

For a real request, export the key and run the entry point with the sample property data:

```bash
export INFRAI_API_KEY="your-key"
python3 src/export_statement.py
```

The script prints the PDF generation response and the usage timeseries response. The API key is read only from the environment; keep it out of source control.

## Migration sequence

1. Run the focused test and compare the generated Markdown with one in-house statement for the same account.
2. Run `export_statement.py` for a single property, then verify the returned PDF job data and account usage data in the operator log.
3. During the cutover window, keep the in-house exporter available while new requests use this service, and compare totals and reminder status.
4. After the comparison period, route all statement requests here and retain the prior exporter as the rollback target.

Rollback is a routing decision: send new statement requests back to the in-house exporter, while keeping the typed input record and the generated request output for reconciliation. No tenant data model needs to change to reverse the switch.

## API shape used here

The PDF request sends `markdown`, `page_size`, `orientation`, and `store` to `POST /v1/pdf/generate`; the account reading uses `GET /v1/account/usage/timeseries` with no body. Both calls use the same `InfraiClient`, which is configured with `base_url="https://api.infrai.cc/v1"`. A successful response is represented by the API envelope, and an envelope error is surfaced as `InfraiError` for the service caller to handle.

The example stops at the PDF job response; a production web handler would poll a returned job identifier with `GET /v1/pdf/job/get/{job_id}` before offering the finished document to a user.

## Files

`src/statement_service.py` contains the typed domain model and decision. `src/infrai_client.py` is the concise transport boundary. `src/export_statement.py` is the runnable path, and `tests/test_statement_service.py` keeps the decision deterministic.

## Production notes: Property Statement PDF Python Statement Export Property Pyth

Above is the happy path. The production checklist: The details below apply to Property Statement PDF Python Statement Export Property Pyth.

**Account & key**

**Property Statement PDF Python Statement Export Property Pyth:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Property Statement PDF Python Statement Export Property Pyth: PDF**
- **Property Statement PDF Python Statement Export Property Pyth:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
