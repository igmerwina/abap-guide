@@ fi | Finance dan GL | Accounting concepts for developers | 18 | Konsep
Before writing posting code, you need to understand what is being posted. Relax, you only need a little.

## The single rule: debit = credit

Every transaction is recorded in at least two accounts, and the totals must be equal.

Example: a company disburses a Rp10,000,000 loan to a customer through the bank, with a Rp100,000 admin fee deducted up front.

| Account | Debit | Credit |
|---|---|---|
| Loan receivable | 10,000,000 | |
| Bank | | 9,900,000 |
| Admin income | | 100,000 |

| Account type | Increases on | Examples |
|---|---|---|
| Asset | Debit | Cash, bank, receivables |
| Expense | Debit | Salaries, rent |
| Liability | Credit | Payables |
| Equity | Credit | Paid-in capital |
| Revenue | Credit | Interest, admin fees |

## Organisational structure in SAP

| Term | Field | Meaning |
|---|---|---|
| Company code | `BUKRS` | Legal entity with its own financial statements |
| Chart of accounts | `KTOPL` | The list of accounts |
| GL account | `HKONT` / `RACCT` | One account, 10 digits |
| Fiscal year / period | `GJAHR` / `MONAT` | Accounting year and month |
| Ledger | `RLDNR` | A book. `0L` = leading ledger |
| Cost center | `KOSTL` | Unit that bears costs |
| Profit center | `PRCTR` | Unit that earns profit |
| Document type | `BLART` | SA = GL journal, KR = vendor invoice, DR = customer invoice |
| Posting key | `BSCHL` | 40 = GL debit, 50 = GL credit |

## Anatomy of a document

- **Header** (`BKPF`): number, company code, document date, posting date, type, reference, currency.
- **Items** (`ACDOCA`, also `BSEG`): account, amount, cost center, text.

Document key: **company code + document number + fiscal year**. The number alone is not unique. This matters when you store references in a Java system.

{{D:dokumen}}

Three dates that are often confused:

| Field | Meaning |
|---|---|
| `BLDAT` document date | Date on the source evidence |
| `BUDAT` posting date | Determines the reporting period |
| `CPUDT` entry date | When it was entered into the system |

## ACDOCA

The Universal Journal stores one row per item per ledger, complete with the CO dimensions.

```abap
SELECT FROM I_JournalEntryItem
  FIELDS GLAccount,
         CompanyCodeCurrency,
         SUM( AmountInCompanyCodeCurrency ) AS Saldo
  WHERE CompanyCode = '1000'
    AND Ledger      = '0L'
    AND FiscalYear  = '2026'
  GROUP BY GLAccount, CompanyCodeCurrency
  INTO TABLE @DATA(lt_saldo).
```

::warn
Always filter on `Ledger`. Without it, if the company has more than one ledger, amounts are counted several times. Debits are stored as positive, credits as negative.
::end

## Reconciliation accounts and sub-ledgers

Payables and receivables are recorded per vendor or customer in a **sub-ledger**, which flows automatically into a **reconciliation account** in the GL. You **cannot** post directly to a reconciliation account with a GL line. Use a vendor or customer line.

{{D:rekon}}

## Periods

Periods are opened and closed in `OB52`. Posting into a closed period is rejected with F5 201. Interfaces must be ready for this at the start of a month.

## Daily T-codes

| T-code | Function |
|---|---|
| `FB50` | Enter a GL journal |
| `FB03` | Display a document |
| `FB08` | Reversal |
| `FS00` | GL account master |
| `FAGLB03` / `FAGLL03` | Account balance and line items |
| `OB52` | Open/close periods |

::lat Make the journal entry
A customer pays a Rp1,200,000 instalment: Rp1,000,000 principal and Rp200,000 interest, into the bank. Write the debits and credits, then try it in the simulator in the next chapter.
::jawab
Debit Bank 1,200,000. Credit Loan receivable 1,000,000. Credit Interest income 200,000. Total debit = total credit = 1,200,000.
::end

::quiz What is the unique key of an accounting document?
- Document number
- Document number + date
+ Company code + document number + fiscal year
> The same number can appear again in another year or company code.
::end

