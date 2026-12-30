@@ clean | ABAP modern | Clean core and ABAP Cloud | 14 | Modern
## The problem being solved

Companies pile up thousands of Z programs that touch SAP's internal tables and functions. At every upgrade, all of them have to be tested and repaired. **Clean core** means: custom code is allowed, but it must not be tied to SAP's internals.

::java
Imagine a library you use through `internal.*` packages and reflection. Every version upgrade breaks your application. Clean core = use only the public API.
::end

## Levels A to D

Since August 2025 SAP uses a level concept, replacing the 3-tier model still mentioned in many older articles.

| Level | Content | Stance |
|---|---|---|
| **A** | Only released APIs and extension points, ABAP Cloud style | The target for all new code |
| **B** | Uses documented classic APIs, for example many BAPIs | Still considered good |
| **C** | Accesses SAP internal objects | A risk that must be managed |
| **D** | Modifications, direct writes to SAP tables, forbidden objects | Avoid and clean up |

Sources: [SAP News](https://news.sap.com/?p=236525) and [SAP Learning](https://learning.sap.com/courses/practicing-clean-core-extensibility-for-sap-s-4hana-cloud/explaining-extensibility-model-best-practices_e290f382-800e-40ef-a203-85a13115f487).

## What ABAP Cloud is

ABAP Cloud is a **way of developing**, not a cloud product. It can be used on-premise from release 2022. Its traits:

- Classes and objects are set to the language version **ABAP for Cloud Development**.
- The compiler rejects old statements: `WRITE`, `PERFORM`, `CALL SCREEN`, `OPEN DATASET`, Dynpro.
- The compiler rejects SAP objects that are not *released*.
- The programming model is RAP, the UI is Fiori, the tooling is ADT.

## Finding replacements

1. Open the old object in ADT and look at **Properties → API State**. If there is a "successor", it is shown there.
2. Search the [Cloudification Repository Viewer](https://sap.github.io/abap-atc-cr-cv-s4hc/).
3. Search for APIs at [api.sap.com](https://api.sap.com).

| Old | Replacement |
|---|---|
| `SELECT ... FROM bkpf` | `I_JournalEntry` |
| `SELECT ... FROM acdoca` | `I_JournalEntryItem` |
| `BAPI_ACC_DOCUMENT_POST` | `I_JournalEntryTP` |
| `sy-datum` | `cl_abap_context_info=>get_system_date( )` |
| `cl_http_client` | `cl_web_http_client_manager` |
| `BAL_LOG_*` | `cl_bali_log` |

## When there is no released API yet

Write a **wrapper**: a classic class around the BAPI, which you release yourself (C1 contract) so ABAP Cloud code can call it. When SAP later releases an official API, you only replace the inside of the wrapper.

```abap
" Clean interface seen by cloud code
INTERFACE zif_journal_poster PUBLIC.
  METHODS post IMPORTING is_journal     TYPE zif_journal_types=>ty_journal
               RETURNING VALUE(rs_key)  TYPE zif_journal_types=>ty_key
               RAISING   zcx_journal_error.
ENDINTERFACE.
```

This is an anti-corruption layer, a pattern you already know from microservices.

::lat Classify
Assign a level: (1) a class that calls I_JournalEntryTP, (2) a report that calls BAPI_ACC_DOCUMENT_POST, (3) a program that SELECTs from an internal SAP table with no official view, (4) an UPDATE on BSEG.
::jawab
(1) A. (2) B, because that BAPI is a documented classic API; confirm its status in the Cloudification Repository. (3) Generally C. (4) D.
::end

::quiz Can ABAP Cloud be used on S/4HANA on-premise?
- No, only in the cloud
+ Yes, from release 2022
- Yes, on every release including ECC
> ABAP Cloud is a development model. For on-premise, SAP recommends it from S/4HANA 2022.
::end

@@ rap1 | ABAP modern | RAP basics: SAP's Spring Boot | 20 | Modern
**RAP (ABAP RESTful Application Programming Model)** is the official framework for building transactional applications and APIs. If you understand Spring Boot, RAP will click fastest.

::java
| Spring Boot | RAP |
|---|---|
| `@Entity` | CDS root view entity |
| DTO | CDS projection view |
| `JpaRepository` | Managed scenario, automatic CRUD |
| `@Service` + validation | Behavior definition + behavior implementation |
| `@Transactional` | Interaction phase, then save sequence |
| `@RestController` | Service definition + service binding |
| `@Version` | ETag |
| Swagger UI | Fiori Elements preview |
::end

## Object layers

{{D:rap}}

## Root view

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Loan'
define root view entity ZR_Loan
  as select from zloan
{
  key loan_uuid             as LoanUuid,
      loan_id               as LoanId,
      customer_name         as CustomerName,
      @Semantics.amount.currencyCode: 'Currency'
      principal             as Principal,
      currency              as Currency,
      status                as Status,
      @Semantics.user.createdBy: true
      created_by            as CreatedBy,
      @Semantics.systemDateTime.createdAt: true
      created_at            as CreatedAt,
      @Semantics.systemDateTime.localInstanceLastChangedAt: true
      local_last_changed_at as LocalLastChangedAt,
      @Semantics.systemDateTime.lastChangedAt: true
      last_changed_at       as LastChangedAt
}
```

## Behavior definition

```abap
managed implementation in class zbp_r_loan unique;
strict ( 2 );

define behavior for ZR_Loan alias Loan
persistent table zloan
lock master
authorization master ( instance )
etag master LocalLastChangedAt
{
  create;
  update;
  delete;

  field ( numbering : managed, readonly ) LoanUuid;
  field ( mandatory ) CustomerName, Principal, Currency;
  field ( readonly ) Status, CreatedBy, CreatedAt, LocalLastChangedAt, LastChangedAt;

  mapping for zloan
  {
    LoanUuid           = loan_uuid;
    LoanId             = loan_id;
    CustomerName       = customer_name;
    Principal          = principal;
    Currency           = currency;
    Status             = status;
    CreatedBy          = created_by;
    CreatedAt          = created_at;
    LocalLastChangedAt = local_last_changed_at;
    LastChangedAt      = last_changed_at;
  }
}
```

With this alone you already have full CRUD, locking and ETag, without writing any SQL.

## Managed or unmanaged

| Scenario | When |
|---|---|
| **Managed** | Your own table. The framework does INSERT/UPDATE |
| **Managed + unmanaged save** | Automatic CRUD, but saving goes through a BAPI |
| **Unmanaged** | Wraps legacy logic completely |

## Generator

In ADT, right-click the table → **Generate ABAP Repository Objects** → choose OData UI Service. All layers are created in seconds, like Spring Initializr plus CRUD scaffolding. The best way to learn: generate, then read the result.

::lat Your first application
Create table `zloan_<initials>` with a UUID key and admin fields, run the generator, publish the service binding, then click Preview.
::jawab
Order: table → activate → Generate Objects → check the names → Finish → open the service binding → **Publish** → select the entity → **Preview**. A Fiori list report app opens in the browser. If the Create button does not appear, check `use create;` in the projection behavior. All of this can be done in the free cloud trial.
::end

::quiz In managed RAP, who writes the INSERT into the table?
- You, in the behavior class
+ The RAP framework
- The service binding
> Like JpaRepository.save(). You focus on validations and business actions.
::end

::quiz A legacy table may only be filled through a BAPI. Which scenario?
- Pure managed
+ Managed with unmanaged save, or unmanaged
- RAP cannot be used
> The framework still handles the buffer and drafts; you decide how to save.
::end

@@ rap2 | ABAP modern | Advanced RAP: validations, determinations, actions, drafts | 20 | Modern
## Adding business logic in the BDEF

```abap
  determination setInitialStatus on modify { create; }
  validation checkPrincipal on save { create; field Principal; }

  action ( features : instance ) approve result [1] $self;
  internal action recalcSchedule;
```

| Concept | When it runs | Equivalent |
|---|---|---|
| Determination | Fills values automatically | `@PrePersist` |
| Validation | Before saving, can reject | `@Valid` + validator |
| Action | Called by user or API | `POST /loans/{id}/approve` |
| Feature control | Whether a button is enabled | `@PreAuthorize` + state machine |
| Side effects | Refreshes fields in the UI | - |

## Implementation

```abap
CLASS lhc_loan DEFINITION INHERITING FROM cl_abap_behavior_handler.
  PRIVATE SECTION.
    METHODS checkPrincipal FOR VALIDATE ON SAVE
      IMPORTING keys FOR Loan~checkPrincipal.
    METHODS approve FOR MODIFY
      IMPORTING keys FOR ACTION Loan~approve RESULT result.
ENDCLASS.

CLASS lhc_loan IMPLEMENTATION.
  METHOD checkPrincipal.
    READ ENTITIES OF ZR_Loan IN LOCAL MODE
      ENTITY Loan FIELDS ( Principal ) WITH CORRESPONDING #( keys )
      RESULT DATA(loans).

    LOOP AT loans INTO DATA(loan).
      IF loan-Principal <= 0.
        APPEND VALUE #( %tky = loan-%tky ) TO failed-loan.
        APPEND VALUE #( %tky = loan-%tky
                        %msg = new_message_with_text(
                                 severity = if_abap_behv_message=>severity-error
                                 text     = 'Loan principal must be greater than 0' )
                        %element-Principal = if_abap_behv=>mk-on )
          TO reported-loan.
      ENDIF.
    ENDLOOP.
  ENDMETHOD.

  METHOD approve.
    MODIFY ENTITIES OF ZR_Loan IN LOCAL MODE
      ENTITY Loan UPDATE FIELDS ( Status )
      WITH VALUE #( FOR key IN keys ( %tky = key-%tky Status = 'A' ) ).

    READ ENTITIES OF ZR_Loan IN LOCAL MODE
      ENTITY Loan ALL FIELDS WITH CORRESPONDING #( keys )
      RESULT DATA(loans).
    result = VALUE #( FOR loan IN loans ( %tky = loan-%tky %param = loan ) ).
  ENDMETHOD.
ENDCLASS.
```

Three parameters that appear everywhere:

- `keys`: the list of instances being processed. **Always plural**, never assume one.
- `failed`: rejected instances.
- `reported`: messages for the user.

## Two phases

The first is the **interaction phase**: all changes are still in the *transactional buffer*, like the persistence context in JPA. The second is the **save sequence**, which runs when the user presses Save or code calls `COMMIT ENTITIES`.

{{D:rap_save}}

::warn
Inside RAP, `COMMIT WORK`, `ROLLBACK WORK` and BAPIs that commit by themselves are **forbidden**. The framework owns the transaction. Breaking this results in a `BEHAVIOR_ILLEGAL_STATEMENT` dump.
::end

## Draft

```abap
managed implementation in class zbp_r_loan unique;
strict ( 2 );
with draft;

define behavior for ZR_Loan alias Loan
persistent table zloan
draft table zloan_d
lock master total etag LastChangedAt
...
  draft action Edit;
  draft action Activate optimized;
  draft action Discard;
  draft action Resume;
  draft determine action Prepare { validation checkPrincipal; }
```

A draft keeps the user's unfinished input in a separate table. The user can close the browser and continue tomorrow. Validations only have to pass at Activate.

{{D:draft}}

## Parent-child

`composition [0..*] of ZR_LoanItem as _Item` in the root and `association to parent ZR_Loan` in the child. Deleting the parent deletes the children automatically, like `cascade = ALL, orphanRemoval = true`.

::lat Prevent double approval
The Approve button must be disabled when the status is already `A`. Which method do you implement?
::jawab
Instance feature control:
```abap
METHOD get_instance_features.
  READ ENTITIES OF ZR_Loan IN LOCAL MODE
    ENTITY Loan FIELDS ( Status ) WITH CORRESPONDING #( keys )
    RESULT DATA(loans).
  result = VALUE #( FOR loan IN loans
    ( %tky = loan-%tky
      %action-approve = COND #( WHEN loan-Status = 'A'
                                THEN if_abap_behv=>fc-o-disabled
                                ELSE if_abap_behv=>fc-o-enabled ) ) ).
