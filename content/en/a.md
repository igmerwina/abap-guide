@@ peta | Fondasi | A map of the SAP world for Java developers | 12 | Konsep
SAP is a huge ready-made business application: accounting, purchasing, sales, warehousing, HR. An ABAP developer's job is usually not building applications from scratch, but **adding to, connecting, or changing the behaviour of** an application that already exists.

## Terms you will keep seeing

| Term | Meaning | Think of it as |
|---|---|---|
| SAP ERP / ECC | Old generation, runs on Oracle, DB2 and others | The old monolith |
| S/4HANA | Current generation, runs only on the HANA database | The new monolith |
| HANA | In-memory column store database | PostgreSQL tuned for both analytics and transactions |
| ABAP | The programming language and its runtime | Java + JVM + Spring + an IDE server in one |
| NetWeaver / ABAP Platform | Application server that runs ABAP | Tomcat + the Spring container |
| Fiori | SAP's modern web UI | A React/Angular frontend, but using UI5 |
| BTP / Business AI Platform | SAP's cloud platform | A PaaS, like OpenShift plus ready-made services |

The cloud platform is being renamed. The newest documentation says "SAP Business AI Platform, ABAP environment", while older articles say "SAP BTP ABAP environment" or "Steampunk". It is the same thing.

## The biggest difference from Spring Boot

In Spring Boot, source code lives in Git, is built into a JAR, then deployed. In ABAP, **source code is stored inside the server's database**. When you press Activate, the code is compiled and is immediately live on that server. There is no `mvn package` and no JAR.

::java
- One SAP system = one shared server. All developers work on the same DEV server, not on their own laptops.
- There is no long-running `main()`. Each request is served by a **work process**, similar to a Tomcat thread pool, but with separate memory per session.
- Business tables, users, roles and code all live in the same system.
::end

## Business modules

- **FI** (Financial Accounting): journals, GL, payables, receivables. Our focus in the Finance part.
- **CO** (Controlling): cost centres, profit centres.
- **MM** (Materials Management): purchasing and stock.
- **SD** (Sales & Distribution): sales.
- **HCM, PP, PM, EWM**: HR, production, maintenance, warehousing.

## Landscape and client

There are usually three systems: **DEV → QAS → PRD**. Inside one system there are **clients** (a 3-digit number, for example 100 or 200). A client is like a tenant: almost every business table has a `MANDT` column as part of its primary key, and ABAP SQL filters on it automatically.

{{D:landscape}}

## Three flavours of S/4HANA

| Flavour | Coding freedom |
|---|---|
| On-premise | Full: classic and modern |
| Cloud Private Edition | Almost the same as on-premise, but steered towards clean core |
| Cloud Public Edition | ABAP Cloud only, no SAP GUI for development |

If your office uses PI/PO, AL11 and SAP GUI, the system is almost certainly on-premise or private. That is why this guide teaches **both**: the classic way so you can read existing code, and the modern way for new code.

::lat Get to know your system
Open SAP GUI at work (or ask the Basis team), then find: (1) the S/4HANA or ECC version, (2) the DEV client number, (3) the 3-letter system name (SID).
::jawab
The **System → Status** menu shows all of it: SID, client, component versions, database type. Click the magnifying glass icon at "Product Version" to see the release, for example SAP S/4HANA 2023. Write it down, because the ABAP features you can use depend on it.
::end

::quiz Where is ABAP source code stored?
- In a Git repository, then built into an artefact
+ In the SAP system's own database
- On the developer's laptop, uploaded at deploy time
> ABAP code is a repository object on the database server. Git can be used (abapGit, gCTS), but only as an addition.
::end

::quiz Client 100 and client 200 in one system are most like what?
- Two different microservices
+ Two tenants in the same application
- Two different code versions
> Business data is separated by the MANDT column, but ABAP programs are generally shared by all clients.
::end

@@ setup | Fondasi | Setting up tools and a practice system | 15 | Keduanya
## Two working windows

1. **ADT (ABAP Development Tools)**: a plugin for Eclipse, now also available for VS Code. This is the modern IDE. CDS, RAP and AMDP can only be created here.
2. **SAP GUI**: the classic desktop application. Used for T-codes (transactions) such as AL11, SE16N, SM37, FB03.

::java
ADT is your IntelliJ; SAP GUI is an admin console, database client and log viewer combined. The difference is that ADT is always connected to the server: opening a file means fetching the source from the server.
::end

## Practice systems

As of December 2026 these are the options:

