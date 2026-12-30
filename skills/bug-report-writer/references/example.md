# A complete example

## What the user sent

> On staging, Add Order screen: logged in as sales.agent01, customer QA-Customer-01, one line with product P-100 quantity 2. I clicked Save twice quickly and two orders were created with different order numbers and the same data. No error appeared. Chrome. Happened 3 times out of 3. Test case TC-ORD-012.

Project context (from the project file): project Shop Portal, domain Retail, Web, modules Orders / Customers, roles Sales Agent / Manager, default environment Staging, Bug ID mode manual, last Bug ID Bug-041, author Ahmed (QA Engineer).

## The report

| Column | Value |
|---|---|
| Bug ID | Bug-042 |
| Title | Two orders are created when "Save" is double-clicked on the Add Order screen |
| Module | Orders |
| Severity | Major |
| Priority | P2 |
| Status | New / Open |
| Role | Sales Agent |
| Environment | Staging · Build (specify build) · Chrome (specify version) / (specify OS) |
| Test Data | User: sales.agent01<br>Customer: QA-Customer-01<br>Order line: product P-100, quantity 2 |
| Steps to Reproduce | Preconditions:<br>- Logged in as sales.agent01 (Sales Agent)<br><br>1. From the main menu, open "Orders".<br>2. Click "Add Order".<br>3. In the "Customer" field, select QA-Customer-01.<br>4. In the first order line, select product P-100.<br>5. In the "Quantity" field of that line, enter 2.<br>6. Double-click the "Save" button quickly.<br>7. Open "Orders" and look for the orders of QA-Customer-01.<br><br>Reproducibility: Always (3 of 3 attempts) |
| Expected Result | One order is created; the second click does not create another order. |
| Actual Result | Wrong data: two orders with different order numbers and the same customer, product and quantity are created. No error message is shown. |
| Attachment | Screen recording of the double click and the order list showing both orders; HAR file showing the requests sent by the two clicks. |
| References | TC-ORD-012 · (specify requirement ID) |
| Date | (specify date observed) |
| Created By | Ahmed (QA Engineer) |

## Notes (in the user's language)

- Severity Major: one submission creates a second order, so order data is wrong; ordering itself still works (click once).
- Priority P2: an ordinary double click on Save triggers it; raise to P1 if duplicate orders already reach fulfilment or are charged. The domain (Retail) does not raise it: no loss is known, the extra order can be cancelled.
- Needs confirming: the build number, the Chrome version and OS, the date observed, and the requirement the test case traces to.
- Likely cause (informational, not part of the bug): the Save button stays active while the first request is in progress.
- Retest the same on Edit Order, where the same pattern is likely.

## Why it is written this way

- Every value comes from the user's message or the project file; what is missing is a placeholder, never a guess: build, browser version, date, requirement ID.
- One action per step; the steps say where, what and with which data, and end with the reproducibility the user reported.
- The Actual Result starts with its kind ("Wrong data") and does not repeat the Expected Result.
- The Severity and Priority cells hold the value only; their reasons are in the notes and use only what is known.
