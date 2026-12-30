# Reading the sources - Step 1

Read this file at Step 1, after running `scripts/map_source.py` (SKILL.md, Step 1). It says what the map holds and what every source element requires before analysis starts.

## What the map writes

This writes `work/source.md` (all text), `work/structure.json` (sections
with line ranges and the IDs inside each, each ID's defining sentences, and
the embedded images) and `work/source_ids.json` (the reconciliation
baseline), and prints the size class. Run again on the same sources, it
reuses that output instead of mapping again (`--force` maps anyway). The
default ID shapes cover IDs with a
separator (`LV-BR-04`) and without one (`US01`), and ignore standards shaped
like IDs (`UTF-8`, `ISO-9001`). Check `by_prefix`: if it still caught noise or
missed the document's scheme (the script warns when it finds no ID), re-run
with `--pattern` — repeat it once per ID scheme when documents use different
schemes.

Converted documents often promote body text to headings (`## As a ...`,
`## Acceptance Criteria:`, a `Public` header on every page) and PDF text has
numbered list items that look like headings. The script treats those as body
text, so each story's section runs from its ID heading to the next real
heading; check in the section map that every story heading appears once.

**API specs and right-to-left PDFs (v6.9.6).** An OpenAPI 3 / Swagger 2 spec (`.json`;
`.yaml`/`.yml` only when PyYAML is installed) is written as markdown: one
section per operation, headed by its ID - the `operationId`, else `METHOD:/path` (no space, so traceability cells keep it whole; a
webhook is `METHOD:webhook/<name>`; a duplicate operationId gets this form too, with a warning) -
with its parameters, request body, responses and security, then the schemas and
security schemes. Those operation IDs are the source IDs (`by_prefix`: `API
operation`; listed in `api_operations`, which the generator's check reaches only through an RTM Requirement ID).
An ID inside a URL is not a source ID, unless it is the whole last path segment with no file
extension (`.../browse/PROJ-1203`). In a right-to-left PDF the
numbered headings are sections; where pdftotext reversed a number's levels
(`2.1.1.6` for `6.1.1.2`) and the heading order proves it, the title carries the
corrected number and the section keeps `number_as_extracted`; when the order is
unclear the number stays as extracted.

**Files embedded in the document are part of the source.** A Word file can
carry whole spreadsheets, CSVs and scripts inside it; in the text they appear
only as an icon, and they routinely hold the only field list, lookup list or
routing table the project has. The script extracts them to `work/embedded/`
and prints each one's sheets and sizes, with a readable `.md` dump next to
each workbook (coloured cells marked `{fill:RRGGBB}`) and the payload cut out
of an OLE package. Each dump starts with a computed profile - header row, the
distinct and repeated values of every key-like column (ID, code, number), the
rows each fill colour marks - and the repeats and colours are also printed:
a repeated key means a lookup on it is not one-to-one, and an unexplained
colour is a question (C14). **Open every one**, treat it at the
same authority rank as the document that carries it, and record it in
`meta.embedded_objects_reviewed` (`object_id`, `content`, `outcome`). An
object that is a real source also gets its own `sources` entry. Copies with
identical content are grouped for you, so a workbook embedded three times is
one object. E21 requires the record.

**Colours in the document's own Word tables** are not in the text either. The
script prints them per table and colour (row, column, cell text) and keeps them in
`structure.json` `cell_colours`; check each one (C14). First rows, full columns and
alternating bands are taken as layout and only named, in one line (`layout_colours`):
if the source gives one of those colours a meaning, read that table for it. It reads cell shading in `.docx` files
only: highlighted or coloured *words*, a colour that comes from a table style,
and colours in a PDF are seen by looking at the page.

Embedded images (ERDs, wireframes, diagrams) are not in the text. The script
extracts them to `work/images/` and lists them: **view every one** — size
says nothing about content (a logo can sit on a full-page canvas) — and
record each in `meta.images_reviewed` with what it contains and what it
changed in the analysis. EMF/WMF images are converted to PNG for you, and
many turn out to be embedded-object icons rather than diagrams; record them
as such. For PDFs the raster images are extracted with their page number;
diagrams drawn as vector graphics are not images, so also view the pages that
hold workflow charts or BPMN (the Read tool renders PDF pages when poppler is
installed; otherwise render them with PyMuPDF).

**PDF tables are read from the page, not the text.** The text layer keeps the
words of a table but not its columns, so values land under the wrong header.
The script renders every PDF page that holds a table to `work/pages/` and
lists it: read the table from the image and record the page in
`meta.images_reviewed` (E26).

**Review comments are part of the source.** In Word files they appear as
`[^cN]` markers and a closing "Review comments" section; they often hold an
answered question or an agreed change the body never received (C16).
