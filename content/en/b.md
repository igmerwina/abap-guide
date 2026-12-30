@@ hana | HANA dan data | HANA concepts and code pushdown | 12 | Konsep
## Why HANA is fast

- **In-memory**: the primary data lives in RAM. Disk is used for persistence and logs.
- **Column store**: data is stored by column, not by row. Summing one column over 100 million rows reads only that column.
- **Compression**: columns with repeating values (company code, currency) become very small.
- **Parallelism**: aggregation is split across many cores.

The downside: `SELECT *` is expensive because every column has to be reassembled, and updating rows one by one costs more than batching.

## Code pushdown

The old rule: "bring the data to the application server and calculate in ABAP". The HANA rule: **calculate in the database and send back only the result**.

```abap
" Old: pull 5 million rows, sum them in ABAP
SELECT * FROM zloan_itm INTO TABLE @DATA(lt_all).
LOOP AT lt_all INTO DATA(ls). lv_total += ls-interest. ENDLOOP.

" HANA: a single row travels over the network
SELECT SUM( interest ) FROM zloan_itm INTO @DATA(lv_total2).
```

Order of preference:

1. Plain **ABAP SQL**.
2. A **CDS view** if the logic is reused or needed for OData.
3. **AMDP** (SQLScript) only if the two above are not enough.

::java
Just like avoiding `findAll().stream().mapToLong()`. The difference is that in ABAP, pushdown is the expected default style, not a later optimisation.
::end

## Data model changes in S/4HANA

S/4HANA removed many aggregate tables because HANA can sum directly.

| ECC | S/4HANA |
|---|---|
| BSEG, FAGLFLEXA, COEP, ANEP, ... | One table, **ACDOCA** (Universal Journal) |
| GLT0, FAGLFLEXT (totals) | Calculated on read, available as compatibility views |
| MKPF + MSEG | **MATDOC** |
| KNA1, LFA1 maintained separately | **Business Partner** as the single entry point |
| BSIS, BSAS, BSID, BSAD, BSIK, BSAK | Views on top of BSEG |

Old code that SELECTs from `BSIS` still works thanks to the compatibility views. Code that **writes** to those tables does not.

## HANA does not guarantee order

In older databases, a `SELECT` without ORDER BY often happened to come back in primary key order. In HANA it does not. `READ TABLE ... BINARY SEARCH` after a SELECT without SORT produces wrong results at random. This is a standard finding when migrating to S/4HANA.

::lat Find the HANA problems
```abap
SELECT * FROM zloan_hdr INTO TABLE @DATA(lt).
READ TABLE lt INTO DATA(ls) WITH KEY loan_id = '0000000005' BINARY SEARCH.
```
Name two problems.
::jawab
(1) `SELECT *` without WHERE: it fetches every column and row. (2) BINARY SEARCH without a guaranteed order. Fix: `SELECT SINGLE loan_id, status FROM zloan_hdr WHERE loan_id = '0000000005' INTO @DATA(ls)`.
::end

::quiz Why does SELECT * hurt more on HANA?
- HANA does not support *
+ Data stored by column has to be reassembled into rows
- Because RAM is limited
> A column store is fastest when only a few columns are read.
::end

::quiz The main accounting journal table in S/4HANA is...
- GLT0
- BSIS
+ ACDOCA
> The Universal Journal combines FI, CO, asset and material ledger in one line item table.
::end

@@ cds | HANA dan data | CDS view entities | 18 | Modern
**CDS (Core Data Services)** views are far smarter than ordinary SQL views. In modern ABAP, CDS is the data model layer for everything: reports, OData, RAP, authorisation.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Loan'
define view entity ZI_Loan
  as select from zloan_hdr as Loan
  association [0..*] to ZI_LoanItem as _Item
    on $projection.LoanId = _Item.LoanId
{
  key Loan.loan_id        as LoanId,
      Loan.customer_name  as CustomerName,
      Loan.status         as Status,

      case Loan.status
        when 'A' then 'Active'
        when 'C' then 'Paid off'
        else 'In process'
      end                 as StatusText,

      @Semantics.amount.currencyCode: 'Currency'
      Loan.principal      as Principal,
      Loan.currency       as Currency,
      Loan.start_date     as StartDate,

      dats_days_between( Loan.start_date, $session.system_date ) as AgeInDays,

      _Item
}
```

You use it like a table:

```abap
SELECT FROM ZI_Loan
  FIELDS LoanId, CustomerName, StatusText
  WHERE AgeInDays > 30
  INTO TABLE @DATA(lt_old).