::quiz Posting date and document date: which determines the reporting period?
+ Posting date (BUDAT)
- Document date (BLDAT)
- Entry date (CPUDT)
> The document date is only the date on the source evidence.
::end

@@ glbapi | Finance dan GL | GL posting with a BAPI | 20 | Klasik
`BAPI_ACC_DOCUMENT_POST` is the most common posting BAPI in SAP projects. With this one function you can post GL, payables, receivables and tax.

## Try the logic first

This simulator imitates SAP's basic checks. Change the numbers, make them unbalanced, then clear the cost center on the expense account.

{{SIM_GL}}

## Parameter structure

| Parameter | Content |
|---|---|
| `DOCUMENTHEADER` | Header: company code, dates, type |
| `ACCOUNTGL` | GL lines |
| `ACCOUNTPAYABLE` | Vendor lines |
| `ACCOUNTRECEIVABLE` | Customer lines |
| `ACCOUNTTAX` | Tax lines |
| `CURRENCYAMOUNT` | **Amounts** for all lines |
| `EXTENSION2` | Extra fields, processed by BAdI `ACC_DOCUMENT` |
| `RETURN` | Messages |

The key point: accounts and amounts are in **different tables**, linked by `ITEMNO_ACC`.

## Complete code

```abap
TYPES tt_gl  TYPE STANDARD TABLE OF bapiacgl09 WITH EMPTY KEY.
TYPES tt_cur TYPE STANDARD TABLE OF bapiaccr09 WITH EMPTY KEY.
TYPES tt_ret TYPE STANDARD TABLE OF bapiret2   WITH EMPTY KEY.

DATA lv_obj_key TYPE bapiache09-obj_key.
DATA lt_return  TYPE tt_ret.

DATA(ls_header) = VALUE bapiache09(
  bus_act    = 'RFBU'
  username   = sy-uname
  comp_code  = '1000'
  doc_date   = sy-datum
  pstng_date = sy-datum
  doc_type   = 'SA'
  ref_doc_no = 'LOAN-000123'
  header_txt = 'Loan disbursement' ).

DATA(lt_gl) = VALUE tt_gl(
  ( itemno_acc = '1' gl_account = |{ '113100' ALPHA = IN WIDTH = 10 }|
    item_text = 'Loan receivable' )
  ( itemno_acc = '2' gl_account = |{ '111200' ALPHA = IN WIDTH = 10 }|
    item_text = 'Bank' )
  ( itemno_acc = '3' gl_account = |{ '410500' ALPHA = IN WIDTH = 10 }|
    item_text = 'Admin income' profit_ctr = '0000001000' ) ).

" Debit positif, kredit negatif
DATA(lt_amount) = VALUE tt_cur(
  ( itemno_acc = '1' currency = 'IDR' amt_doccur = '10000000' )
  ( itemno_acc = '2' currency = 'IDR' amt_doccur = '-9900000' )
  ( itemno_acc = '3' currency = 'IDR' amt_doccur = '-100000' ) ).

" 1. Simulasi dulu
CALL FUNCTION 'BAPI_ACC_DOCUMENT_CHECK'
  EXPORTING documentheader = ls_header
  TABLES    accountgl      = lt_gl
            currencyamount = lt_amount
            return         = lt_return.

IF NOT line_exists( lt_return[ type = 'E' ] )
   AND NOT line_exists( lt_return[ type = 'A' ] ).

  " 2. Posting
  CLEAR lt_return.
  CALL FUNCTION 'BAPI_ACC_DOCUMENT_POST'
    EXPORTING documentheader = ls_header
    IMPORTING obj_key        = lv_obj_key
    TABLES    accountgl      = lt_gl
              currencyamount = lt_amount
              return         = lt_return.
ENDIF.

IF line_exists( lt_return[ type = 'E' ] ) OR line_exists( lt_return[ type = 'A' ] ).
  CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
ELSE.
  CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
  " 3. OBJ_KEY = nomor dokumen (10) + company code (4) + tahun (4)
  DATA(lv_belnr) = lv_obj_key(10).
  DATA(lv_bukrs) = lv_obj_key+10(4).
  DATA(lv_gjahr) = lv_obj_key+14(4).
ENDIF.
```