ENDMETHOD.
```
This applies both in the UI and when the API is called directly.
::end

::quiz Why must the `keys` parameter always be LOOPed over?
- Because the syntax requires it
+ Because the framework can send many instances at once
- Because their order is random
> Processing only keys[ 1 ] is a bug that shows up only when a user selects several rows.
::end

::quiz COMMIT WORK inside a RAP action will...
- Speed up saving
- Be ignored
+ Cause a dump
> RAP controls the transaction, just as you do not call connection.commit() inside @Transactional.
::end

@@ eml | ABAP modern | EML: calling business objects from ABAP | 12 | Modern
**EML (Entity Manipulation Language)** is the syntax for using a RAP BO from ABAP code, yours or SAP's. It is a "service layer client" built into the language.

```abap
" READ
READ ENTITIES OF ZR_Loan
  ENTITY Loan
  FIELDS ( CustomerName Principal )
  WITH VALUE #( ( LoanUuid = lv_uuid ) )
  RESULT DATA(lt_loan)
  FAILED DATA(ls_failed).

" CREATE
MODIFY ENTITIES OF ZR_Loan
  ENTITY Loan
  CREATE FIELDS ( CustomerName Principal Currency )
  WITH VALUE #( ( %cid = 'L1'
                  CustomerName = 'Budi'
                  Principal    = '5000000'
                  Currency     = 'IDR' ) )
  MAPPED   DATA(ls_mapped)
  FAILED   DATA(ls_failed_m)
  REPORTED DATA(ls_reported_m).