```

::java
A CDS view ≈ `@Entity` + `@Formula` + lazy relations + row-level `@PreAuthorize` rules, all in one declarative file. Everything is translated into SQL on HANA.
::end

## Association = lazy relation

An `association` does not JOIN right away. The JOIN is created only when someone accesses one of its fields:

```abap
" No JOIN
SELECT LoanId FROM ZI_Loan INTO TABLE @DATA(a).

" Automatic JOIN because _Item is used (path expression)
SELECT LoanId, \_Item-DueDate AS due_date FROM ZI_Loan INTO TABLE @DATA(b).
```

Inside another CDS view you write it as `_Item.DueDate`.

## Aggregation

```abap
define view entity ZI_LoanSummary
  as select from zloan_itm
{
  key loan_id              as LoanId,
      @Semantics.amount.currencyCode: 'Currency'
      sum( interest )      as TotalInterest,
      currency             as Currency,
      count( * )           as InstallmentCount
}
group by loan_id, currency
```

## VDM layers

SAP arranges CDS views in layers. Follow the same pattern:

{{D:vdm}}

SAP's standard views do this too: `I_JournalEntry`, `I_GLAccount`, `I_Supplier`, `I_CompanyCode`. **Look for an SAP I_ view before you SELECT from the underlying table.**

::warn
Old tutorials use `define view` with `@AbapCatalog.sqlViewName`. That is the previous generation. For new objects, use `define view entity`.
::end

::lat Overdue view
Create a CDS view that shows unpaid installments past their due date, including the number of days late.
::jawab
```abap
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Overdue installments'
define view entity ZI_LoanOverdue
  as select from zloan_itm
{
  key loan_id         as LoanId,
  key installment_no  as InstallmentNo,
      due_date        as DueDate,
      @Semantics.amount.currencyCode: 'Currency'
      principal       as Principal,
      currency        as Currency,
      dats_days_between( due_date, $session.system_date ) as DaysLate
}
where paid     <> 'X'
  and due_date <  $session.system_date