The account numbers above are only examples. Use accounts from your company's chart of accounts.

::warn
**Rupiah in BAPIs.** `AMT_DOCCUR` uses the external format, so enter the real value: 10000000 for ten million. Do not pass the raw value from a `CURR` column (stored as 100000.00). If the source is a CURR column, convert it first with `BAPI_CURRENCY_CONV_TO_EXTERNAL`. Getting this wrong puts every journal off by a factor of 100.
::end

## Errors you are sure to meet

| Message | Meaning | Fix |
|---|---|---|
| `RW 609` | Error in document (generic title) | Read the next message |
| `F5 702` | Balance is not zero | Check minus signs and rounding |
| `F5 201` | Period not open | `OB52` or change the posting date |
| `KI 235` | Account requires a CO object | Fill in cost center / internal order |
| `RW 605` | Document posted successfully | Do not forget to commit |

## Posting with a vendor

Replace one GL line with an `ACCOUNTPAYABLE` line:

```abap
DATA lt_ap TYPE STANDARD TABLE OF bapiacap09 WITH EMPTY KEY.
lt_ap = VALUE #( ( itemno_acc = '2'
                   vendor_no  = |{ '100045' ALPHA = IN WIDTH = 10 }|
                   pmnttrms   = '0001'
                   bline_date = sy-datum ) ).
```

`ITEMNO_ACC` must still be unique across all item tables.

::lat Post in DEV
On a DEV system, open `SE37` → `BAPI_ACC_DOCUMENT_CHECK`, fill in the header and two GL lines, and execute. Look at the RETURN table.
::jawab
If it is correct, RETURN contains `RW 614` of type S ("Document check - no errors"). To try POST and COMMIT from SE37, use the menu **Function Module → Execute → Test Sequences** and enter `BAPI_ACC_DOCUMENT_POST` followed by `BAPI_TRANSACTION_COMMIT`. If they are run separately, the commit does not apply to that posting.
::end

::quiz What links the account lines to their amounts in this BAPI?
- Row order
- GL account
+ ITEMNO_ACC
> ACCOUNTGL and CURRENCYAMOUNT are paired through the item number.
::end

::quiz How is a Rp500,000 credit written in AMT_DOCCUR?
- 500000 with indicator H
+ -500000
- -5000.00
> A minus sign means credit. The value is in external format, not shifted.
::end

@@ glrap | Finance dan GL | Modern GL posting with I_JournalEntryTP | 18 | Modern
The clean core replacement for the posting BAPI is the RAP business object **`I_JournalEntryTP`**. It is called with EML and suits ABAP Cloud code.

```abap
DATA lt_post TYPE TABLE FOR ACTION IMPORT i_journalentrytp~post.

TRY.
    DATA(lv_cid) = to_upper( cl_uuid_factory=>create_system_uuid( )->create_uuid_x16( ) ).
  CATCH cx_uuid_error.
    RETURN.
ENDTRY.

DATA(lv_today) = cl_abap_context_info=>get_system_date( ).

lt_post = VALUE #( (
  %cid   = lv_cid
  %param = VALUE #(
    companycode                = '1000'
    documentreferenceid        = 'LOAN-000123'
    createdbyuser              = sy-uname
    businesstransactiontype    = 'RFBU'
    accountingdocumenttype     = 'SA'
    documentdate               = lv_today
    postingdate                = lv_today
    accountingdocumentheadertext = 'Loan disbursement'
    _glitems = VALUE #(
      ( glaccountlineitem = '001' glaccount = '0000113100'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '10000000' ) ) )
      ( glaccountlineitem = '002' glaccount = '0000111200'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '-9900000' ) ) )
      ( glaccountlineitem = '003' glaccount = '0000410500'
        _currencyamount = VALUE #( ( currencyrole = '00' currency = 'IDR'
                                     journalentryitemamount = '-100000' ) ) ) ) ) ) ).

MODIFY ENTITIES OF i_journalentrytp
  ENTITY journalentry
  EXECUTE post FROM lt_post
  MAPPED   DATA(ls_mapped)
  FAILED   DATA(ls_failed)
  REPORTED DATA(ls_reported).

IF ls_failed IS NOT INITIAL.
  LOOP AT ls_reported-journalentry INTO DATA(ls_rep).
    out->write( ls_rep-%msg->if_message~get_text( ) ).
  ENDLOOP.
  ROLLBACK ENTITIES.
  RETURN.
ENDIF.

COMMIT ENTITIES BEGIN
  RESPONSE OF i_journalentrytp
  FAILED   DATA(ls_commit_failed)
  REPORTED DATA(ls_commit_reported).
COMMIT ENTITIES END.

IF ls_commit_failed IS INITIAL.
  " the document number is in the commit response
  LOOP AT ls_commit_reported-journalentry INTO DATA(ls_ok).
    out->write( |{ ls_ok-companycode } { ls_ok-accountingdocument } { ls_ok-fiscalyear }| ).
  ENDLOOP.
ENDIF.
```

