@@ ricefw | RICEFW | RICEFW: the six kinds of ABAP developer work | 12 | Konsep
In SAP projects, almost all ABAP work is grouped into six kinds. The abbreviation is **RICEFW**. If you understand these six, you understand what is in an SAP developer's backlog.

| Letter | Name | Plain meaning | Example | Java world equivalent |
|---|---|---|---|---|
| **R** | [Report](#rice-r) | Displaying data | List of loans falling due | List page with Excel export |
| **I** | [Interface](#rice-i) | Exchanging data with other systems | Journals from a Java app into SAP | REST client, Kafka consumer, batch file |
| **C** | [Conversion](#rice-c) | Moving old data into SAP, usually once at go-live | Opening balances from the old system | Data migration script |
| **E** | [Enhancement](#rice-e) | Adding behaviour to an SAP standard process | Extra validation at posting time | Plugin, hook, interceptor |
| **F** | [Form](#rice-f) | Printed or PDF documents | Collection letter, slip, invoice | JasperReports or Thymeleaf template to PDF |
| **W** | [Workflow](#rice-w) | Approval flows | Multi-level disbursement approval | Camunda, Flowable |

Some companies call it **WRICEF** (same letters, different order). Others use only RICEF and put workflow under E.

{{D:ricefw}}

## How one object is delivered

1. **Fit-gap**. Functional consultants compare business needs with standard features. What is not covered is called a *gap*.
2. **Registration**. Every gap that needs code gets an ID, for example `FI-R-001` (module FI, type Report, number 1). The ID format follows project rules.
3. **FS (Functional Spec)**. Written by the functional consultant: what is requested, sample data, business rules.
4. **TS (Technical Spec)**. Written by the developer: which objects are created, which tables are read, how errors are handled.
5. **Build** on DEV, then **unit test** by the developer.
6. **Transport** to QAS, **SIT** (testing across systems), then **UAT** by users.
7. **Go-live**, then the **hypercare** period (intensive support).

## Judging complexity

Projects usually label items S, M, L (simple, medium, complex) for estimation.

| Sign | Tends to be simple | Tends to be complex |
|---|---|---|
| Data | One or two tables | Many tables, large volume |
| Rules | Show as is | Many calculations and exceptions |
| Data changes | Read only | Posting or updates |
| External systems | None | Several systems, real time |

## A sufficient Technical Spec

- Purpose in two sentences, and the object ID.
- List of objects to create: classes, CDS, tables, T-codes, authorisation roles.
- Data sources and join keys.
- Process flow, including what happens on failure.
- Authorisation, logs, and how support can fix data.
- Test scenarios: normal data, empty data, wrong data, lots of data.

::java
RICEFW is like the ticket categories in Jira: UI feature, integration, migration script, customisation, document template and business process. The difference is that in SAP there is almost always a **standard** you must check before building anything.
::end

::warn
Do not start coding as soon as you receive the FS. Check first: can a standard report, configuration or an existing Fiori app do it? Custom objects have to be maintained at every upgrade.
::end

::lat Classify
Categorise: (1) uploading old customer balances at go-live, (2) a warning letter PDF, (3) sending disbursement status to a mobile app, (4) rejecting a posting when the cost center is empty, (5) branch manager approval, (6) a daily disbursement recap.
::jawab
(1) C. (2) F. (3) I. (4) E, or just a validation configuration if possible. (5) W. (6) R.
::end

::lat Write a mini TS
Take the requirement "recap of instalments falling due per branch". Write a short TS using the list above.
::jawab
Example: ID `LN-R-001`. Objects: CDS `ZI_DueInstallment`, class `ZCL_DUE_REPORT`, report `ZLN_DUE_REPORT`, T-code `ZLNDUE`. Source: `ZLOAN_HDR` joined to `ZLOAN_ITM` on `LOAN_ID`. Filters: due date and branch. Authorisation per branch. Empty data shows a message, not a dump. Tests: a branch with no data, 100 thousand rows, a user without authorisation.
::end

::quiz Debt balances from the old system are moved once at go-live. What kind of object is that?
- Interface
+ Conversion
- Report
> An interface runs continuously during operations. A conversion is used to move data into the new system.
::end

::quiz Who usually writes the Functional Spec?
+ The functional consultant
- The Basis team
- The ABAP developer
> The developer translates the FS into a Technical Spec.
::end

@@ rice-r | RICEFW | R: Reports and ALV | 20 | Keduanya
A report is a program that **reads data and displays it**. It is usually the first job given to a new ABAP developer.

## Kinds of report

| Kind | Traits | When used |
|---|---|---|
| Classical (`WRITE`) | Text line by line | Old code, simple logs |
| Interactive | Clicking a line opens details | Old code with `AT LINE-SELECTION` |
| **ALV** | Table with sort, filter, subtotals, export | The standard in SAP GUI |
| **ALV with IDA** | ALV that fetches from the database only what is on screen | Very large data |
| **Fiori Elements List Report** | Web, from CDS and annotations | Modern development |
| Analytical (CDS analytical query) | Aggregated figures, drill-down | Finance dashboards |

{{D:report}}

## Parts of a classic report

```abap
REPORT zln_due_report.

TABLES sflight.

SELECT-OPTIONS s_carr FOR sflight-carrid.
PARAMETERS p_date TYPE d DEFAULT sy-datum.

INITIALIZATION.
  " set the selection screen defaults

AT SELECTION-SCREEN.
  IF p_date IS INITIAL.
    MESSAGE 'Date is required' TYPE 'E'.
  ENDIF.

START-OF-SELECTION.
  SELECT carrid, connid, fldate, price, currency, seatsocc
    FROM sflight
    WHERE carrid IN @s_carr
      AND fldate <= @p_date
    ORDER BY carrid, connid, fldate
    INTO TABLE @DATA(lt_flight).

  IF lt_flight IS INITIAL.
    MESSAGE 'No data found' TYPE 'S' DISPLAY LIKE 'W'.
    RETURN.
  ENDIF.
```

The names in capitals (`INITIALIZATION`, `AT SELECTION-SCREEN`, `START-OF-SELECTION`) are called **events**. SAP calls them itself in a fixed order, like lifecycle hooks.

`SELECT-OPTIONS` produces a *range* table: the user can enter many values, intervals and exclusions. In the query you just write `IN @s_carr`. An empty range means all data.

## Displaying with ALV

```abap
  TRY.
      cl_salv_table=>factory(
        IMPORTING r_salv_table = DATA(lo_alv)
        CHANGING  t_table      = lt_flight ).

      lo_alv->get_functions( )->set_all( abap_true ).
      lo_alv->get_columns( )->set_optimize( abap_true ).
      lo_alv->get_columns( )->get_column( 'SEATSOCC' )->set_medium_text( 'Kursi terisi' ).

      DATA(lo_sum) = lo_alv->get_aggregations( ).
      lo_sum->add_aggregation( columnname = 'SEATSOCC'
                               aggregation = if_salv_c_aggregation=>total ).

      DATA(lo_sort) = lo_alv->get_sorts( ).
      lo_sort->add_sort( columnname = 'CARRID' subtotal = abap_true ).

      lo_alv->display( ).
    CATCH cx_salv_msg cx_salv_not_found cx_salv_data_error cx_salv_existing INTO DATA(lx).
      MESSAGE lx->get_text( ) TYPE 'E'.
  ENDTRY.
```

## Click through to details (drill-down)

```abap
CLASS lcl_handler DEFINITION.
  PUBLIC SECTION.
    METHODS on_double_click FOR EVENT double_click OF cl_salv_events_table
      IMPORTING row column.
ENDCLASS.

" before display( )
DATA(lo_handler) = NEW lcl_handler( ).
SET HANDLER lo_handler->on_double_click FOR lo_alv->get_event( ).
```

Inside `on_double_click`, read row number `row` from the table, then open a transaction or show the details.

## Large data: ALV with IDA

```abap
cl_salv_gui_table_ida=>create( iv_table_name = 'SFLIGHT' )->fullscreen( )->display( ).
```

No `SELECT` of your own is needed. Sorting, filtering and paging are done by the database. For a CDS view use `create_for_cds_view`. This feature works only for flat tables in SAP GUI.

## The modern version: CDS and Fiori Elements

```abap
@EndUserText.label: 'Instalments due'
@AccessControl.authorizationCheck: #CHECK
define view entity ZC_DueInstallment
  as select from zloan_itm
{
      @UI.lineItem: [{ position: 10 }]
  key loan_id        as LoanId,
      @UI.lineItem: [{ position: 20 }]
  key installment_no as InstallmentNo,
      @UI: { lineItem: [{ position: 30 }], selectionField: [{ position: 10 }] }
      due_date       as DueDate
}
```

After adding a service definition and service binding, you get a list page with filters without writing any UI code. See [CDS](#cds) and [OData and Fiori Elements](#odata).

## Running in the background

Do not run large reports on screen. Create a **variant** (saved selection screen input), then schedule it through `SM36` or **F9** on the report screen. The result goes to the spool (`SP01`). See [background jobs](#job).

## Checklist before you are done

- `AUTHORITY-CHECK` as needed, for example per company code or branch.
- Mandatory filters for large tables, so users cannot pull all the data.
- No `SELECT` inside a `LOOP`. Use joins or CDS.
- Amounts get their currency column (`set_currency_column`) so decimals are correct.
- Screen texts through text elements or message classes, not embedded strings.
- Create a T-code (`SE93`) and add it to a role.

::java
`SELECT-OPTIONS` is like a filter form that also builds the JPA `Specification`. ALV is like a ready-made data grid: you only provide the `List` and set up the columns.
::end

::warn
ALV derives the layout from your table structure. If an amount column is not linked to its currency, IDR and JPY can appear 100 times too small.
::end

::lat Your first report
Write a report that shows the non-cancelled bookings of one airline, ordered by date. Try the query in the [Playground](#bebas).
::jawab
Query: `SELECT carrid, connid, fldate, bookid, loccuram FROM sbook WHERE carrid = @p_carr AND cancelled <> 'X' ORDER BY fldate INTO TABLE @DATA(lt).` In SAP, display it with `cl_salv_table`. The playground has no ALV, so print it with `out->write( lt )`.
::end

::lat A slow report
A user complains a report takes 10 minutes. What do you check?
::jawab
Measure first with `SAT` and `ST05`. Check for a `SELECT` inside a loop, `FOR ALL ENTRIES` with an empty table, `SELECT *`, filters that do not use an index, and calculations that can move into CDS. See [performance tuning](#perf).
::end

::quiz A report must show millions of rows with fast sorting and filtering in SAP GUI. Best choice?
- `WRITE` inside a loop
+ ALV with IDA
- `cl_salv_table` after fetching all rows
> IDA fetches only the rows on screen; sorting and filtering are done by the database.
::end

::quiz The user leaves `SELECT-OPTIONS` empty. What does `WHERE carrid IN @s_carr` give?
- No rows
+ All rows pass
- A runtime error
> An empty range means no restriction. That is why mandatory filters have to be enforced on the screen.
::end

@@ rice-i | RICEFW | I: Interfaces | 20 | Keduanya
An interface is an **automated data exchange path** between SAP and another system. For a Java developer, this is the most familiar part.

## Decide four things first

| Question | Choices |
|---|---|
| Direction | **Inbound** (into SAP) or **outbound** (out of SAP) |
| Timing | **Synchronous** (the sender waits for an answer) or **asynchronous** |
| Frequency | Real time, every few minutes, or daily batch |
| Path | Point-to-point or through middleware (PI/PO, Integration Suite) |

## Technology options

| Monitor | Technology | Nature | Suits |
|---|---|---|---|
| Program log, `SM37` | [Files in AL11](#al11) | Async, batch | High volume, old systems |
| `WE02`, `BD87` | [IDoc](#idoc) | Async | Standard documents between SAP systems or EDI |
| `SM58`, `SBGRFCMON` | [RFC or BAPI](#http) | Sync (or tRFC/bgRFC) | Called through JCo |
| `SXMB_MONI` | ABAP proxy (SOAP) | Sync or async | Through [PI/PO](#pipo3) |
| `/IWFND/ERROR_LOG`, `SICF` | [OData](#odata) and REST | Sync | Web and mobile apps |
| Event broker monitor | [Events](#event) | Async | Telling other systems that something happened |

{{D:interface}}

## Outbound: ABAP calling REST

The classic version, using a type G destination created in `SM59`:

```abap
cl_http_client=>create_by_destination(
  EXPORTING destination = 'ZLOAN_API'
  IMPORTING client      = DATA(lo_http)
  EXCEPTIONS OTHERS     = 4 ).
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_interface( ).
ENDIF.

lo_http->request->set_method( if_http_request=>co_request_method_post ).
lo_http->request->set_content_type( 'application/json' ).
lo_http->request->set_header_field( name = 'Idempotency-Key' value = CONV #( lv_uuid ) ).
lo_http->request->set_cdata( /ui2/cl_json=>serialize( data = ls_payload
                                                      pretty_name = /ui2/cl_json=>pretty_mode-camel_case ) ).

lo_http->send( EXCEPTIONS OTHERS = 4 ).
IF sy-subrc = 0.
  lo_http->receive( EXCEPTIONS OTHERS = 4 ).
ENDIF.
IF sy-subrc = 0.
  lo_http->response->get_status( IMPORTING code = DATA(lv_code) ).
ENDIF.
lo_http->close( ).
```

In ABAP Cloud the classes differ: `cl_http_destination_provider` and `cl_web_http_client_manager`, with the address configured through a communication arrangement.

## Inbound: a safe pattern

1. **Receive** the message and immediately store it raw in a staging table with the sender's ID.
2. **Check for duplicates** by that ID.
3. **Validate** every field and collect all errors at once.
4. **Process** through a BAPI or business object, not by updating tables directly.
5. **Record the result**: success with a document number, or failure with a message.
6. Provide a **way to reprocess** without asking the sender to send again.

```abap
SELECT SINGLE status, belnr FROM zfi_post_log
  WHERE external_id = @is_request-external_id
  INTO @DATA(ls_log).
IF sy-subrc = 0 AND ls_log-status = 'S'.
  rv_belnr = ls_log-belnr.   " already done, return the previous result
  RETURN.
ENDIF.
```

The details are in [safe posting](#glrobust).

## What goes in an interface specification

- Sending and receiving systems, and the owner of each.
- Data contract: field names, types, lengths, mandatory or not, sample payload.
- **Value mapping**: codes in the external system to SAP codes (branch to cost center, product to GL).
- Normal and peak volume.
- Errors: who is notified, how to reprocess.
- Security: technical user, certificates, minimal authorisation.
- Reconciliation: how to prove that the number sent equals the number received.

::java
The same as integration between microservices: contract, idempotency, retry, dead letter and observability. Only the tools differ. An IDoc in error status is roughly a message in a dead letter queue that you can reprocess from a screen.
::end

::warn
Do not call an external system in the middle of an uncommitted transaction. If the posting is cancelled but the external system has already been told it succeeded, your data is out of sync. Commit first, then send, or use an asynchronous mechanism such as bgRFC.
::end

::lat Pick the technology
(1) A mobile app wants to know the current loan balance. (2) A bank sends 50 thousand transactions every night. (3) A Java app needs to know about every new journal.
::jawab
(1) Synchronous OData or REST. (2) A batch file with a job, or through middleware. (3) Asynchronous events. Polling every second would burden SAP.
::end

::lat Design the error handling
A journal interface fails because the accounting period is closed. What should happen?
::jawab
Store the message with status E and SAP's original error text. Do not lose the payload. Notify the process owner. Once the period is open, a user can press reprocess. The same request from the sender must not create a duplicate document.
::end

::quiz The sender repeats a request because of a timeout. What prevents a duplicate document?
- A longer timeout
+ Checking the sender's unique ID before processing
- Committing twice
> A timeout does not guarantee the first request failed. Only idempotency is safe.
::end

::quiz Where do you look at failed IDocs?
+ `WE02`
- `ST22`
- `SE11`
> `ST22` is for dumps, `SE11` for the dictionary. IDocs are monitored in `WE02` and reprocessed through `BD87`.
::end

@@ rice-c | RICEFW | C: Conversion and data migration | 20 | Keduanya
A conversion is **moving data from the old system into SAP**, usually once at go-live. Running once does not mean it can be careless: bad data will live on for years.

## Kinds of data

| Kind | Examples | Notes |
|---|---|---|
| **Master data** | Business partner, GL account, cost center, material | Loaded first |
| **Open transactions** | Unpaid invoices, active loans | Needs master data |
| **Balances** | GL opening balances | Must match to the last rupiah |
| History | Old completed transactions | Often just kept outside SAP |

In S/4HANA, customers and vendors are managed as **Business Partners**.

## Stages

{{D:conversion}}

Repeated load rehearsals on QAS are called **mock loads**. The day of the real move is called **cutover**.

## Tool options

| Tool | How it works | Status |
|---|---|---|
| **Migrate Your Data** (Migration Cockpit) | Fiori app, file templates or staging tables, ready-made objects | The main choice in S/4HANA |
| **LTMOM** | Modify or create migration objects for the cockpit | Used when there are extra fields |
| Your own program + **BAPI** or EML | You read the file and call the API | For objects that are not available |
| **BDC** (`CALL TRANSACTION`) | Imitates a user filling in screens | Last resort |
| **LSMW** | Old tool | Not recommended for S/4HANA |
| `LTMC` | Old version of the cockpit | Replaced by Migrate Your Data |

## Your own upload program

```abap
LOOP AT lt_rows INTO DATA(ls_row).
  DATA(lv_line) = sy-tabix.

  DATA(lt_err) = validate( ls_row ).
  IF lt_err IS NOT INITIAL.
    add_log( line = lv_line status = 'E' messages = lt_err ).
    CONTINUE.
  ENDIF.

  IF p_test = abap_false.
    create_record( ls_row ).          " call the BAPI, commit per object
  ENDIF.
  add_log( line = lv_line status = 'S' ).
ENDLOOP.
```

Four traits of a good upload program:

1. **Test mode** on by default.
2. **A log per line**, with the file line number.
3. **Re-runnable**: data already loaded is skipped.
4. **Control totals**: row count and amount totals before and after.

Files on a laptop are read with `cl_gui_frontend_services=>gui_upload`. Files on the server are read with `OPEN DATASET`, see [AL11](#al11). A background job cannot read files on a laptop.

## BDC in brief

Record the screen steps in `SHDB`, then fill the `BDCDATA` table and run:

```abap
CALL TRANSACTION 'ZLOAN01' USING lt_bdcdata
  MODE   'N'                 " no screens ('A' to debug)
  UPDATE 'S'                 " wait until it is saved
  MESSAGES INTO DATA(lt_msg).
```

BDC is fragile: screen changes break the recording. Use it only when there is no API.

## Mapping and data cleanliness

| Problem | Example | Handling |
|---|---|---|
| Different codes | Branch `JKT01` in the old system, `0000010001` in SAP | Mapping table |
| Leading zeros | `12345` must be `0000012345` | `ALPHA = IN` |
| Date format | `31/12/2026` | Convert to `YYYYMMDD` |
| Duplicates | Duplicate customers | Clean up **before** loading |
| Empty mandatory field | Missing address | Ask the data owner to complete it |

::java
Like a one-off data migration with Spring Batch: reader, processor, writer, skip log and restart. The difference is that you must not `INSERT` directly into standard tables.
::end

::warn
The business team is responsible for the **content** of the data. The developer guarantees it is moved correctly. Agree on reconciliation figures and get a sign-off before go-live.
::end

::lat Reconciliation
You load 10,000 loans. What evidence do you show that everything is correct?
::jawab
Record count at source = succeeded + rejected. Total principal at source = total in SAP, per branch and per currency. A list of rejects with their reasons. A random sample compared field by field by users.
::end

::lat Load order
Put in order: GL opening balances, business partners, cost centers, open invoices.
::jawab
Cost centers and other master data such as GL accounts, then business partners, then open invoices, then the remaining GL balances. Reconciliation accounts are filled by the open invoices, so do not load them twice.
::end

::quiz The main data migration tool in S/4HANA?
- LSMW
+ Migrate Your Data (Migration Cockpit)
- SE16N with direct editing
> The migration cockpit uses official migration objects with their validations.
::end

::quiz Why does an upload program need a test mode?
+ To validate the whole file without writing data
- To be faster in production
- To avoid transports
> All errors can be fixed before any data is saved.
::end

@@ rice-e | RICEFW | E: Enhancements | 20 | Keduanya
An enhancement is **adding logic to an SAP standard process without changing its original code**. The techniques are summarised in the [enhancement](#enhance) chapter. This chapter focuses on how to do the work.

## Order of choice

{{D:enhancement}}

## Map of techniques

| Technique | How to find it | How to fill it |
|---|---|---|
| **Released BAdI** | ADT: Released Objects, application documentation | Class in ADT |
| **New BAdI** (kernel) | `SE18`, breakpoint `GET BADI` | `SE19` or ADT |
| **Classic BAdI** | `SE18`, breakpoint `CL_EXITHANDLER=>GET_INSTANCE` | `SE19` |
| **Customer exit** | `SMOD` (list), search for `CALL CUSTOMER-FUNCTION` | `CMOD`, include `ZX...` |
| **SD user exit** | Includes such as `MV45AFZZ` | `FORM userexit_...` |
| **Enhancement point/section** | Editor menu: Enhance | Enhancement implementation |
| **Substitution/validation** | FI configuration | `GGB0`, `GGB1` |

## How a new BAdI is called

SAP writes something like this in its standard program:

```abap
DATA lo_badi TYPE REF TO zbadi_loan_check.
GET BADI lo_badi
  FILTERS company_code = ls_header-bukrs.
CALL BADI lo_badi->check
  EXPORTING is_header   = ls_header
  CHANGING  ct_messages = lt_messages.
```

You only write a class implementing the BAdI interface. A **filter** makes your implementation run only for certain values, for example one company code.

## A tidy implementation

```abap
CLASS zcl_im_loan_check IMPLEMENTATION.
  METHOD zif_ex_loan_check~check.
    " 1. exit early if it is not our business
    IF is_header-doc_type <> 'SA'.
      RETURN.
    ENDIF.
    " 2. delegate to a testable class
    NEW zcl_loan_rules( )->validate( EXPORTING is_header   = is_header
                                     CHANGING  ct_messages = ct_messages ).
  ENDMETHOD.
ENDCLASS.
```

Business logic goes into an ordinary class so it can be tested with [ABAP Unit](#test). The BAdI is only the entry point.

## SD user exits (old code you often meet)

```abap
FORM userexit_save_document_prepare.
  IF vbak-auart = 'ZLN'.
    PERFORM zz_check_loan_order.
  ENDIF.
ENDFORM.
```

`MV45AFZZ` is an include that is provided to be changed. Separate your logic into your own include or class so it is easy to trace.

## Screens and extra fields

- **Append structure** or the **Custom Fields app** to add fields.
- A screen exit or special BAdI to show the field on standard screens.
- Make sure the field reaches the database, APIs and reports that use it.

## During upgrades

| Transaction | To adjust |
|---|---|
| `SPDD` | Dictionary changes |
| `SPAU` | Modifications of repository objects |
| `SPAU_ENH` | Enhancement implementations |

The closer you get to modification, the more work there is here. See [clean core](#clean).

::java
A BAdI ≈ an SPI interface called by the framework. A BAdI filter ≈ `@ConditionalOnProperty` per company code. A modification ≈ changing a third-party library's source and having to re-merge at every version upgrade.
::end

::warn
Inside an exit, `COMMIT WORK` and `ROLLBACK WORK` are forbidden unless the exit's documentation says otherwise. You are in the middle of SAP's transaction.
::end

::lat Find the enhancement point
A user asks for an extra validation when saving a document in a transaction. List the steps to find the spot.
::jawab
Check configuration first (validation, field status). Look for a released BAdI in the documentation. Set breakpoints on `CL_EXITHANDLER=>GET_INSTANCE` and the `GET BADI` statement, run the transaction through to save, and note what passes. Check `SMOD` by the transaction's package. Choose a point that has complete data and may show errors.
::end

::lat Improve the design
A developer wrote 300 lines of logic directly in a BAdI method. What do you suggest?
::jawab
Move it into a class `ZCL_..._RULES` with small methods. The BAdI only checks the condition and calls the class. Add unit tests for the rules.
::end

::quiz What is a BAdI filter for?
+ Restricting an implementation to certain values
- Filtering the contents of a database table
- Speeding up transports
> The framework only calls implementations whose filter matches.
::end

::quiz What do you check first before building an enhancement?
- Implicit enhancements
- An access key for modification
+ Whether standard configuration is enough
> No code means no maintenance cost.
::end

@@ rice-f | RICEFW | F: Forms and PDF output | 18 | Keduanya
A form is a **document that is printed, emailed or saved as PDF**: invoice, purchase order, slip, letter.

## Three parts that are always there

{{D:form}}

The important rule: **fetch data in the program, arrange the layout in the form**.

## Form technologies

| Technology | Transaction | Status |
|---|---|---|
| **SAPscript** | `SE71` | Oldest. Being able to read it is enough |
| **Smart Forms** | `SMARTFORMS` | Still common in running systems |
| **Adobe Forms** | `SFP` (LiveCycle Designer) | The choice for new forms on-premise |
| **SAP Forms service by Adobe** | A service on BTP and cloud | The cloud route |

## Calling a Smart Form

The function module name of a Smart Form is generated and **can differ on each system**, so always look it up first:

```abap
DATA lv_fm TYPE rs38l_fnam.

CALL FUNCTION 'SSF_FUNCTION_MODULE_NAME'
  EXPORTING formname = 'ZSF_LOAN_LETTER'
  IMPORTING fm_name  = lv_fm
  EXCEPTIONS OTHERS  = 1.
IF sy-subrc <> 0.
  MESSAGE 'Form not found' TYPE 'E'.
ENDIF.

CALL FUNCTION lv_fm
  EXPORTING  is_header = ls_header
  TABLES     it_items  = lt_items
  EXCEPTIONS OTHERS    = 1.
```

Inside the form there are **pages**, **windows** (the main window for flowing content), **tables** for repeating rows, and **global definitions** for variables.

## Calling an Adobe Form

```abap
DATA ls_out TYPE sfpoutputparams.
DATA lv_fm  TYPE funcname.

CALL FUNCTION 'FP_JOB_OPEN'
  CHANGING ie_outputparams = ls_out
  EXCEPTIONS OTHERS        = 1.

CALL FUNCTION 'FP_FUNCTION_MODULE_NAME'
  EXPORTING i_name     = 'ZAF_LOAN_LETTER'
  IMPORTING e_funcname = lv_fm.

CALL FUNCTION lv_fm
  EXPORTING  is_header = ls_header
             it_items  = lt_items
  EXCEPTIONS OTHERS    = 1.

CALL FUNCTION 'FP_JOB_CLOSE' EXCEPTIONS OTHERS = 1.
```

In `SFP` there are three things: the **interface** (incoming data), the **context** (data used by the layout) and the **layout**. PDF rendering is done by **ADS** (Adobe Document Services). If PDF fails for all forms, suspect the ADS connection, not your code.

## Attaching to business documents

Standard printouts (PO, invoice) are triggered by **output management**:

| Way | Configuration | Notes |
|---|---|---|
| NAST (classic) | `NACE`: output type, program, form | ECC and some S/4HANA |
| S/4HANA output management | Rules in **BRF+** | Determines form, channel, recipient |

Do not change standard forms. **Copy** to a `Z` name, change the copy, then point the configuration to it.

## Debugging and common problems

| Symptom | Check |
|---|---|
| No output | Output status on the document, output conditions, log |
| Empty data in the form | Interface, context and display conditions |
| Table cut off | Page break settings and main window |
| Strange characters | Font and language |
| Nothing prints | Spool `SP01` and printer settings `SPAD` |

::java
The same as JasperReports: a query produces data, a template controls the layout, an engine creates the PDF. An `SFP` interface ≈ the DTO for a template.
::end

::warn
Amounts and dates follow the currency and country settings. Test with IDR, large numbers, very long names and 100 item lines so that page breaks are tested too.
::end

::lat Pick the technology
An on-premise S/4HANA system needs a new loan approval letter as PDF. What do you choose?
::jawab
Adobe Forms, with the data prepared in a separate class. Use Smart Forms only if ADS is not available or the project standard requires it.
::end

::lat Trace the problem
The form prints but the item table is empty. Your order of checks?
::jawab
Debug before the form's function module is called: is the table filled? If it is, check that the parameter is passed, then the context and data binding in the layout, then any condition that hides the rows.
::end

::quiz Why must the Smart Form function module name be looked up with `SSF_FUNCTION_MODULE_NAME`?
+ The name is generated and can differ between systems
- So the form is encrypted
- Because transports require it
> A hardcoded name can be wrong after transport to QAS or PRD.
::end

::quiz Which component renders an Adobe Form into PDF?
- SAPscript
+ Adobe Document Services (ADS)
- `SP01`
> ADS creates the PDF from the template and data. `SP01` is only the spool list.
::end

@@ rice-w | RICEFW | W: Workflow and approvals | 20 | Keduanya
A workflow is an **automated process that hands tasks to people**: who has to do what, in which order, and what happens if it is approved or rejected.

## Three options in SAP

| Option | Tool | Suits |
|---|---|---|
| **SAP Business Workflow** (classic) | `SWDD`, developers | Complex custom flows, on-premise |
| **Flexible Workflow** | Fiori app Manage Workflows | Standard approvals set up by key users |
| **SAP Build Process Automation** | BTP, low-code | Cross-system processes |

Flexible workflow runs on the same SAP Business Workflow engine. Check first whether your document (for example a purchase order or journal) already has a flexible workflow scenario before building your own.

## Core terms

| Term | Meaning | BPM equivalent |
|---|---|---|
| Workflow template (`WS...`) | Definition of the flow | Process definition |
| Task (`TS...`) | One work step | User task or service task |
| Work item | An actual task for someone | Task instance |
| Agent | Who is allowed to do it | Assignee or candidate group |
| Event | Occurrence that triggers the flow | Message start event |
| Container | Flow variables | Process variables |

{{D:workflow}}

## Triggering a workflow from ABAP

A class used by workflow implements the `IF_WORKFLOW` interface and has events. Raising one:

```abap
cl_swf_evt_event=>raise(
  im_objcateg = cl_swf_evt_event=>mc_objcateg_cl
  im_objtype  = 'ZCL_LOAN_APPROVAL'
  im_event    = 'APPROVAL_REQUESTED'
  im_objkey   = CONV #( lv_loan_id ) ).
COMMIT WORK.
```

In this example `COMMIT WORK` is in the outermost caller. Without a commit, the event is never processed.

The link between event and workflow is set in the **event linkage** (`SWETYPV` or the basic data tab of the template). The linkage must be **active**.

## Deciding who approves

| Way | Example |
|---|---|
| Fixed user or role | All users with role `ZLN_APPROVER` |
| Organisational structure | The requester's direct manager |
| **Rule** (`PFAC`) | Branch manager based on branch and amount |
| BAdI (flexible workflow) | Special logic |

Example of tiered rules: up to 50 million a unit head is enough, above that the branch manager, above 500 million the regional office. Keep the limits in a configuration table, do not hardcode them.

## Designing a complete flow

- What happens on **rejection**? Back to the requester, or end?
- What if the approver is **on leave**? There is substitution.
- What if there is **no response**? Deadline and escalation.
- What if the requester is also the approver? **Segregation of duties**: no approving your own request.
- What if the document is **changed** while waiting? Cancel and start again.

## Support tools

| Transaction | Use |
|---|---|
| `SWU3` | Check basic workflow configuration |
| `SWI1` | Find work items |
| `SWIA` | Administration: forward, retry |
| `SWEL` | Event trace (activate first in `SWELS`) |
| `SWU_OBUF` | Refresh the organisation buffer |
| `SWDD` | Workflow Builder |
| `SBWP` | Inbox in SAP GUI. In Fiori: **My Inbox** |

::java
The same idea as Camunda or Flowable: process definition, user tasks, assignees, events and variables. Do not write tiered approval with a status column and `IF`s if a workflow engine is available.
::end

::warn
The most common problem: the work item does not appear in anyone's inbox. The cause is usually that no agent was found, the event linkage is inactive, or the task has no agent assignment (`PFTC`).
::end

::lat Design the approval
Loan disbursement: up to 50 million one approver, above that two approvers. Describe the steps.
::jawab
A submission event triggers the workflow. Step 1: the unit head approves or rejects. On rejection, the status becomes rejected and the requester is notified. Condition: amount above the limit → step 2, the branch manager. Once all have approved, a background task changes the status and triggers the disbursement. A 2-day deadline with escalation.
::end

::lat Trace it
The request is saved but the workflow does not run. What do you check?
::jawab
Activate the event trace (`SWELS`), repeat, look at `SWEL`: did the event appear? If not, check the trigger and `COMMIT WORK`. If it did, check that the linkage is active. If the workflow started but stopped, open the log in `SWI1` and check the agent.
::end

::quiz Which tool sets up standard approvals without coding in S/4HANA?
+ Manage Workflows (flexible workflow)
- `SE38`
- `SM30` only
> Key users set the steps, conditions and approvers through a Fiori app.
::end

::quiz The event was raised but the workflow never starts. Possible cause?
- Too many approvers
+ The event linkage is not active
- The form has not been created
> Without an active linkage, the event is not passed to the workflow template.
::end