" SAVE
IF ls_failed_m IS INITIAL.
  COMMIT ENTITIES RESPONSE OF ZR_Loan
    FAILED   DATA(ls_failed_c)
    REPORTED DATA(ls_reported_c).
ELSE.
  ROLLBACK ENTITIES.
ENDIF.

" ACTION
MODIFY ENTITIES OF ZR_Loan
  ENTITY Loan EXECUTE approve FROM VALUE #( ( LoanUuid = lv_uuid ) )
  RESULT DATA(lt_result)
  FAILED DATA(ls_failed_a).
```

| Symbol | Meaning |
|---|---|
| `%cid` | Temporary ID from the caller, used to match results |
| `%tky` | Full key (including the draft indicator) |
| `%data` | All data fields |
| `%control` | Marks which fields are filled |
| `%param` | Parameter or result of an action |
| `%msg` | Message object |
| `%pid` | Temporary ID for late numbering |

::java
`MODIFY` = `repository.save()` into the persistence context. `COMMIT ENTITIES` = `flush()` + commit. Both can fail, so **both must be checked**: FAILED from MODIFY and FAILED from COMMIT.
::end

## Late numbering

Some SAP BOs assign the number only at save time. The final number is retrieved with `CONVERT KEY` between `COMMIT ENTITIES BEGIN` and `END`, or from the commit response. You will use this in the modern GL posting chapter.

## IN LOCAL MODE

Used only **inside** the BO's own implementation. It bypasses authorisation checks and feature control so that internal logic is not blocked.

::lat Create 3 loans at once
Use one MODIFY to create 3 instances, then print each UUID.
::jawab
Fill `WITH VALUE #( ( %cid = 'L1' ... ) ( %cid = 'L2' ... ) ( %cid = 'L3' ... ) )`, then:
```abap
LOOP AT ls_mapped-loan INTO DATA(ls_map).
  out->write( |{ ls_map-%cid } -> { ls_map-LoanUuid }| ).
ENDLOOP.
```
`%cid` must be unique within each request.
::end