```
::end

::quiz When does an association in CDS become a JOIN?
- Always, when the view is activated
+ When a field from that association is used
- Never
> That is the main advantage over writing the JOIN directly: you do not pay for what you do not use.
::end

@@ cds2 | HANA dan data | Advanced CDS: parameters, annotations, authorisation | 16 | Modern
## Parameters

```abap
define view entity ZI_LoanAtDate
  with parameters p_key_date : abap.dats
  as select from zloan_hdr
{
  key loan_id as LoanId,
      start_date as StartDate
}
where start_date <= $parameters.p_key_date
```

```abap
SELECT * FROM ZI_LoanAtDate( p_key_date = @lv_date ) INTO TABLE @DATA(lt).
```

## UI annotations

A CDS view can carry display metadata. Fiori Elements reads it and builds the screen without any JavaScript. Put it in a **metadata extension** so the view stays clean:

```abap
@Metadata.layer: #CORE
annotate entity ZC_Loan with
{
  @UI.lineItem:       [{ position: 10 }]
  @UI.selectionField: [{ position: 10 }]
  @UI.identification: [{ position: 10 }]
  LoanId;

  @UI.lineItem: [{ position: 20, label: 'Customer' }]
  @Search.defaultSearchElement: true
  CustomerName;
}
```

## Other important annotations

| Annotation | Purpose |
|---|---|
| `@Semantics.amount.currencyCode` | Pairs an amount with its currency |
| `@ObjectModel.text.element` | Text column for a code |
| `@Consumption.valueHelpDefinition` | Dropdown / search help |
| `@Analytics.query: true` | Analytical query |
| `@Metadata.allowExtensions: true` | Allows a metadata extension |

## Access control: row-level security

```abap
@EndUserText.label: 'Loan authorisation'
@MappingRole: true
define role ZI_LOAN {
  grant select on ZI_LoanWithCompany
    where ( CompanyCode ) =
      aspect pfcg_auth( F_BKPF_BUK, BUKRS, ACTVT = '03' );
}
```

Every `SELECT` on this view is filtered automatically according to the user's roles. No `IF` needed in code. A common cause of "the data is there in SE16N but empty in Fiori" is access control.

## Table functions and extensions

- **Table function**: a CDS entity whose content is calculated by AMDP (next chapter).
- **Extend view entity**: adds Z fields to a standard CDS view without modifying it:

```abap
extend view entity I_SomeStandardView with {
  ZZCustomField
}
```

This works only if the standard view allows extensions.

## Custom entities

If the data does not come from the database (for example, the result of a REST call), create a **custom entity** and implement `if_rap_query_provider` in an ABAP class. Consumers see it as an ordinary entity.

::lat Find the cause
User A sees 100 loans in Fiori, user B sees 0. In `SE16N` both see the same data. What do you check?
::jawab
Check the **access control (DCL)** object for that CDS view, then user B's authorisation values (`SU53` or `PFCG`). SE16N reads the table directly and bypasses DCL, which is why the results differ.
::end

::quiz Where should UI annotations go?
- In the database table
+ In a separate metadata extension
- In an ABAP class
> It separates presentation from the data model, much like separating DTOs from entities.
::end

@@ amdp | HANA dan data | AMDP and SQLScript | 14 | Modern
**AMDP (ABAP Managed Database Procedure)** is a HANA stored procedure written inside an ABAP class method. Use it when ABAP SQL and CDS are not enough: multi-step logic, HANA-specific functions, heavy calculations.

```abap
CLASS zcl_loan_amdp DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_amdp_marker_hdb.
    TYPES: BEGIN OF ty_rank,
             loan_id  TYPE zloan_hdr-loan_id,
             interest TYPE p LENGTH 15 DECIMALS 2,
             rnk      TYPE i,
           END OF ty_rank,
           tt_rank TYPE STANDARD TABLE OF ty_rank WITH EMPTY KEY.

    CLASS-METHODS top_interest
      IMPORTING VALUE(iv_client) TYPE mandt
                VALUE(iv_top)    TYPE i
      EXPORTING VALUE(et_rank)   TYPE tt_rank
      RAISING   cx_amdp_execution_error.
ENDCLASS.

CLASS zcl_loan_amdp IMPLEMENTATION.
  METHOD top_interest BY DATABASE PROCEDURE
                      FOR HDB LANGUAGE SQLSCRIPT
                      OPTIONS READ-ONLY
                      USING zloan_itm.

    lt_sum = SELECT loan_id, SUM( interest ) AS interest
               FROM zloan_itm
              WHERE client = :iv_client
              GROUP BY loan_id;

    lt_rank = SELECT loan_id, interest,
                     RANK( ) OVER ( ORDER BY interest DESC ) AS rnk
                FROM :lt_sum;

    et_rank = SELECT loan_id, interest, rnk
                FROM :lt_rank WHERE rnk <= :iv_top;
  ENDMETHOD.
ENDCLASS.
```

Note that the inside of that method is **not ABAP**:

- Statements end with a semicolon.
- Variables are read with `:name`.
- Client filtering is **not automatic**. You must write it yourself.
- Every table used must be listed in `USING`.
- Parameters must be passed by value: `VALUE(...)`.

::java
AMDP ≈ a native query or stored procedure, but it is transported together with the class, so code and DB never drift apart.
::end

## When you do not need AMDP

Window functions such as `RANK( ) OVER`, CTEs (`WITH`) and many aggregate functions now exist in ABAP SQL. Try there first. AMDP is hard to unit test and ties you to HANA.

```abap
SELECT FROM zloan_hdr
  FIELDS loan_id, principal,
         RANK( ) OVER( ORDER BY principal DESCENDING ) AS rnk
  INTO TABLE @DATA(lt_rank).