| Option | Good for | Notes |
|---|---|---|
| DEV/sandbox system at work | All chapters | Ideal. Use the `$TMP` package to stay safe |
| Trial or Free Tier ABAP environment in SAP's cloud | Language, CDS, RAP, EML, Unit Test chapters | Free, time limited, **ABAP Cloud only** |
| The [Playground](#playground) on this page | Language, internal tables, ABAP SQL, files, mock BAPI | No installation. Not a real SAP system, no CDS or RAP |
| ABAP Cloud Developer Trial (Docker) | - | **Discontinued by SAP since 17 November 2026** |

::warn
Many tutorials and videos still tell you to `docker pull sapse/abap-cloud-developer-trial`. That image is no longer provided and old installation licences cannot be renewed. Do not waste time on it. Read the announcement on [SAP Community](https://community.sap.com/t5/technology-blog-posts-by-sap/discontinuation-of-the-abap-cloud-developer-trial/ba-p/14517552) and the [ABAP environment FAQ](https://pages.community.sap.com/topics/btp-abap-environment/faq).
::end

The consequence: AL11, SAP GUI, BAPI posting and PI/PO cannot be practised in the cloud trial. For those you need a system at work. As a substitute, this guide has an [ABAP Playground](#playground) that compiles and runs code right in your browser, with sample tables, mock AL11 files and a mock posting BAPI.

## Setting up ADT (Eclipse)

1. Install an Eclipse IDE version supported by ADT.
2. Help → Install New Software → enter the URL from [tools.hana.ondemand.com](https://tools.hana.ondemand.com/#abap).
3. Select ABAP Development Tools, install, restart.
4. New → **ABAP Project** for a system at work, or **ABAP Cloud Project** for the trial.
5. Log in. The packages and their objects appear in Project Explorer.

## Hello world

Create a new class (right-click a package → New → ABAP Class) and implement the interface `if_oo_adt_classrun`:

```abap
CLASS zcl_hello DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_oo_adt_classrun.
ENDCLASS.

CLASS zcl_hello IMPLEMENTATION.
  METHOD if_oo_adt_classrun~main.
    out->write( |Halo { sy-uname }, ABAP is running!| ).
  ENDMETHOD.
ENDCLASS.
```

Press `Ctrl+F3` to activate, then `F9` to run. The output appears in the Console.

## Essential shortcuts

| Shortcut (Eclipse) | Function |
|---|---|
| Ctrl+Shift+A | Find any object |
| Ctrl+F3 | Activate |
| F9 | Run a console class |
| F3 | Go to definition |
| Ctrl+1 | Quick fix |
| Ctrl+Shift+F10 | Run ABAP Unit |
| F2 | Element info |

::lat Your first hello world
Create the class above named `ZCL_HELLO_<initials>`. Change it so that it also prints today's date.
::jawab
```abap
out->write( |Halo { sy-uname }| ).
out->write( |Date: { cl_abap_context_info=>get_system_date( ) DATE = ISO }| ).
```
On classic systems you can also use `sy-datum`. `cl_abap_context_info` is the way allowed in ABAP Cloud.
::end

::quiz Which object can only be created in ADT, not in SAP GUI?
- A classic report
- A function module
+ CDS view entities and RAP behavior definitions
> Modern objects have no editor in SAP GUI. That is the main reason to get used to ADT right away.
::end

::quiz You want to practise AL11 but only have the cloud trial. What happens?
- It works, AL11 exists in every ABAP system
+ It does not work, the cloud trial supports only ABAP Cloud without file server access
- It works through Eclipse
> OPEN DATASET and AL11 are not available in ABAP Cloud.
::end

@@ transport | Fondasi | Packages, naming and transport requests | 12 | Keduanya
## Every object has a global name

In Java there is `com.company.lending.LoanService`. ABAP has no name hierarchy: `ZCL_LOAN_SERVICE` must be unique in the whole system. Customer objects must start with **Z** or **Y**. Other prefixes belong to SAP.

Common conventions:

| Object | Example |
|---|---|
| Class / interface | `ZCL_LOAN_POSTING`, `ZIF_LOAN_POSTING` |
| Exception class | `ZCX_LOAN_ERROR` |
| Table | `ZLOAN_HDR` |
| CDS view | `ZI_Loan` (interface), `ZC_Loan` (consumption), `ZR_Loan` (RAP root) |
| Report | `ZFI_UPLOAD_JURNAL` |
| Local variable | `lv_` value, `ls_` structure, `lt_` table, `lo_` object |

The `lv_`, `ls_`, `lt_` prefixes are not required by the language. The Clean ABAP guide recommends names without prefixes. Follow your team's standard.

## Packages

A package is a folder and also a module boundary. `$TMP` is the local package: objects in it cannot be moved to QAS/PRD. Good for practice.

## Transport requests: the CI/CD replacement

Every change to an object in a non-local package is recorded in a **transport request (TR)**, for example `DEVK900123`. A TR holds a list of objects, not a diff.

{{D:transport}}

Releasing is done in `SE10` or in the Transport Organizer view in ADT.

::java
| Git / CI | Transport |
|---|---|
| Commit | Task |
| Pull request | Transport request |
| Merge + pipeline | Release |
| Deploy to env | Import in STMS |
| Rollback | None. Create a new TR containing the old version |
::end

::warn
What gets transported is **the version of the object at release time**, not just your change. If a colleague changed the same class and has not finished, their change travels along. TR import order matters too: a TR that uses a new table must be imported after the TR that creates it.
::end

## Workbench and customizing

- **Workbench request**: code and repository objects, valid across clients.
- **Customizing request**: configuration (`SPRO`) that depends on the client.

Configuration in SAP is transported like code. If a GL account or document type exists in DEV but not in QAS, the cause is often a customizing request that has not been imported.

::lat Simulate the order
You create table `ZLOAN_LOG` in TR-1 and class `ZCL_LOAN_LOG`, which uses it, in TR-2. Basis imports TR-2 first. What happens and how do you prevent it?
::jawab
The import of TR-2 ends with an error (return code 8) because the class cannot be generated: the table does not exist yet. Fix: import TR-1, then re-import TR-2. Prevention: put dependent objects in one TR, or write the order down in the release document.
::end

::quiz How do you roll back in PRD?
- Click "revert" in STMS
+ Create a new transport with the old version, then import it
- Delete the transport request
> There is no standard rollback button. The old version can be retrieved from Version Management and transported again.
::end

@@ dasar | Fondasi | Basic ABAP syntax | 18 | Keduanya
ABAP looks like SQL mixed with COBOL, but you already know the concepts. Four rules to start with:

- Every statement ends with a **period**, not a semicolon.
- It is not case sensitive.
- **Spaces matter**. `a = b + c.` is right, `a=b+c.` is wrong. Method parentheses need spaces too: `foo( x )`.
- Comments: `*` in the first column, or `"` anywhere in a line.

## Variables and types

```abap
" Deklarasi klasik
DATA lv_nama   TYPE string.
DATA lv_jumlah TYPE i VALUE 10.
DATA lv_nilai  TYPE p LENGTH 15 DECIMALS 2.   " BigDecimal versi ABAP
DATA lv_tgl    TYPE d.                          " YYYYMMDD

" Inline declaration, like var in Java
DATA(lv_kota) = `Jakarta`.

" Constants and final
CONSTANTS c_idr TYPE c LENGTH 5 VALUE 'IDR'.
FINAL(lv_tetap) = lv_jumlah * 2.               " release 7.57 and higher
```

| ABAP | Java | Notes |
|---|---|---|
| `i`, `int8` | int, long | |
| `p` (packed) | BigDecimal | Mandatory for money |
| `string` | String | Any length |
| `c LENGTH n` | char[] | Fixed length, padded with spaces |
| `n LENGTH n` | - | Digits as text, for example `0000123456` |
| `d`, `t` | LocalDate, LocalTime | Stored as 8 and 6 characters of text |
| `abap_bool` | boolean | Holds `'X'` or `' '` |
| `x`, `xstring` | byte[] | |

Ordinary variables have no `null`. Every type has an **initial value**: 0, empty string, `00000000`. Check for it with `IS INITIAL`.

## Conditions and loops

```abap
IF lv_jumlah > 5 AND lv_kota = `Jakarta`.
  out->write( `besar` ).
ELSEIF lv_jumlah IS INITIAL.
  out->write( `empty` ).
ELSE.
  out->write( `kecil` ).
ENDIF.

CASE lv_status.
  WHEN 'A' OR 'B'. out->write( `aktif` ).
  WHEN OTHERS.     out->write( `lain` ).
ENDCASE.

DO 3 TIMES.
  out->write( sy-index ).       " starts at 1
ENDDO.

WHILE lv_jumlah > 0.
  lv_jumlah -= 1.
ENDWHILE.
```

Comparison operators: `=`, `<>`, `>`, `>=`, `<`, `<=`. There is no `==` or `!=`.

## String templates

```abap
DATA(lv_msg) = |Loan { lv_id } of { lv_nilai DECIMALS = 2 } { c_idr }|.
DATA(lv_iso) = |{ sy-datum DATE = ISO }|.              " 2026-12-19
DATA(lv_acc) = |{ '824004' ALPHA = IN WIDTH = 10 }|.   " 0000824004
```

::warn
**Leading zeros** are the number one source of bugs for beginners. GL account `824004` is stored in the database as `0000824004`. Data from a CSV must go through `ALPHA = IN` before being used in a SELECT or BAPI. For display, use `ALPHA = OUT`.
::end

## System variables `sy-`

| Variable | Content |
|---|---|
| `sy-subrc` | Result code of the last statement. 0 = success |
| `sy-tabix` | Row number during LOOP |
| `sy-index` | DO/WHILE iteration |
| `sy-uname` | User |
| `sy-datum`, `sy-uzeit` | Server date and time |
| `sy-mandt` | Client |

::java
`sy-subrc` is like a shell exit code. Many ABAP statements **do not throw an exception** when they fail; they only set `sy-subrc`. Forgetting to check it means errors slip by silently.
::end

::lat Calculate instalments
Write a console class: principal 10,000,000, flat interest of 1% per month, tenor 12 months. Print the monthly instalment for months 1 to 3.
::jawab
```abap
CONSTANTS c_tenor TYPE i VALUE 12.
DATA lv_pokok TYPE p LENGTH 15 DECIMALS 2 VALUE 10000000.
DATA lv_angs  TYPE p LENGTH 15 DECIMALS 2.

lv_angs = lv_pokok / c_tenor + lv_pokok * 1 / 100.

DO 3 TIMES.
  out->write( |Bulan { sy-index }: { lv_angs NUMBER = USER }| ).
ENDDO.
```
The monthly result is 933333.33. Type `p` rounds automatically on assignment, so you do not need a `RoundingMode` as with BigDecimal.
::end

::quiz Which one is correct?
- `IF a == b.`
+ `IF a = b.`
- `if(a=b);`
> The equality operator is a single `=` with spaces around it, and the statement ends with a period.
::end

::quiz A GL account from a CSV is 110100 but the SELECT finds no data. Most likely cause?
- HANA is case sensitive
+ The leading zeros were not added
- The column is an integer
> In the database the value is 0000110100. Use ALPHA = IN with length 10.
::end

@@ ddic | Fondasi | Data Dictionary: tables, structures, data elements | 16 | Keduanya
The **Data Dictionary (DDIC)** is the global catalogue of data types. All programs use types from here, so labels, field lengths and validation stay consistent.

## Three layers of types

{{D:ddic}}

::java
Domain ≈ `enum` + `@Size`. Data element ≈ a value object carrying i18n labels. Structure ≈ DTO. Table ≈ `@Entity`. The difference is that in ABAP **a DDIC table is itself a data type**, so no ORM mapping is needed.
::end

## Creating a table in ADT

```abap
@EndUserText.label : 'Loan header'
@AbapCatalog.enhancement.category : #NOT_EXTENSIBLE
@AbapCatalog.tableCategory : #TRANSPARENT
@AbapCatalog.deliveryClass : #A
@AbapCatalog.dataMaintenance : #RESTRICTED
define table zloan_hdr {
  key client            : abap.clnt not null;
  key loan_id           : abap.numc(10) not null;
  customer_name         : abap.char(80);
  status                : abap.char(1);
  @Semantics.amount.currencyCode : 'zloan_hdr.currency'
  principal             : abap.curr(15,2);
  currency              : abap.cuky;
  start_date            : abap.dats;
  created_by            : abp_creation_user;
  created_at            : abp_creation_tstmpl;
  last_changed_by       : abp_locinst_lastchange_user;
  last_changed_at       : abp_lastchange_tstmpl;
}
```

Important points:

- A first field of type `client` makes the table client-specific.
- A currency amount field (`curr`) **must** be paired with a currency field (`cuky`). A quantity field (`quan`) needs a unit (`unit`).
- Delivery class `A` = application data, `C` = configuration that travels with transports.
- Activate = an automatic `CREATE TABLE` or `ALTER TABLE` in HANA. No Flyway needed.

::warn
**The Rupiah trap.** IDR is usually configured with 0 decimals in table `TCURX`, while a `CURR` column has 2 decimals. As a result Rp1,000,000 is stored in the database as `10000.00`. SAP displays it correctly as long as you format with the currency: `|{ lv_amt CURRENCY = 'IDR' }|`. If you export the raw column to CSV or to Java, the value will be 100 times too small.
::end

## Structures and table types

```abap
" Structure lokal = class data kecil
TYPES: BEGIN OF ty_angsuran,
         ke     TYPE i,
         jatuh  TYPE d,
         nilai  TYPE zloan_hdr-principal,   " take the type from the table
       END OF ty_angsuran,
       tt_angsuran TYPE STANDARD TABLE OF ty_angsuran WITH EMPTY KEY.

DATA ls_loan TYPE zloan_hdr.                 " one table row
ls_loan-customer_name = 'Budi'.              " access a field with a dash
```

## Viewing table contents

- `SE16N`: view table data, like DBeaver.
- `SE11`: view the table definition.
- In ADT: open the table and press `F8` for data preview.
- `SM30`: edit configuration tables that have a maintenance dialog.

::lat Design the detail table
Create table `ZLOAN_ITM` for the repayment schedule: loan number, instalment number, due date, principal, interest, currency, payment status. Decide on the key.
::jawab
```abap
define table zloan_itm {
  key client         : abap.clnt not null;
  key loan_id        : abap.numc(10) not null;
  key installment_no : abap.numc(3) not null;
  due_date           : abap.dats;
  @Semantics.amount.currencyCode : 'zloan_itm.currency'
  principal          : abap.curr(15,2);
  @Semantics.amount.currencyCode : 'zloan_itm.currency'
  interest           : abap.curr(15,2);
  currency           : abap.cuky;
  paid               : abap.char(1);
}
```
A composite key of client + loan_id + installment_no. Composite keys are normal in ABAP; no surrogate ID is needed. For new RAP objects, a UUID is preferred.
::end

::quiz Why must a CURR field be paired with a CUKY field?
- So it can be summed
+ Because the number of decimals depends on the currency
- Because HANA has no decimal type
> An amount without a currency cannot be interpreted, especially for IDR and JPY which have no decimals.
::end

::quiz An IDR amount in a CURR column is stored as 25000.00. What is the real value (TCURX = 0 decimals)?
- Rp25,000
+ Rp2,500,000
- Rp250
> Storage is always shifted by 2 digits: 25000.00 read without the decimal point is 2,500,000.
::end

@@ itab | Fondasi | Internal tables: ABAP's List, Map and Stream | 18 | Keduanya
An internal table is an in-memory collection. It is the data structure you will use most. There is no separate `ArrayList` or `HashMap`; everything is an internal table of a different kind.

| Kind | Java | When |
|---|---|---|
| `STANDARD TABLE` | ArrayList | Default, processed in sequence |
| `SORTED TABLE` | TreeMap | Needs order and is often searched by part of the key |
| `HASHED TABLE` | HashMap | Lots of data, searched by the full key |

```abap
TYPES: BEGIN OF ty_loan,
         id     TYPE n LENGTH 10,
         nama   TYPE string,
         nilai  TYPE p LENGTH 15 DECIMALS 2,
         status TYPE c LENGTH 1,
       END OF ty_loan.

DATA lt_loan TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY.
DATA lt_map  TYPE HASHED TABLE OF ty_loan WITH UNIQUE KEY id.
```

## Basic operations

```abap
" Fill, like List.of(...)
lt_loan = VALUE #( ( id = '1' nama = `Budi` nilai = 500 status = 'A' )
                   ( id = '2' nama = `Sari` nilai = 900 status = 'C' ) ).

" Add
APPEND VALUE #( id = '3' nama = `Tono` nilai = 700 status = 'A' ) TO lt_loan.
INSERT VALUE #( id = '3' ) INTO TABLE lt_map.      " for sorted and hashed

" Iterasi
LOOP AT lt_loan INTO DATA(ls_loan) WHERE status = 'A'.
  out->write( |{ sy-tabix } { ls_loan-nama }| ).
ENDLOOP.

" Change the row directly through a field symbol (like a reference)
LOOP AT lt_loan ASSIGNING FIELD-SYMBOL(<loan>).
  <loan>-nilai = <loan>-nilai * 2.
ENDLOOP.

" Read one row
DATA(ls_satu) = lt_loan[ id = '2' ].          " exception if missing
DATA(ls_opt)  = VALUE #( lt_loan[ id = '9' ] OPTIONAL ).  " empty if missing
IF line_exists( lt_loan[ id = '1' ] ).
  out->write( `found` ).
ENDIF.

" Delete, sort, count
DELETE lt_loan WHERE status = 'C'.
SORT lt_loan BY nilai DESCENDING nama.
DATA(lv_n) = lines( lt_loan ).
```

::java
- `INTO DATA(ls)` copies the row. Changing `ls` does **not** change the table. This differs from Java, where a list holds references.
- `ASSIGNING <fs>` points straight at the row. Changing it changes the table.
- Indexes start at **1**.
- The assignment `lt_b = lt_a` yields a logical copy (deep copy), not a reference.
::end

## The classic way of reading

You will see this a lot in old code:

```abap
READ TABLE lt_loan INTO ls_loan WITH KEY id = '1'.
IF sy-subrc = 0.
  " ketemu
ENDIF.
```

## Performance

`READ` or `LOOP ... WHERE` on a standard table is a linear search, O(n). Inside another LOOP it becomes O(n²). With 100,000 rows a program can run for hours. Use a hashed or sorted table, or a secondary key:

```abap
DATA lt_item TYPE STANDARD TABLE OF ty_loan WITH EMPTY KEY
             WITH NON-UNIQUE SORTED KEY by_status COMPONENTS status.

LOOP AT lt_item INTO DATA(ls_item) USING KEY by_status WHERE status = 'A'.
ENDLOOP.
```

::lat Combine two tables
You have `lt_header` (10,000 rows) and `lt_item` (200,000 rows). For each header, sum its item amounts. What is the right table kind for `lt_item`?
::jawab
A sorted table with the non-unique key `header_id`:
```abap
DATA lt_item TYPE SORTED TABLE OF ty_item WITH NON-UNIQUE KEY header_id.

LOOP AT lt_header ASSIGNING FIELD-SYMBOL(<hdr>).
  LOOP AT lt_item INTO DATA(ls_item) WHERE header_id = <hdr>-id.
    <hdr>-total += ls_item-nilai.
  ENDLOOP.
ENDLOOP.
```
With a sorted key, the inner loop jumps straight to the matching rows. Even better: calculate it with `SUM ... GROUP BY` in the database (see the code pushdown chapter).
::end

::quiz You change `ls_loan-nilai` inside `LOOP AT lt_loan INTO ls_loan`. What happens to `lt_loan`?
- It changes too
+ It does not change
- Dump
> INTO makes a copy. Use ASSIGNING FIELD-SYMBOL or MODIFY to change the table.
::end

::quiz `lt_loan[ id = '99' ]` when no such row exists. What is the result?
- It returns null
- sy-subrc = 4
+ Exception CX_SY_ITAB_LINE_NOT_FOUND
> A table expression throws an exception. Use OPTIONAL, line_exists or TRY/CATCH.
::end

@@ modern | Fondasi | Modern ABAP expressions | 16 | Keduanya
Since 7.40, ABAP has expressions that make code much shorter. If old code looks like Java 1.4, this style is the equivalent of Java 17.

## VALUE and CORRESPONDING

```abap
" VALUE: builder for structures and tables
DATA(ls) = VALUE ty_loan( id = '1' nama = `Budi` ).

" BASE: add to the existing content
lt_loan = VALUE #( BASE lt_loan ( id = '4' nama = `Rina` ) ).

" CORRESPONDING: MapStruct bawaan
DATA(ls_dto) = CORRESPONDING ty_dto( ls_loan MAPPING nama_nasabah = nama
                                             EXCEPT status ).
```

The `#` sign means "infer the type from the context", like the `<>` diamond in Java.

## COND, SWITCH, CONV

```abap
DATA(lv_label) = COND string( WHEN lv_nilai > 1000 THEN `besar`
                              WHEN lv_nilai > 100  THEN `sedang`
                              ELSE `kecil` ).

DATA(lv_teks) = SWITCH string( ls_loan-status
                  WHEN 'A' THEN `Aktif`
                  WHEN 'C' THEN `Paid off`
                  ELSE THROW zcx_loan_error( ) ).

DATA(lv_int) = CONV i( '42' ).
```

## FOR, FILTER, REDUCE: the Stream API

```abap
" map()
DATA(lt_nama) = VALUE string_table( FOR ls IN lt_loan ( ls-nama ) ).

" filter().map()
DATA(lt_aktif) = VALUE string_table( FOR ls IN lt_loan WHERE ( status = 'A' )
                                     ( |{ ls-id }-{ ls-nama }| ) ).

" reduce(): total
DATA(lv_total) = REDUCE decfloat34( INIT t = CONV decfloat34( 0 )
                                    FOR ls IN lt_loan
                                    NEXT t = t + ls-nilai ).
```

`FILTER #( ... )` also exists, but it needs a sorted or hashed key.

## Grouping an internal table

```abap
LOOP AT lt_loan INTO DATA(ls_l)
     GROUP BY ( status = ls_l-status jumlah = GROUP SIZE )
     INTO DATA(ls_grp).
  out->write( |Status { ls_grp-status }: { ls_grp-jumlah } loans| ).
  LOOP AT GROUP ls_grp INTO DATA(ls_member).
    out->write( |  - { ls_member-nama }| ).
  ENDLOOP.
ENDLOOP.
```

This is ABAP's `Collectors.groupingBy`.

## Chaining

```abap
DATA(lv_hasil) = to_upper( condense( lv_input ) ).
NEW zcl_loan_service( )->approve( iv_id = '1' )->notify( ).
IF xsdbool( lv_a > lv_b ) = abap_true.
ENDIF.
```

::warn
Do not nest expressions just to look concise. The ABAP debugger stops per statement, so a single 15-line `REDUCE` is hard to debug. If it goes beyond two levels, split it.
::end

::lat Modernise old code
Rewrite this as a single expression:
```abap
DATA lt_id TYPE TABLE OF string.
DATA lv_id TYPE string.
LOOP AT lt_loan INTO ls_loan.
  IF ls_loan-nilai > 600.
    lv_id = ls_loan-id.
    APPEND lv_id TO lt_id.
  ENDIF.
ENDLOOP.
```
::jawab
```abap
DATA(lt_id) = VALUE string_table( FOR ls IN lt_loan WHERE ( nilai > 600 )
                                  ( CONV string( ls-id ) ) ).
```
::end

::quiz What is CORRESPONDING most similar to?
- Jackson ObjectMapper
+ MapStruct / BeanUtils.copyProperties
- Optional.map
> It copies fields with the same name, with MAPPING and EXCEPT options.
::end

@@ sql | Fondasi | ABAP SQL for JPA users | 18 | Keduanya
In ABAP, SQL is **part of the language**. There are no query strings and no JDBC, and the syntax is checked at compile time.

```abap
" findAll with a filter
SELECT FROM zloan_hdr
  FIELDS loan_id, customer_name, principal, currency
  WHERE status = @lv_status
    AND start_date BETWEEN @lv_from AND @lv_to
  ORDER BY principal DESCENDING
  INTO TABLE @DATA(lt_loan)
  UP TO 100 ROWS.

" findById
SELECT SINGLE FROM zloan_hdr
  FIELDS *
  WHERE loan_id = @lv_id
  INTO @DATA(ls_loan).
IF sy-subrc <> 0.
  " not found
ENDIF.

" existsBy
SELECT SINGLE @abap_true FROM zloan_hdr
  WHERE loan_id = @lv_id INTO @DATA(lv_ada).
```

The `@` sign marks ABAP variables inside SQL (host variables). They are safe from SQL injection because they always become bind parameters.

## Joins and aggregation

```abap
SELECT FROM zloan_hdr AS h
  INNER JOIN zloan_itm AS i ON i~loan_id = h~loan_id
  FIELDS h~loan_id,
         h~customer_name,
         SUM( i~interest )            AS total_bunga,
         COUNT( * )                   AS jml_angsuran,
         CASE h~status WHEN 'A' THEN 'Aktif' ELSE 'Lain' END AS status_txt
  WHERE i~paid = @abap_false
  GROUP BY h~loan_id, h~customer_name, h~status
  HAVING SUM( i~interest ) > 0
  INTO TABLE @DATA(lt_rekap).
```

Columns with a table alias use `~`, not a dot.

## Writing data

```abap
INSERT zloan_hdr FROM @ls_loan.
INSERT zloan_hdr FROM TABLE @lt_loan.       " batch insert
UPDATE zloan_hdr SET status = 'C' WHERE loan_id = @lv_id.
MODIFY zloan_hdr FROM TABLE @lt_loan.       " upsert
DELETE FROM zloan_hdr WHERE loan_id = @lv_id.

IF sy-subrc = 0.
  COMMIT WORK.
ELSE.
  ROLLBACK WORK.
ENDIF.
```

::warn
**Never INSERT or UPDATE SAP standard tables directly** (`BKPF`, `ACDOCA`, `MARA` and others). One journal entry touches many tables and rules. Always go through a BAPI or an official API. Your own Z tables are fine.
::end

## N+1 and FOR ALL ENTRIES

The same bad pattern as in JPA: a SELECT inside a LOOP. The classic fix:

```abap
IF lt_loan IS NOT INITIAL.                  " MUST check
  SELECT FROM zloan_itm
    FIELDS loan_id, installment_no, interest
    FOR ALL ENTRIES IN @lt_loan
    WHERE loan_id = @lt_loan-loan_id
    INTO TABLE @DATA(lt_item).
ENDIF.
```

If the driver table is empty, the WHERE condition is ignored and **the whole table is read**. This is a classic production bug. `FOR ALL ENTRIES` also removes duplicate rows from the result. On HANA, a JOIN or CDS view is better.

## Ranges: dynamic filters

```abap
DATA lr_status TYPE RANGE OF zloan_hdr-status.
lr_status = VALUE #( ( sign = 'I' option = 'EQ' low = 'A' )
                     ( sign = 'I' option = 'EQ' low = 'P' ) ).
SELECT FROM zloan_hdr FIELDS * WHERE status IN @lr_status INTO TABLE @DATA(lt_r).
```

An empty range means "everything". It is like a `Specification` that adds no predicate.

::java
| JPA | ABAP SQL |
|---|---|
| Persistence context | None. Always goes to the DB |
| Dirty checking | None. Explicit UPDATE |
| `@Transactional` | COMMIT WORK / ROLLBACK WORK |
| Pageable | `UP TO n ROWS OFFSET m` |
| Second level cache | Table buffering in DDIC |
::end

## Practising with the flight model

Almost every ABAP book and tutorial uses the *flight model*: tables for airlines, routes, flights and bookings. It plays the role PetClinic plays in the Spring world. The playground here has tables with the same names and fields, so examples from SAP tutorials can be tried directly.

| Table | Content | JPA equivalent |
|---|---|---|
| `SCARR` | Airlines and their currencies | `@Entity Carrier` |
| `SPFLI` | Fixed routes, for example GA 0402 Jakarta to Denpasar | `@ManyToOne Carrier` |
| `SFLIGHT` | One flight on one date, capacity, occupied seats | composite key `@IdClass` |
| `SBOOK` | One booking for one passenger | `@ManyToOne Flight` |
| `SCUSTOM` | Customers and their discounts | `@Entity Customer` |

{{ER_FLIGHT}}

Occupied seats in `SFLIGHT` (`SEATSOCC` economy, `SEATSOCC_B` business, `SEATSOCC_F` first) always equal the number of non-cancelled bookings in `SBOOK`. You can verify this yourself with `COUNT(*)`.

```abap
" Garuda flights that have not departed, with the airline name
SELECT FROM sflight AS f
  INNER JOIN scarr AS c ON c~carrid = f~carrid
  FIELDS c~carrname, f~connid, f~fldate,
         f~seatsocc + f~seatsocc_b + f~seatsocc_f AS terisi
  WHERE f~carrid = 'GA'
    AND f~fldate >= @sy-datum
  ORDER BY f~fldate
  INTO TABLE @DATA(lt_flight).
```

::warn
**Currencies without decimals.** As in real SAP, IDR and JPY prices in a `CURR` column are stored divided by 100. The GA 0402 fare of Rp1,450,000 is stored as `14500.00`. Always display it with `|{ price CURRENCY = currency }|`, and do not add up amounts in different currencies.
::end

Differences from a real system: the tables here have no `MANDT` column, aircraft capacity is reduced to keep the data light, and all schedules and customers are sample data. Try the *Flight model* example in the [free editor](#bebas), then do the coding exercises below.

::lat Fix the query
```abap
LOOP AT lt_loan INTO DATA(ls).
  SELECT SUM( interest ) FROM zloan_itm
    WHERE loan_id = @ls-loan_id INTO @DATA(lv_sum).
ENDLOOP.
```
::jawab
One query for everything:
```abap
SELECT FROM zloan_itm AS i
  INNER JOIN zloan_hdr AS h ON h~loan_id = i~loan_id
  FIELDS i~loan_id, SUM( i~interest ) AS total
  WHERE h~status = 'A'
  GROUP BY i~loan_id
  INTO TABLE @DATA(lt_sum).
```
::end

::quiz `FOR ALL ENTRIES IN @lt_x` runs while lt_x is empty. What happens?
- No data is read
+ All rows of the table are read
- Syntax error
> Always wrap it in IF lt_x IS NOT INITIAL.
::end

::quiz Why must you not UPDATE BKPF directly?
- Because it is slow
+ Because it breaks consistency between tables and the audit trail
- Because ABAP SQL does not know BKPF
> Accounting documents are spread over several tables and have validations. Use the official API.
::end

@@ oop | Fondasi | OOP: classes, interfaces and dependency injection | 16 | Keduanya
ABAP OOP resembles Java: classes, interfaces, single inheritance, abstract, final. The difference is that **definition and implementation are separate**, as in C++.

```abap
INTERFACE zif_loan_repo PUBLIC.
  TYPES tt_loan TYPE STANDARD TABLE OF zloan_hdr WITH EMPTY KEY.
  METHODS find_active RETURNING VALUE(rt_loan) TYPE tt_loan.
ENDINTERFACE.

CLASS zcl_loan_service DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    METHODS constructor
      IMPORTING io_repo TYPE REF TO zif_loan_repo OPTIONAL.
    METHODS total_active
      RETURNING VALUE(rv_total) TYPE zloan_hdr-principal
      RAISING   zcx_loan_error.
  PRIVATE SECTION.
    DATA mo_repo TYPE REF TO zif_loan_repo.
ENDCLASS.

CLASS zcl_loan_service IMPLEMENTATION.
  METHOD constructor.
    mo_repo = COND #( WHEN io_repo IS BOUND THEN io_repo
                      ELSE NEW zcl_loan_repo_db( ) ).
  ENDMETHOD.

  METHOD total_active.
    LOOP AT mo_repo->find_active( ) INTO DATA(ls_loan).
      rv_total += ls_loan-principal.
    ENDLOOP.
  ENDMETHOD.
ENDCLASS.
```

| Java | ABAP |
|---|---|
| `obj.method()` | `obj->method( )` |
| `Class.staticMethod()` | `zcl_x=>static_method( )` |
| `new Foo(x)` | `NEW zcl_foo( x )` |
| `this.repo` | `mo_repo` or `me->mo_repo` |
| `static` | `CLASS-METHODS`, `CLASS-DATA` |
| implements | `INTERFACES zif_x` |
| interface method | `zif_x~method` |
| `instanceof` | `IS INSTANCE OF` |
| cast | `CAST zcl_x( lo_obj )` |
| `null` | `IS BOUND` / `IS NOT BOUND` |

## Parameters

- `IMPORTING`: input, must not be changed.
- `RETURNING VALUE(...)`: a single return value. Always prefer this.
- `EXPORTING`: several output values, common in old code.
- `CHANGING`: in and out.

## Dependency injection without Spring

There is no built-in container. Common patterns:

1. **Constructor injection** with a default, as in the example above.
2. A **factory class** with `CREATE PRIVATE` and a `get_instance( )` method.
3. A **test injector** that replaces the instance in the factory.

```abap
CLASS zcl_loan_factory DEFINITION PUBLIC FINAL CREATE PRIVATE.
  PUBLIC SECTION.
    CLASS-METHODS get_repo RETURNING VALUE(ro_repo) TYPE REF TO zif_loan_repo.
    CLASS-METHODS set_repo IMPORTING io_repo TYPE REF TO zif_loan_repo.
  PRIVATE SECTION.
    CLASS-DATA go_repo TYPE REF TO zif_loan_repo.
ENDCLASS.
```

::java
Static variables (`CLASS-DATA`) live **per user session**, not per server. An ABAP singleton is not shared between users. To share data between sessions, use the database, shared memory objects or table buffering.
::end

## Local classes

Inside a global class you can create local classes (the "Local Types" tab in ADT), similar to private inner classes. Test classes go there too.

::lat A service with an interface
Create `ZIF_INTEREST_CALC` with the method `calculate( iv_principal ) → rv_interest`, then two implementations: flat 1% and free. The service chooses through its constructor.
::jawab
```abap
INTERFACE zif_interest_calc PUBLIC.
  TYPES ty_amt TYPE p LENGTH 15 DECIMALS 2.
  METHODS calculate IMPORTING iv_principal       TYPE ty_amt
                    RETURNING VALUE(rv_interest) TYPE ty_amt.
ENDINTERFACE.

CLASS zcl_interest_flat DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES zif_interest_calc.
ENDCLASS.
CLASS zcl_interest_flat IMPLEMENTATION.
  METHOD zif_interest_calc~calculate.
    rv_interest = iv_principal / 100.
  ENDMETHOD.
ENDCLASS.
```
Exactly the same Strategy pattern as in Java. The "free" implementation only needs to return the initial value (an empty method).
::end

::quiz Who shares a CLASS-DATA singleton in ABAP?
- All users on the server
+ Only the same session
- All servers in the cluster
> Every session has its own memory. This is a big difference from Spring singleton beans.
::end

@@ exception | Fondasi | Exceptions, messages and sy-subrc | 12 | Keduanya
There are three styles of error handling and you will meet all of them in one program.

## 1. Class-based exceptions (use these)

```abap
TRY.
    lo_service->approve( '0000000001' ).
  CATCH zcx_loan_error INTO DATA(lx).
    out->write( lx->get_text( ) ).
  CATCH cx_root INTO DATA(lx_any).         " Throwable
    out->write( lx_any->get_text( ) ).
  CLEANUP.
    " runs when the exception is passed upwards
ENDTRY.

RAISE EXCEPTION NEW zcx_loan_error( textid = zcx_loan_error=>not_found
                                    loan_id = lv_id ).
```

| Superclass | Java |
|---|---|
| `CX_STATIC_CHECK` | Checked exception. Must be listed in RAISING |
| `CX_DYNAMIC_CHECK` | Almost like RuntimeException, checked when raised |
| `CX_NO_CHECK` | Fully unchecked |

An uncaught exception produces a **short dump**, recorded in `ST22`. It is SAP's version of a stack trace, far more detailed: it includes variable values and source excerpts.

## 2. sy-subrc

```abap
SELECT SINGLE ... .
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( ).
ENDIF.
```

Common values: 0 success, 4 not found or warning, 8 and above errors. Check it **immediately** after the statement, because the next statement overwrites it.

## 3. Messages

User messages are kept in a **message class** (`SE91`), not hardcoded. The format is: class + number + type.

```abap
MESSAGE e001(zloan) WITH lv_id INTO DATA(lv_text).
```

| Type | Meaning |
|---|---|
| S | Success |
| I | Info |
| W | Warning |
| E | Error |
| A | Abort |
| X | Deliberate dump |

A message class ≈ `messages.properties`, complete with translations. If a user reports "error F5 702", that means message class `F5`, number `702`. Open it in `SE91` to read the text and explanation. This is a very useful debugging trick.

::lat Wrap the errors
A BAPI returns the table `lt_return` of type `BAPIRET2` (fields `type`, `id`, `number`, `message`). Write code that raises an exception if there is a type E or A.
::jawab
```abap
DATA lv_text TYPE string.
LOOP AT lt_return INTO DATA(ls_ret) WHERE type = 'E' OR type = 'A' OR type = 'X'.
  lv_text = |{ lv_text }{ ls_ret-id }{ ls_ret-number } { ls_ret-message }; |.
ENDLOOP.
IF lv_text IS NOT INITIAL.
  RAISE EXCEPTION NEW zcx_loan_error( reason = lv_text ).
ENDIF.
```
`lv_text` is declared above the LOOP because it is also read inside its own expression. Collect **all** messages, not just the first one, because the first message is often generic ("Error in document").
::end

::quiz A user reports "Error ZL 015". Fastest step?
- Search Google for the text ZL 015
+ Open SE91, message class ZL, number 015, then where-used
- Restart the server
> Where-used takes you straight to the program that raises that message.
::end

@@ modular | Fondasi | Function modules, BAPIs and transactions (LUW) | 16 | Klasik
## Function modules

Before OOP, reusable code was written as **function modules (FM)** inside **function groups**. You view them in `SE37`. FMs are still everywhere.

```abap
CALL FUNCTION 'Z_GET_LOAN'
  EXPORTING  iv_loan_id = lv_id
  IMPORTING  es_loan    = ls_loan
  EXCEPTIONS not_found  = 1
             OTHERS     = 2.
IF sy-subrc <> 0.
  " tangani
ENDIF.
```

`SE37` can execute an FM directly with manual input, like Postman for functions.

## RFC and BAPI

- **RFC** (Remote Function Call): an FM marked *Remote-Enabled* that can be called from outside. This is SAP's gRPC.
- **BAPI**: an official SAP RFC FM with a stable contract. Example: `BAPI_ACC_DOCUMENT_POST`.

Kinds of calls:

| Kind | Behaviour |
|---|---|
| sRFC | Synchronous, waits for the answer |
| aRFC (`STARTING NEW TASK`) | Asynchronous, for parallel work |
| tRFC / qRFC | Exactly once, and in order for qRFC |
| bgRFC | Modern replacement for tRFC/qRFC |

## LUW: SAP's @Transactional

An **SAP LUW** (Logical Unit of Work) is one business transaction. It ends with `COMMIT WORK` or `ROLLBACK WORK`.

::java
In Spring, a proxy does the commit. In ABAP, **you** decide. The rule: a method or class should not COMMIT by itself. Let the outermost caller commit. BAPIs work the same way: they do not commit, you must call `BAPI_TRANSACTION_COMMIT`.
::end

```abap
CALL FUNCTION 'BAPI_XXX' TABLES return = lt_return.

IF line_exists( lt_return[ type = 'E' ] ) OR line_exists( lt_return[ type = 'A' ] ).
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
ENDIF.
```

The full sequence of one safe LUW:

{{D:luw}}

## Update task

Many standard transactions write to the DB asynchronously through an **update work process** (`CALL FUNCTION ... IN UPDATE TASK`). The function only runs at `COMMIT WORK`. So:

- `wait = abap_true` matters if you read the result immediately.
- If the update fails, the user does not always know. Check `SM13`.

::warn
An **implicit commit** happens on sRFC/HTTP calls, `WAIT`, or a screen change. Data you have INSERTed can be committed halfway through without you asking. Do not call external services between INSERT and COMMIT.
::end

::lat The right order
Arrange: (a) COMMIT, (b) call an external notification API, (c) insert into a Z table, (d) posting BAPI, (e) check RETURN.
::jawab
d → e → c → a → b. The posting and the Z table insert are in one LUW, commit once, and only then call the external system. If the notification fails, the data stays consistent and the notification can be retried. It is the same idea as the outbox pattern.
::end

::quiz The posting BAPI succeeded and returned a document number, but the document is not in FB03. Cause?
- Wrong client
+ BAPI_TRANSACTION_COMMIT was forgotten
- HANA is caching
> The document number was drawn but the data was not written. This is the most common mistake when using a BAPI for the first time.
::end

@@ classic | Fondasi | Reading classic code: reports, ALV, dynpro | 14 | Klasik
Most code in old systems takes the form of a **report**. You are not advised to write new ones in this style, but you must be able to read them.

```abap
REPORT zfi_loan_list.

TABLES zloan_hdr.

PARAMETERS     p_bukrs TYPE bukrs OBLIGATORY DEFAULT '1000'.
SELECT-OPTIONS s_date  FOR zloan_hdr-start_date.
PARAMETERS     p_test  AS CHECKBOX DEFAULT 'X'.

INITIALIZATION.
  " set defaults

AT SELECTION-SCREEN.
  " validasi input

START-OF-SELECTION.
  PERFORM get_data.
  PERFORM show_alv.

FORM get_data.
  SELECT * FROM zloan_hdr INTO TABLE @gt_loan WHERE start_date IN @s_date.
ENDFORM.

FORM show_alv.
  cl_salv_table=>factory( IMPORTING r_salv_table = DATA(lo_alv)
                          CHANGING  t_table      = gt_loan ).
  lo_alv->get_functions( )->set_all( ).
  lo_alv->display( ).
ENDFORM.
```

| Element | Equivalent |
|---|---|
| `PARAMETERS` | A single `@RequestParam` |
| `SELECT-OPTIONS` | Range filter, yields a range table |
| Event `START-OF-SELECTION` | The body of a controller method |
| `FORM` / `PERFORM` | Procedural methods, obsolete |
| ALV | Data grid with sorting, filtering, Excel export |
| Dynpro (`SE51`, PBO/PAI) | Server-side rendered page |
| Variant | Saved parameters, used by jobs |
| T-code (`SE93`) | URL route |

## How to read an old program

1. Find the T-code → `SE93` to learn the program name.
2. Open the program and look for `START-OF-SELECTION`.
3. Follow the `PERFORM`s. In ADT, F3 jumps there.
4. Look for `SELECT`, `CALL FUNCTION` and `MODIFY` to learn what data is read and written.
5. Programs are often split into `INCLUDE`s, usually TOP (global variables), F01 (forms), O01/I01 (screens).

::java
Global variables in the `TOP` include are used by every FORM. Think of an old program as one 5,000-line class with all fields public. Refactor step by step: move logic into new classes and let the report only call them.
::end

## A healthy report pattern

```abap
REPORT zfi_loan_list.
PARAMETERS p_bukrs TYPE bukrs OBLIGATORY.

START-OF-SELECTION.
  TRY.
      NEW zcl_loan_list_app( )->run( p_bukrs ).
    CATCH zcx_loan_error INTO DATA(lx).
      MESSAGE lx->get_text( ) TYPE 'E'.
  ENDTRY.
```

The report becomes a thin "controller". The logic can be unit tested and later reused by RAP.

::lat Dissect a program
Take one Z report from your work system. Note: the T-code, tables read, tables written, BAPIs called.
::jawab
Quick tip: in `SE38`/ADT, search for `CALL FUNCTION`, `SELECT`, `UPDATE`, `MODIFY`. Alternative: run it with an `ST05` trace on, then look at the list of tables touched. That is faster than reading 5,000 lines.
::end

::quiz A SELECT-OPTIONS s_date that the user leaves empty will...
- Return no data
+ Return all dates
- Raise an error
> An empty range means no restriction. For large tables, make it OBLIGATORY.
::end

@@ debug | Fondasi | Debugging and error analysis | 12 | Keduanya
## ADT debugger

- Double-click the left margin to set a breakpoint.
- `F5` step into, `F6` step over, `F7` return from the method, `F8` continue.
- A breakpoint in ADT is an **external breakpoint**: it also applies to your user when the request comes from Fiori, RFC or HTTP.
- It can be conditional: `lv_id = '0000000005'`.

## SAP GUI debugger

- Type `/h` in the T-code box and press Enter; the next action enters the debugger.
- Background jobs: select the job in `SM37`, type `JDBG`, press Enter.
- Watchpoint: stops when a variable's value changes.

::java
Debugging in ABAP holds a work process on a shared server. Do not leave the debugger open in DEV, let alone QAS. In PRD, debugging with permission to change variables is forbidden for audit reasons.
::end

## Analysis tools

| T-code | Function | Equivalent |
|---|---|---|
| `ST22` | Short dumps | Stack trace + heap snapshot |
| `SM21` | System log | journalctl |
| `SLG1` | Application log | Kibana for application logs |
| `SM13` | Failed updates | Dead letter updates |
| `ST05` | SQL, RFC, HTTP trace | p6spy |
| `SAT` | Profiler | JProfiler |
| `SM50` / `SM66` | Active work processes | Thread dump |
| `/IWFND/ERROR_LOG` | OData V2 errors | API gateway log |

ADT has a **Feed Reader** that shows dumps and gateway errors without SAP GUI.

## Reading an ST22 dump

An effective order:

1. **Runtime error name**, for example `ITAB_LINE_NOT_FOUND`, `TIME_OUT`, `DBSQL_SQL_ERROR`.
2. **Source code extract**: the line marked `>>>>`.
3. **Active calls**: the call stack.
4. **Chosen variables**: variable values at the time.

| Common dump | Cause |
|---|---|
| `TIME_OUT` | Dialog exceeded the limit (often 10 minutes). Move to background |
| `TSV_TNEW_PAGE_ALLOC_FAILED` | Out of memory, SELECT fetches too much |
| `CONVT_NO_NUMBER` | Text put into a numeric field |
| `SAPSQL_ARRAY_INSERT_DUPREC` | Duplicate key on insert |
| `OBJECTS_OBJREF_NOT_ASSIGNED` | NullPointerException |

::lat Read the dump
An upload program stops with `CONVT_NO_NUMBER` at the line `lv_amount = ls_csv-amount.` The variable's value is `1.500.000,00`. What is the problem and the fix?
::jawab
The Indonesian number format cannot be converted directly. Clean it first and catch the exception:
```abap
DATA(lv_txt) = replace( val = ls_csv-amount sub = `.` with = `` occ = 0 ).
lv_txt = replace( val = lv_txt sub = `,` with = `.` ).
TRY.
    lv_amount = lv_txt.
  CATCH cx_sy_conversion_no_number.
    " record the bad line, do not stop the whole file
ENDTRY.
```
Better still, agree on the file format: a dot for decimals and no thousands separator.
::end

::quiz An error occurs when Fiori calls your OData service. How do you debug it?
- You cannot, it must go through SAP GUI
+ Set a breakpoint in ADT, then repeat the action in Fiori
- Add WRITE to the method
> ADT breakpoints are external, so they apply to HTTP requests from the same user.
::end