::quiz MODIFY ENTITIES succeeded with no FAILED, but the data is not in the table. Why?
- Wrong entity name
+ COMMIT ENTITIES is missing, or the commit failed and was not checked
- RAP does not save to the DB
> Validations on save only run at commit time.
::end

@@ odata | ABAP modern | Services, OData and Fiori Elements | 14 | Modern
## From CDS to API

```abap
@EndUserText.label: 'Loan service'
define service ZUI_LOAN {
  expose ZC_Loan     as Loan;
  expose ZC_LoanItem as LoanItem;
}
```

Then create a **service binding** and choose its type:

| Binding | For |
|---|---|
| OData V4 - UI | Fiori applications |
| OData V4 - Web API | Calls from other systems, for example Spring Boot |
| OData V2 | Legacy compatibility |

## OData in 2 minutes

OData is REST with standard queries:

```http
GET  /Loan?$filter=Status eq 'A' and Principal gt 1000000&$top=20&$orderby=Principal desc
GET  /Loan(LoanUuid=...)?$expand=_Item
POST /Loan
POST /Loan(...)/com.sap.gateway.srvd.zui_loan.v0001.approve
```

Filtering, paging, sorting and expand come free from the framework. You do not write endpoints one by one.

## Calling it from Spring Boot

Write requests need a **CSRF token** when session or basic auth is used:

