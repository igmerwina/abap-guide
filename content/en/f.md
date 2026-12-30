@@ job | Operasional | Background jobs and parallel processing | 12 | Keduanya
## Classic jobs

A report plus a **variant** (saved parameters) is scheduled in `SM36` and monitored in `SM37`.

| Status | Meaning |
|---|---|
| Scheduled | Created, not yet released |
| Released | Waiting for its schedule |
| Ready | Waiting for a work process |
| Active | Running |
| Finished | Done, **not necessarily correct** |
| Canceled | Dump or error |

A job can be triggered by time, by another job finishing, or by an **event** (`SM62`, triggered from outside through `sapevt` or FM `BP_EVENT_RAISE`).

::java
A job ≈ `@Scheduled` + Spring Batch, but the schedule is managed outside the code by the operations team. `WRITE` output goes to the **spool**, `MESSAGE` messages go to the **job log**.
::end

```abap
IF sy-batch = abap_true.
  " do not show popups or an interactive ALV grid
ENDIF.
```

A job that shows "Finished" while 300 journals failed is a silent disaster. End with `MESSAGE ... TYPE 'E'` if there is a fatal failure, or send an email or alert.

## Modern jobs

In ABAP Cloud: create an **application job catalog entry** and template, and implement `if_apj_rt_exec_object` (and `if_apj_dt_exec_object` for parameters). Users schedule it themselves through the **Application Jobs** Fiori app. The latest releases simplify this interface, so check the documentation for your release.

## bgPF

The **Background Processing Framework** runs a task asynchronously after commit, like a crash-proof `@Async`:

```abap
CLASS zcl_notify_op DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_bgmc_op_single.
    METHODS constructor IMPORTING iv_loan_id TYPE string.
  PRIVATE SECTION.
    DATA mv_loan_id TYPE string.
ENDCLASS.
```

```abap
DATA(lo_proc) = cl_bgmc_process_factory=>get_default( )->create( ).
lo_proc->set_name( 'Loan notification'
       )->set_operation( NEW zcl_notify_op( '0000000001' ) ).
lo_proc->save_for_execution( ).
COMMIT WORK.
```

## Designing large jobs

1. Restartable: save progress per package.
2. Prevent two jobs running at once with a lock.
3. Commit per package, not per row and not at the very end.
4. Record start, finish, success count and failure count.

::lat A restartable job
A job processes 1 million rows and dies at 600 thousand. How do you make the next run continue?
::jawab
Add a status column to the work table. The job always reads `WHERE status = 'N'` in batches of 5,000 rows, processes them, changes the status, then commits in the same LUW. The next run automatically continues with the remaining 400 thousand.
::end

::quiz A job status of Finished means all data succeeded?
- Yes
+ Not necessarily, it only means the program did not dump
- Yes if there is no spool
> Always check the job log, application log and reconciliation figures.
::end

@@ lock | Operasional | Locks, number ranges and the application log | 14 | Keduanya
Three basic services you will use in almost every serious program.

## Lock objects

An SAP lock is a **logical lock** on the enqueue server, not a DB row lock. Created in `SE11` (the name must start with `EZ...`), after which its FMs are generated:

```abap
CALL FUNCTION 'ENQUEUE_EZLOAN'
  EXPORTING  loan_id        = lv_id
  EXCEPTIONS foreign_lock   = 1
             system_failure = 2
             OTHERS         = 3.
IF sy-subrc = 1.
  RAISE EXCEPTION NEW zcx_loan_error( reason = |Sedang diproses { sy-msgv1 }| ).
ENDIF.

" ... proses ...

CALL FUNCTION 'DEQUEUE_EZLOAN' EXPORTING loan_id = lv_id.
```

ABAP Cloud:

```abap
DATA(lo_lock) = cl_abap_lock_object_factory=>get_instance( iv_name = 'EZLOAN' ).
lo_lock->enqueue( it_parameter = VALUE #( ( name = 'LOAN_ID' value = REF #( lv_id ) ) ) ).
```

::java
Like a Redis distributed lock (Redisson). Every party has to agree to use it: a program that UPDATEs directly without enqueue can still overwrite data. Monitor and release locks in `SM12`.
::end

In RAP, `lock master` does all of this automatically.

## Number ranges

A sequential number generator, defined in `SNRO`:

```abap
CALL FUNCTION 'NUMBER_GET_NEXT'
  EXPORTING  nr_range_nr = '01'
             object      = 'ZLOAN'
  IMPORTING  number      = lv_number
  EXCEPTIONS OTHERS      = 1.
```