```

::warn
Avoid cursors and row-by-row loops in SQLScript. They cancel HANA's parallelism. Write the logic as a chain of SELECTs (declarative).
::end

::lat Pick the tool
For each need, choose ABAP SQL, CDS or AMDP: (1) total interest per branch for OData, (2) check whether an ID exists, (3) step-by-step FIFO allocation of payments to hundreds of thousands of bills.
::jawab
(1) CDS. (2) ABAP SQL. (3) AMDP is worth considering, but first try the window function `SUM( ) OVER( ... ROWS BETWEEN ...)` in ABAP SQL/CDS for a running total.
::end

::quiz What must you write yourself in AMDP that is automatic in ABAP SQL?
- GROUP BY
+ Client filtering
- Column names
> Forgetting the client filter means mixing data across clients.
::end

@@ perf | HANA dan data | Performance tuning | 14 | Keduanya
## Five golden rules of SQL

1. **Reduce the number of rows**: a precise WHERE.
2. **Reduce the number of columns**: no `SELECT *`.
3. **Reduce the number of calls**: no SELECT inside a LOOP.
4. **Search via an index** when fetching a few rows.
5. **Do not burden the DB with pointless work**: buffer small configuration tables.

On HANA, rules 2 and 3 become the most important.

## Measuring tools

| Tool | Question it answers |
|---|---|
| `SAT` or ABAP Profiling in ADT | Is the time spent in ABAP or in the DB? |
| `ST05` | Which SQL is slow or repeated? |
| `SQLM` + `SWLT` | Heaviest SQL in PRD over several weeks |
| `ST12` | Combined ABAP + SQL trace |
| PlanViz (HANA) | Detailed execution plan |
| ATC / Code Inspector | Bad patterns found by static analysis |

## Recommended way of working

1. Run `SAT`. Look at the ABAP vs Database split.
2. If the DB dominates: `ST05` → "Identical Selects" and "Summarize".
3. If ABAP dominates: look for nested LOOPs over standard tables and repeated conversions.
4. Fix **one** thing, then measure again.

## Processing large data

```abap
" Read in chunks to keep memory safe
SELECT FROM zloan_itm
  FIELDS loan_id, installment_no, interest
  WHERE paid = ''
  ORDER BY PRIMARY KEY
  INTO TABLE @DATA(lt_chunk)
  PACKAGE SIZE 10000.

  " process lt_chunk here. Do NOT COMMIT WORK inside this loop

ENDSELECT.
```

`COMMIT WORK` inside `SELECT ... ENDSELECT` closes the DB cursor and causes a dump. If you need a commit per package, read the keys first or use `OPEN CURSOR WITH HOLD`.

## Parallel processing

- aRFC with `STARTING NEW TASK` and a task limit.
- The SPTA framework or `CL_ABAP_PARALLEL`.
- Split into several jobs by key range.

::java
There is no `@Async` + thread pool inside one session. Parallel in ABAP means **another session in another work process**: no shared memory, and each has its own LUW.
::end

::lat Diagnosis
A closing program runs for 4 hours. SAT: ABAP 92%, DB 8%. There is `LOOP AT lt_a. LOOP AT lt_b WHERE key = lt_a-key.` with 80,000 and 400,000 rows, both STANDARD. What is the fix?
::jawab
That is up to 32 billion comparisons. Change `lt_b` to a SORTED TABLE with a non-unique key, or add a secondary sorted key. The inner loop becomes a binary search, usually going from hours to seconds or minutes. Also consider moving the join into SQL.
::end

::quiz ST05 shows exactly the same SELECT 5,000 times. First fix?
- Add an index
+ Keep the result in a hashed table or combine it into one query
- Add HANA RAM
> Identical selects are a problem of call count, not of the speed of one query.
::end