```java
// 1. Get the token
ResponseEntity<String> res = rest.exchange(baseUrl, HttpMethod.GET,
    new HttpEntity<>(headers("X-CSRF-Token", "Fetch")), String.class);
String token = res.getHeaders().getFirst("x-csrf-token");
List<String> cookies = res.getHeaders().get(HttpHeaders.SET_COOKIE);

// 2. Send the POST with the same token AND cookie
HttpHeaders h = new HttpHeaders();
h.set("X-CSRF-Token", token);
h.put(HttpHeaders.COOKIE, cookies.stream().map(c -> c.split(";", 2)[0]).toList());
h.setContentType(MediaType.APPLICATION_JSON);
rest.exchange(baseUrl + "/Loan", HttpMethod.POST, new HttpEntity<>(body, h), String.class);
```

A 403 "CSRF token validation failed" is almost always because the session cookie was not sent along.

## Fiori Elements

UI templates driven by annotations: List Report, Object Page, Worklist, Analytical List Page. For internal CRUD applications this is enough and needs no frontend developer. For special screens, use freestyle SAPUI5 or *building blocks*.

## Activation on on-premise systems

- OData V4: publish through T-code `/IWFND/V4_ADMIN`.
- OData V2: `/IWFND/MAINT_SERVICE`.
- The HTTP node is active in `SICF`.
- Errors: `/IWFND/ERROR_LOG`, and also check `/IWBEP/ERROR_LOG` on the backend.

Older systems make heavy use of **SEGW** (Gateway Service Builder) with `*_DPC_EXT` and `*_MPC_EXT` classes. If you need to change them, the logic is in the method redefinitions in `DPC_EXT`.

::lat Write the URL
Fetch the 10 largest active loans with their instalments, only the ID, name and principal columns.
::jawab
```http
GET /Loan?$filter=Status eq 'A'&$orderby=Principal desc&$top=10
    &$select=LoanId,CustomerName,Principal&$expand=_Item
```
::end

::quiz A Java microservice needs to create data through RAP. Which binding is right?
- OData V4 UI
+ OData V4 Web API
- OData V2 UI
> A Web API carries no UI metadata and has a more stable contract for integration.
::end

@@ enhance | ABAP modern | Enhancements: BAdIs, exits and custom fields | 14 | Keduanya
Ways to inject logic into SAP standard processes, from most to least recommended:

| Technique | Form | Level |
|---|---|---|
| **Key user extensibility** | Fields and logic through Fiori apps, no ADT | A |
| **Released BAdI** | Implement an interface at an official point | A |
| **Classic BAdI** (`SE18`/`SE19`) | Same, but not released | B |
| **User exit / customer exit** (`CMOD`, `SMOD`) | Empty include or FM to fill in | B |
| **FI validation/substitution** (`GGB0`, `GGB1`) | Configured posting rules | B |
| **Implicit enhancement** | Injected at the start or end of an SAP method | D |
| **Modification** | Changing SAP code with an access key | D |

::java
A BAdI ≈ an interface + `ServiceLoader`/Spring bean that the framework calls at a specific point. You supply the implementation, SAP calls it.
::end