ABAP Cloud: `cl_numberrange_runtime=>number_get`.

- **Buffered**: fast, but numbers can be skipped. The default choice.
- **Unbuffered**: tighter, but becomes a queueing point at high volume.

FI documents must be sequential without gaps under many regulations, so do not change the buffering of object `RF_BELEG` without Finance's approval.

## Application log

A structured log viewed in `SLG1`. Create the object and subobject in `SLG0`.

```abap
" ABAP Cloud
DATA(lo_log) = cl_bali_log=>create( ).
lo_log->set_header( cl_bali_header_setter=>create(
  object = 'ZLOAN' subobject = 'POST' external_id = 'LOAN-000123' ) ).
lo_log->add_item( cl_bali_free_text_setter=>create(
  severity = if_bali_constants=>c_severity_error
  text     = 'Period not open' ) ).
cl_bali_log_db=>get_instance( )->save_log( log = lo_log ).
COMMIT WORK.
```

Classic version: `BAL_LOG_CREATE`, `BAL_LOG_MSG_ADD`, `BAL_DB_SAVE`. Many teams wrap these in a single logger class. The open source **abap-logger** library is also popular.

Fill `external_id` with the transaction ID so it can be searched. Set an expiry and clean up regularly with `SLG2`, because table `BALDAT` grows quickly.

::lat Put it together
Write the order of steps for an "approve loan" function that is safe against two concurrent users and leaves a record.
::jawab
Enqueue `loan_id` → **re-read** the status from the DB after getting the lock → validate that approval is still allowed → update → write the log → commit → dequeue. Reading before locking is a classic race condition, the same as check-then-act in Java.
::end

::quiz Does an SAP lock prevent a direct UPDATE from a program that does not enqueue?
- Yes, at database level
+ No, it is a cooperative lock
- Yes for Z tables
> The same as any distributed lock: it only helps if every party uses it.
::end

@@ tcode | Operasional | Daily support guide and T-code list | 12 | Keduanya
## Flow when an error is reported

{{D:support}}

## Interface paths

| Check | Path |
|---|---|
| `AL11`, `SM37`, Z log | File |
| `WE02`, `BD87`, `SM58` | IDoc |
| `/pimon`, `SXMB_MONI`, `SMQ1`, `SMQ2` | PI/PO |
| `/IWFND/ERROR_LOG`, `ST22` | OData |
| `SM59`, `STRUST`, `SMICM` | Outbound HTTP |
| `SRT_MONI`, `SOAMANAGER` | SOAP web services |
| `SBGRFCMON` | bgRFC |

## Developer T-codes

| T-code | Function |
|---|---|
| `SE80` | Object navigator |
| `SE38` / `SE37` / `SE24` | Report / function / class |
| `SE11` / `SE16N` | Table: definition / contents |
| `SE18` / `SE19` | BAdI definition / implementation |
| `SE10` / `STMS` | Transport |
| `SE91` / `SE93` | Message / T-code |
| `SM30` | Maintain configuration tables |
| `SPRO` | All SAP configuration |
| `ST05` / `SAT` | SQL trace / profiler |
| `SCC4` | Client settings |

## Operations T-codes

| T-code | Function |
|---|---|
| `SM36` / `SM37` | Schedule / monitor jobs |
| `SM12` / `SM13` | Locks / failed updates |
| `SM50` / `SM66` | Local / global work processes |
| `SM51` | List of app servers |
| `SP01` | Spool |
| `SU01` / `PFCG` / `SU53` | User / role / authorisation check |
| `DBACOCKPIT` | Database monitor |

Navigation tricks: `/n<tcode>` switches, `/o<tcode>` opens a new window, `/nex` logs out.

::warn
Do not change data directly in PRD through the debugger or `SE16N` edit mode, even if asked to do it quickly. Besides breaking consistency, it leaves no trace in change documents and will become an audit finding.
::end

::lat Triage practice
"Last night's journals from the loan application did not arrive." Write your first 4 checks in order.
::jawab
(1) Did the job or interface run? `SM37` or `/pimon`. (2) Is there a log? `SLG1` or table `ZFI_POST_LOG`. (3) If there is an error, read the message. A closed period (F5 201) is the main suspect at the start of a month. (4) If there is no trace at all, check the file in `AL11` or the message on the sender's side.
::end

