# Project file

One file per project, kept by the user (for example `<project>-bug-context.md`) and attached or pasted at the start of a session. Any field may be left out; a missing field is a placeholder in the report and a question to the user, never a guess.

```
# Project: Shop Portal
Domain:           Retail                              (medical, financial, ...; used for the priority)
Platforms:        Web; Android; iOS
Modules:          Orders; Customers; Products; Reports
Roles:            Sales Agent; Manager; Admin
Fixed first steps:
- Open the app
- Log in with the test account of the role under test
Default environment: Staging
Default build:      (the build under test, if fixed for a cycle)
Created By:         Ahmed (QA Engineer)
Bug ID mode:        manual
Last Bug ID:        Bug-041
Severity scale:     Critical / Major / Minor / Trivial   (only if the project uses another one)
Priority scale:     P0 / P1 / P2 / P3                    (only if the project uses another one)
Users' language:    Arabic (RTL)                        (decides how localization defects are rated)
Columns:            (only if the team's sheet or tracker uses other columns, in its order)
```

- **Modules** are the names used in the Module column; a report uses these names only, so a sheet never has the same module under two names.
- **Last Bug ID** is updated by the user, or by the report in the session; tell the user the new last ID at the end of the session so they can update the file.
- A Project Overview from the QA Agent can be pasted instead: its domain, modules and roles are read the same way.