## A BAdI example

```abap
CLASS zcl_im_check_journal DEFINITION PUBLIC FINAL CREATE PUBLIC.
  PUBLIC SECTION.
    INTERFACES if_badi_interface.
    INTERFACES zif_ex_journal_check.   " interface milik BAdI
ENDCLASS.

CLASS zcl_im_check_journal IMPLEMENTATION.
  METHOD zif_ex_journal_check~check.
    IF is_header-header_text IS INITIAL.
      APPEND VALUE #( type = 'E' id = 'ZFI' number = '010' ) TO ct_messages.
    ENDIF.
  ENDMETHOD.
ENDCLASS.
```

## How to find a BAdI

1. Debug: breakpoint in `CL_EXITHANDLER=>GET_INSTANCE` (classic BAdIs), run the transaction, watch the names that pass through.
2. Statement breakpoint on `GET BADI` (new BAdIs).
3. Search the SAP Help documentation or ADT: **Released Objects → BAdI definition**.

## Adding fields

- **Append structure**: `ZZ...` fields on standard tables that allow it.
- **CI_COBL**: extra fields in the accounting coding block, used so that custom fields reach ACDOCA.
- **Custom Fields app**: the key user way, which automatically propagates the field to supported CDS views, UIs and APIs.

::warn
Code in a posting BAdI runs for **every** posting, including MM, SD and payroll. Restrict it in the first lines by company code, document type or T-code. Do not COMMIT, do not call HTTP, and do not let exceptions escape.
::end

::lat Pick the technique
"All manual journals with document type SA must have a reference." What is the lightest technique?
::jawab
No code: set the Reference field to **required** in the document type configuration (`OBA7`, option *Reference number*). If the rule is more complex, use an FI validation (`GGB0`/`OB28`). Only if that is not enough, a BAdI. In SAP, check configuration before writing code.
::end

::quiz Which technique is the riskiest during upgrades?
- Released BAdI
+ Modification of SAP code
- Key user field
> Modifications have to be reviewed one by one at every upgrade (SPAU).
::end

@@ auth | ABAP modern | Authorisation | 10 | Keduanya
## Concepts

- **Authorization object**: a rule with several fields. For example `F_BKPF_BUK` has the fields `BUKRS` (company code) and `ACTVT` (activity).
- **Role** (`PFCG`): a set of authorisation values plus a menu. Assigned to users.
- **ACTVT**: 01 create, 02 change, 03 display, 06 delete.

```abap
AUTHORITY-CHECK OBJECT 'F_BKPF_BUK'
  ID 'BUKRS' FIELD lv_company_code
  ID 'ACTVT' FIELD '01'.
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( textid = zcx_loan_error=>no_auth ).
ENDIF.
```

::java
Role + object ≈ `hasAuthority("JOURNAL_CREATE")` plus a data attribute (company code). So the model is ABAC from the start, not just RBAC. And it is **not automatic**: if you do not write the check, there is no check.
::end

## At each layer

| Layer | How |
|---|---|
| T-code | `S_TCODE`, automatic |
| CDS read | Access control (DCL) |
| RAP write | `get_global_authorizations`, `get_instance_authorizations` |
| OData service | Objects `S_SERVICE` / `S_START` |
| AL11 files | `S_DATASET` |
| RFC | `S_RFC` |
| Job | `S_BTCH_JOB` |

## Debugging access problems

1. A user gets a "not authorized" message.
2. Ask the user to open `SU53` immediately. It shows the failing object and values.
3. For more detail, trace with `STAUTHTRACE`.
4. Send the result to the security team to add to the role.

::warn
Automated postings from an interface use a **technical user** (type System or Communication). Do not give it `SAP_ALL`. Give only the company codes, document types and RFCs/services it needs. Auditors always check this.
::end

::lat Check in RAP
Only users with ACTVT 02 may Approve. In which method do you check it?
::jawab
`get_instance_authorizations` (if it depends on data) or `get_global_authorizations` (if it is general). In the BDEF: `authorization master ( instance )`. Set `result` with `%action-approve = if_abap_behv=>auth-unauthorized` when the AUTHORITY-CHECK fails.
::end