::quiz Error "KI 235" appears during posting. What do you do?
- Debug the BAPI
+ Check whether that expense account was given a cost center
- Restart the job
> KI 235 means the account requires a CO object. It is a data problem, not a code problem.
::end

@@ devops | Operasional | Git, CI and AI for ABAP | 10 | Modern
## Git options

| Tool | Form | Good for |
|---|---|---|
| **abapGit** | Open source, serialises objects into Git | Backup, sharing, open source, learning |
| **gCTS** | Git as an official transport carrier | On-premise landscapes that want CI |
| abapGit plugin in ADT + Manage Software Components | Built into the cloud | ABAP environment in the cloud |

Even with Git, the source of truth remains the DEV system. Parallel branches are hard because an object has only one active version per system.

## Pipeline

1. The developer releases the task.
2. ATC runs automatically (blocks on priority 1).
3. ABAP Unit runs automatically.
4. Import into QAS.
5. Regression testing.
6. Approval, then import into PRD.

Tools: **SAP Cloud ALM** or **ChaRM** (Solution Manager) for the approval flow, **Project Piper** for Jenkins/GitHub Actions, and [abaplint](https://abaplint.org) for linting outside SAP.

::java
If your team is used to feature branches and PRs, replace them with: small transports, review in ADT (Compare with transport), ATC as a gate, and feature toggles through a Z configuration table or the switch framework.
::end

## AI for ABAP

- **SAP Joule for Developers**: the official assistant in ADT.
- General assistants such as Claude can help read old code, write unit tests and turn reports into classes. ADT also provides an MCP server, so an agent can work with objects on a DEV system.

Two rules: do not send production data or credentials, and always run a syntax check + ATC + unit tests. AI models quite often invent BAPI field names or APIs that do not exist.

::lat Save your practice work
Install abapGit on your practice system and push your practice package to a private repository.
::jawab
On-premise: import the report `ZABAPGIT_STANDALONE` from the abapGit site, run it, create an online repository, pick the package, stage, commit. On the cloud trial, use the abapGit plugin for ADT. Make sure company policy allows it before pushing office code outside.
::end

::quiz Why are feature branches hard in classic ABAP?
- Git does not support ABAP
+ An object has only one active version on the shared DEV system
- Transports are too small
> Unless every developer has their own system, changes always meet in DEV.
::end

@@ capstone | Penutup | Final project: loan journal interface | 30 | Keduanya
Put it all together. Build a mini system that receives journals from a loan application through two paths: API and file.

## Requirements

1. A microservice sends journals through an OData Web API. There is also a daily CSV file as a fallback path.
2. Every journal has a unique `externalId`. Resending must not create a duplicate journal.
3. Unbalanced journals, invalid accounts or closed periods are rejected with a clear message.
4. Finance can see the status and reprocess failures from Fiori.
5. A daily reconciliation report.

## Stages

The big picture first:

{{D:capstone}}

| Stage | Result | Related chapter |
|---|---|---|
| 1. Data | Header, item and log tables | Data Dictionary |
| 2. Model | CDS root + child, projection | CDS, RAP |
| 3. Behavior | Create by API, balance validation, `repost` action | Advanced RAP |
| 4. Posting | `ZIF_JOURNAL_POSTER` + implementation | GL posting |
| 5. File | Reader + parser + job | AL11, File to journal, Job |
| 6. API | Web API service binding, test from Spring Boot | OData |
| 7. UI | Fiori Elements list report | OData, Advanced CDS |
| 8. Quality | Unit tests for parser and validation, clean ATC | Test |
| 9. Operations | Application log, alerts, reconciliation | Locks and logs, Safe posting |

## Design decisions you must answer yourself

- Post directly on create (synchronous), or queue it and let a job process it? What does that mean for the sender when the period is closed?
- Who commits?
- What happens if the posting succeeds but the response to the sender is lost?
- What clean core level is the final result?

::java
For comparison, first draw the architecture as if everything were Spring Boot. Then replace each component with its SAP equivalent one by one. The parts with no direct equivalent (LUW, enqueue, transport) are the ones to watch.
::end

::lat Do stages 1 to 4
Build it in the `$TMP` package or the trial. The cloud trial has no FI module, so replace the poster with a mock implementation that returns a random number.
::jawab
This is why the `ZIF_JOURNAL_POSTER` interface matters: 90% of the system can be built and tested without FI. When you move to the system at work, you only write one implementation class. Done criterion: send the same `externalId` twice and get the same document number.
::end

::lat Test the failures
Run these scenarios: (1) a parallel duplicate send, (2) a non-zero total, (3) cut the connection after posting, (4) a file with one broken line, (5) two jobs at once.
::jawab
Expected results: (1) one succeeds, the other gets the same number or a locked message. (2) rejected before touching FI. (3) the retry returns the old number. (4) only that journal fails. (5) the second job stops with a clear message.
::end

::quiz Where should the commit happen on the RAP API path?
- In ZCL_JOURNAL_POSTER
+ By the RAP framework
- In the service binding
> In RAP, do not commit yourself. On the file path, the orchestrator or job commits.
::end

@@ kamus | Penutup | Java to ABAP dictionary and next steps | 10 | Konsep
## Quick dictionary

| Java / Spring | ABAP / SAP |
|---|---|
| `List`, `Map` | Standard or hashed internal table |
| `stream().map()` | `VALUE #( FOR ... )` |
| `Optional` | `OPTIONAL`, `IS INITIAL` |
| `BigDecimal` | `TYPE p`, `decfloat34` |
| `try/catch` | `TRY ... CATCH ... ENDTRY` |
| `@Entity` | DDIC table + CDS |
| `@Transactional` | SAP LUW, RAP save sequence |
| `@RestController` | Service definition + binding |
| `@Scheduled` | `SM36`, application job |
| `@Async` | bgPF, aRFC |
| `@Cacheable` | Table buffering, shared memory |
| `@PreAuthorize` | `AUTHORITY-CHECK`, DCL |
| `application.yml` | `SPRO`, Z tables, `TVARVC` |
| `messages.properties` | Message class `SE91` |
| SLF4J + Kibana | Application log `SLG1` |
| JUnit, Mockito | ABAP Unit, test doubles |
| SonarQube | ATC |
| Flyway | DDIC table activation |
| Maven | None. Packages + transports |
| Git + CI/CD | Transport request + STMS |
| Kafka | Event Mesh, IDoc, qRFC |
| Apache Camel | PI/PO, Cloud Integration |
| Redis lock | Enqueue `SM12` |
| Thread dump | `SM50` |
| Truststore | `STRUST` |

## A 10-week study plan

Assuming about 5 hours a week.

| Week | Focus |
|---|---|
| 1-2 | Foundations: syntax, DDIC, internal tables, SQL |
| 3 | OOP, exceptions, LUW, reading classic code |
| 4 | HANA, CDS |
| 5-6 | RAP, EML, OData, tests |
| 7 | Accounting and GL posting |
| 8 | Files, IDoc, HTTP |
| 9 | PI/PO and Integration Suite |
| 10 | Operations and the final project |

If work at the office is already waiting, change the order: Foundations → Finance → Files/PIPO → then RAP.

## Official sources

- [SAP Learning](https://learning.sap.com): free ABAP Cloud learning journeys.
- [ABAP Keyword Documentation](https://help.sap.com/doc/abapdocu_latest_index_htm/latest/en-US/index.htm): language reference.
- [ABAP Cheat Sheets](https://github.com/SAP-samples/abap-cheat-sheets): ready-to-run examples.
- [RAP Workshops](https://github.com/SAP-samples/abap-platform-rap-workshops): step-by-step RAP exercises.
- [Clean ABAP](https://github.com/SAP/styleguides): coding style.
- [Cloudification Repository](https://sap.github.io/abap-atc-cr-cv-s4hc/): find replacements for old objects.
- [SAP Business Accelerator Hub](https://api.sap.com): API and event catalogue.

## If you want to get certified

Look for the **SAP Certified - Back-End Developer - ABAP Cloud** path on SAP Learning. Exam names and formats change often, so check the official page before registering.

::lat Self test
Without opening any chapter, explain in 3 minutes: the journey of one journal from a `POST` in Spring Boot until it is visible in `FB03`, including the commit point and where the logs are.
::jawab
Answer outline: REST → PI/PO or Web API → inbound proxy/RAP → lock and check `external_id` → validation → BAPI or `I_JournalEntryTP` → write log → **commit** → BKPF and ACDOCA filled → response with the document number. Trail: `/pimon`, `SXMB_MONI`, `SLG1`, log table, `FB03`. If you can explain this fluently, you are ready to own a real interface.
::end

::quiz What is the target for new code on S/4HANA 2022 and later?
- Reports with FORM
+ CDS + RAP in ABAP Cloud style (level A)
- Modifying standard programs
> The classic ways still have to be read and maintained, but new code is steered to clean core level A.
::end