::warn
This code is assembled from patterns in documentation and blogs, not from a run on your system. Field names in `%param` can differ between releases. In ADT, put the cursor inside `%param = VALUE #( )` and press `Ctrl+Space`, or open the behavior documentation of `I_JournalEntryTP` for the exact list. Also check the Rupiah amounts in `FB03` on your first posting.
::end

## Rules of the game

- The `Post` action only prepares the document in the buffer. Writing happens at COMMIT ENTITIES.
- Inside your own RAP BO, do **not** call COMMIT ENTITIES. Call `Post` from a determination on save (finalize phase), then fetch the final number with `CONVERT KEY` in the save phase.
- Debit positive, credit negative, the same as the BAPI.
- Vendor lines go through `_apitems`, customer lines through `_aritems`. Tax has its own node.

A complete example of wrapping it in your own RAP BO is in [this SAP blog](https://community.sap.com/t5/enterprise-resource-planning-blogs-by-sap/how-to-use-i-journalentrytp-in-custom-rap-bo/ba-p/13581164), and a migration example from the BAPI is at [Software Heroes](https://software-heroes.com/en/blog/abap-cloud-migration-example).

## Which one to choose

| Situation | Choice |
|---|---|
| S/4HANA 2022 or later, new code | `I_JournalEntryTP` |
| ECC or an old S/4 release | `BAPI_ACC_DOCUMENT_POST` |
| From an external system, synchronous or bulk | SOAP API **Journal Entry - Post** |
| A field you need is not yet supported by the BO | BAPI in a wrapper |

::java
From Spring Boot you have three routes: (1) the Journal Entry SOAP API through middleware, (2) your own OData Web API on RAP that calls `I_JournalEntryTP`, (3) RFC through SAP JCo to the BAPI. Option 2 is the most flexible for business validation and idempotency.
::end

## Reversal

The same BO has a `Reverse` action with the document key, the reason (`reversalreason`) and the posting date. A posted journal is **never deleted or edited**; it is reversed with a new document.

::lat A swappable wrapper
Design an interface so the application can move from the BAPI to `I_JournalEntryTP` without changing its callers.
::jawab
An interface `ZIF_JOURNAL_POSTER` with the method `post( is_journal ) → rs_key RAISING zcx_journal_error`, using **your own** types (not `bapiache09`). Two implementations: `ZCL_JOURNAL_POSTER_BAPI` and `ZCL_JOURNAL_POSTER_RAP`. A factory picks one based on configuration. The commit remains the caller's responsibility, and the interface documentation says so clearly.
::end

::quiz When is the document actually written when using I_JournalEntryTP?
- At EXECUTE post
+ At COMMIT ENTITIES
- At CREATE
> EXECUTE post only places it in the transactional buffer.
::end

@@ glrobust | Finance dan GL | Safe posting: idempotency, reversal, reconciliation | 16 | Keduanya
Posting once is easy. The hard part: posting 50,000 journals a night from an external system, with no duplicates and nothing lost.

## Idempotency

A sender will at some point resend because of a timeout. SAP does **not** reject duplicate journals automatically. Set up a log table:

```abap
define table zfi_post_log {
  key client      : abap.clnt not null;
  key source_sys  : abap.char(10) not null;
  key external_id : abap.char(40) not null;
  status          : abap.char(1);      // N new, S success, E error
  company_code    : bukrs;
  belnr           : belnr_d;
  gjahr           : gjahr;
  message         : abap.char(220);
  changed_at      : abp_lastchange_tstmpl;
}
```

The flow:

{{D:idempotency}}

Because the posting and the log are in the same LUW, both succeed or fail together.

::java
The same as an `idempotency_key` table in a payment service. `REF_DOC_NO` / the reference in the header is good for human searches, but must not be your only safeguard.
::end

## One error must not fail everything

```abap
LOOP AT lt_journal INTO DATA(ls_journal).
  TRY.
      DATA(ls_key) = lo_poster->post( ls_journal ).
      lo_log->success( iv_id = ls_journal-external_id is_key = ls_key ).
      CALL FUNCTION 'BAPI_TRANSACTION_COMMIT' EXPORTING wait = abap_true.
    CATCH zcx_journal_error INTO DATA(lx).
      CALL FUNCTION 'BAPI_TRANSACTION_ROLLBACK'.
      lo_log->error( iv_id = ls_journal-external_id iv_text = lx->get_text( ) ).
      COMMIT WORK.
  ENDTRY.
ENDLOOP.
```

Note the order inside CATCH: roll back first, then write the error log, then commit. Reversed, the error log is lost too.

## Reversal

- Screens: `FB08` for one document, `F.80` for mass reversal.
- BAPI: `BAPI_ACC_DOCUMENT_REV_POST` for documents created through the BAPI.
- RAP: the `Reverse` action.
- Fill in the reversal reason. Its configuration determines whether another date is allowed and whether *negative posting* is used.
- Documents from other modules (MM, SD) are cancelled in the originating module, not in FI.

## Daily reconciliation

| Check | Compare |
|---|---|
| Count | Rows in the file or message vs log entries S + E |
| Amount | Total source debit vs total ACDOCA debit |
| Stuck | Status N for more than 1 hour |

```abap
SELECT FROM zfi_post_log AS l
  INNER JOIN I_JournalEntryItem AS j
    ON  j~CompanyCode        = l~company_code
    AND j~AccountingDocument = l~belnr
    AND j~FiscalYear         = l~gjahr
  FIELDS l~source_sys, j~CompanyCodeCurrency,
         SUM( j~AmountInCompanyCodeCurrency ) AS total_debit
  WHERE l~status = 'S' AND j~Ledger = '0L' AND j~DebitCreditCode = 'S'
  GROUP BY l~source_sys, j~CompanyCodeCurrency
  INTO TABLE @DATA(lt_recon).
```

`DebitCreditCode`: `S` = Soll (debit), `H` = Haben (credit). German abbreviations.

## High volume

- One FI document is limited to 999 lines in BSEG. Beyond that, split the document or enable *summarization*.
- Combine small transactions into a daily summary journal per account. Keep the detail in the source system.
- Parallelise by company code, and watch out for locks on the number range.

::lat A real case
Spring Boot calls the posting API, times out after 30 seconds, then retries. It turns out the first call succeeded. What does the sender see with the design above?
::jawab
The retry carries the same `external_id`. SAP finds a log entry with status S and returns the same document number with HTTP 200. No duplicate journal. If the first posting is still running, the lock rejects it and the sender gets 409/423 to try again.
::end

::quiz What is the correct order in the CATCH block?
- Write error log → rollback → commit
+ Rollback → write error log → commit
- Commit → rollback
> A rollback after writing the log would remove that log too.
::end

::quiz A journal with a wrong amount has already been posted. How do you fix it?
- UPDATE BSEG
- Delete the document
+ Reverse it, then post the correct one
> Accounting documents must not be deleted, to preserve the audit trail.
::end