::quiz Which T-code shows the last failed authorisation check?
- SU01
+ SU53
- SM30
> SU53 shows the object, field and value required versus what the user has.
::end

@@ test | ABAP modern | ABAP Unit, test doubles and ATC | 14 | Keduanya
## Unit tests

```abap
CLASS ltd_repo DEFINITION FOR TESTING.
  PUBLIC SECTION.
    INTERFACES zif_loan_repo.
ENDCLASS.
CLASS ltd_repo IMPLEMENTATION.
  METHOD zif_loan_repo~find_active.
    rt_loan = VALUE #( ( loan_id = '1' principal = 100 )
                       ( loan_id = '2' principal = 250 ) ).
  ENDMETHOD.
ENDCLASS.

CLASS ltc_service DEFINITION FOR TESTING
  DURATION SHORT RISK LEVEL HARMLESS.
  PRIVATE SECTION.
    DATA mo_cut TYPE REF TO zcl_loan_service.
    METHODS setup.
    METHODS total_sums_all FOR TESTING RAISING cx_static_check.
ENDCLASS.
CLASS ltc_service IMPLEMENTATION.
  METHOD setup.
    mo_cut = NEW #( NEW ltd_repo( ) ).
  ENDMETHOD.
  METHOD total_sums_all.
    cl_abap_unit_assert=>assert_equals( act = mo_cut->total_active( )
                                        exp = 350 ).
  ENDMETHOD.
ENDCLASS.
```

| JUnit / Mockito | ABAP |
|---|---|
| `@Test` | `FOR TESTING` |
| `@BeforeEach` | `setup` |
| `@BeforeAll` | `class_setup` |
| `assertEquals` | `cl_abap_unit_assert=>assert_equals` |
| `mock()` | `cl_abap_testdouble=>create( 'ZIF_X' )` |
| H2 / Testcontainers | `cl_osql_test_environment`, `cl_cds_test_environment` |

## Mocking the database

```abap
CLASS-DATA go_env TYPE REF TO if_osql_test_environment.

METHOD class_setup.
  go_env = cl_osql_test_environment=>create( VALUE #( ( 'ZLOAN_HDR' ) ) ).
ENDMETHOD.

METHOD setup.
  go_env->clear_doubles( ).
  DATA lt_data TYPE STANDARD TABLE OF zloan_hdr.
  lt_data = VALUE #( ( loan_id = '1' status = 'A' principal = 100 ) ).
  go_env->insert_test_data( lt_data ).
ENDMETHOD.

METHOD class_teardown.
  go_env->destroy( ).
ENDMETHOD.
```

Every `SELECT` on `ZLOAN_HDR` in the class under test is automatically redirected to the test double. Production code does not need to change.

## RAP integration tests

Use EML in the test, plus `cl_botd_txbufdbl_bo_test_env` or `cl_botd_mockemlapi_bo_test_env` to mock other BOs such as `I_JournalEntryTP`.

## ATC: SAP's SonarQube

The **ABAP Test Cockpit** checks performance, security, S/4HANA readiness and the clean core level. Right-click an object → Run As → ATC. Many companies require a clean ATC run before a transport can be released.

For code style, read [Clean ABAP](https://github.com/SAP/styleguides) and use the **ABAP cleaner** plugin.

::lat A test that fails first
Write a test for the rule "principal 0 must be rejected" on the method `validate( iv_principal )`, which raises `zcx_loan_error`.
::jawab
```abap
METHOD zero_principal_rejected.
  TRY.
      mo_cut->validate( 0 ).
      cl_abap_unit_assert=>fail( 'Should have been rejected' ).
    CATCH zcx_loan_error.
      " as expected
  ENDTRY.
ENDMETHOD.
```
::end

::quiz What is cl_osql_test_environment for?
- Filling dummy data in PRD
+ Replacing database tables with test doubles during a test
- Measuring SQL performance
> Like an in-memory database for tests, without touching real data.
::end
