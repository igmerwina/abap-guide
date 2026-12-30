@@ gui-menu | Referensi | Important menus in SAP GUI | 12 | Klasik
You can use SAP GUI through the **menu tree** (SAP Easy Access) or through the **command field** by typing a T-code. Developers usually use T-codes because they are faster. The menus shown depend on the system version and your role, so if a path below is not on your screen, use its T-code.

## Command field commands

| Type | Result |
|---|---|
| `/nSE80` | Close the current transaction, open `SE80` |
| `/oSE80` | Open `SE80` in a new window (session) |
| `/n` | Back to the start menu |
| `/o` | See the list of open sessions |
| `/i` | Close the current session |
| `/nex` | Log off everything without confirmation |
| `/h` | Turn on the debugger for the next action |

::warn
`/n` and `/nex` do not ask first. Unsaved data is lost.
::end

## Keyboard keys

| Key | Function |
|---|---|
| `Enter` | Confirm the entry, does not save yet |
| `Ctrl+S` | Save |
| `F3` | Back |
| `Shift+F3` | Exit |
| `F12` | Cancel |
| `F8` | Execute |
| `F1` | Field help |
| `F4` | List of possible values |
| `Ctrl+F2` | Syntax check in the editor |
| `Ctrl+F3` | Activate object |

The most useful trick: put the cursor in a field, press `F1`, then choose **Technical Information**. You see the table name, field name and program behind that screen.

## The System menu

The **System** menu is on almost every screen.

| Menu | Use |
|---|---|
| System, Status | See the T-code, program and screen currently open |
| System, User Profile, Own Data | Set date format, number format and default printer (`SU3`) |
| System, Services, Jobs | View background jobs |
| System, List, Save, Local File | Download report results to your computer |
| System, Utilities, Debug ABAP | Enter the debugger |
| Extras, Settings (in the start menu) | Show technical names (T-codes) in the menu tree |

## Menus for developers

| T-code | Menu | Content |
|---|---|---|
| `SE80` | Object Navigator | All objects on one screen |
| `SE11` | ABAP Dictionary | Tables, structures, data elements, domains |
| `SE38` | ABAP Editor | Programs and reports |
| `SE37` | Function Builder | Function modules and BAPIs |
| `SE24` | Class Builder | Classes and interfaces |
| `SE16N` | Data Browser | View table contents |
| `SE10` | Transport Organizer | Transport requests |
| `SE91` | Message Maintenance | Message texts |
| `SE93` | Maintain Transaction | Create and check T-codes |
| `SE18`, `SE19` | BAdI Builder | BAdI definitions and implementations |

The menu path is **Tools, ABAP Workbench**.

## Menus for troubleshooting

| T-code | Need |
|---|---|
| `ST22` | Program dumps |
| `SM21` | System log |
| `SM37` | Background jobs |
| `SLG1` | Application log |
| `SM12` | Locks |
| `SM13` | Failed updates |
| `SU53` | Failed authorisation check |
| `ST05` | SQL trace |
| `AL11` | Files on the server |
| `SM59` | RFC and HTTP connections |
| `WE02`, `BD87` | IDoc monitor |
| `SP01` | Print spool |

## Frequently requested Finance menus

| T-code | Need |
|---|---|
| `FB50` | Enter a GL journal |
| `FB03` | Display a document |
| `FB08` | Reverse a document |
| `FBL3N` | GL account line items |
| `FS00` | GL account master |
| `OB52` | Open and close periods |
| `SPRO` | All configuration |

In S/4HANA some of these screens have Fiori app replacements.

::lat Identify the screen you are on
Open `FB03`, then find out the program name and the field name of "Document Number" without asking anyone.
::jawab
Program and T-code: menu **System, Status**. Field name: put the cursor in Document Number, press `F1`, choose **Technical Information**.
::end

::quiz You are in `SE38` and want to open `SM37` without closing the editor. What do you type?
- /nSM37
+ /oSM37
- /iSM37
> `/o` opens a new session. `/n` closes the transaction you have open.
::end

@@ glosarium | Referensi | SAP and ABAP glossary | 15 | Konsep
Terms that often come up in meetings, specifications and tickets. Press `Ctrl K` to search.

## Systems and landscape

| Term | Plain meaning |
|---|---|
| ECC | The old generation of SAP ERP |
| S/4HANA | The current generation of SAP ERP, on the HANA database |
| Basis | The team or work of SAP system administration |
| Client | Data separator inside one system, column `MANDT` |
| Landscape | The chain of DEV, QAS and PRD systems |
| Transport request | A package of changes moved between systems |
| Package | Folder that groups development objects |
| T-code | Short code to open a transaction |
| Customizing | Configuring SAP behaviour through `SPRO`, without coding |
| SAP Note | Official fix or instruction from SAP |
| Clean core | Adding features without changing SAP standard code |

## Data and the ABAP language

| Term | Plain meaning |
|---|---|
| DDIC | ABAP Dictionary, where tables and types are defined |
| Domain | Technical rules of a value: type, length, choices |
| Data element | A field type with its labels |
| Structure | A set of fields, like a DTO |
| Internal table | A table in memory, like `List` or `Map` |
| Work area | The single row of data being processed |
| Field symbol | A pointer to existing data |
| `sy-subrc` | Result code of the last command, 0 means success |
| CDS view | A view definition with annotations |
| AMDP | An ABAP method containing SQLScript that runs in HANA |
| Dynpro | The classic SAP GUI screen technology |
| ALV | Standard table display with sorting and filtering |
| Dump | A program stopped by an error, viewed in `ST22` |

## Processes and runtime

| Term | Plain meaning |
|---|---|
| Work process | A worker on the application server that runs requests |
| Dialog | A process serving a user directly |
| Background job | A scheduled process without a screen |
| Variant | Saved selection screen input |
| LUW | One transaction unit: everything succeeds or everything is cancelled |
| Enqueue | SAP's logical lock |
| Number range | Generator of sequential document numbers |
| Spool | Print output queue |
| Application log | A log written by applications, viewed in `SLG1` |

## Extensions and integration

| Term | Plain meaning |
|---|---|
| RICEFW | Report, Interface, Conversion, Enhancement, Form, Workflow |
| BAPI | Official function module for accessing business objects |
| BAdI | Official insertion point for adding logic |
| User exit | The old way of enhancing |
| RFC | Calling a function on another system |
| IDoc | Structured message document for integration |
| ALE | Mechanism for distributing data between systems via IDoc |
| OData | REST API with standard rules |
| RAP | Framework for building modern business objects and services |
| EML | ABAP commands for using RAP business objects |
| Fiori | SAP's web interface |
| PI/PO | SAP's older integration middleware |
| Integration Suite | Integration middleware in the cloud |
| BDC | Filling in transaction screens automatically |
| ATC | Code quality checker |

## Finance

| Term | Plain meaning |
|---|---|
| Company code | One legal entity with its own books |
| Chart of accounts | The list of accounts in use |
| GL account | A general ledger account |
| Cost center | Where costs are charged |
| Profit center | A unit whose profit and loss is measured |
| Posting period | An accounting period open for entries |
| Document type | Kind of journal |
| Posting key | Code that determines debit or credit |
| Open item | An item not yet paid or matched |
| Reversal | A reversing journal that cancels another |
| `ACDOCA` | Universal Journal, the main journal table in S/4HANA |
| `BKPF`, `BSEG` | Accounting document header and items |

::lat Translate a ticket
"Journal failed in QAS, posting period not opened for company code 1000." Rewrite it in your own words.
::jawab
On the test system, the accounting period for legal entity 1000 is not yet open for entries. The FI team needs to open it, usually through `OB52`. This is not a bug in the code.
::end

::quiz What is the difference between a domain and a data element?
- There is none
+ A domain governs type and values, a data element gives meaning and labels
- Data elements are only for standard tables
> Several data elements can use the same domain.
::end

@@ tabel | Referensi | Important tables in SAP | 20 | Keduanya
SAP data is kept in thousands of tables. Below are the ones that come up most when reading reports, debugging or building interfaces. There is no need to memorise them. Use this as a map.

## How to read a table

| What you want to see | Open | Notes |
|---|---|---|
| Data contents | `SE16N` | Display only. Needs authorisation |
| Structure, keys and relations | `SE11` | The Key column marks the primary key |
| The table behind a field | `F1` then Technical Information | Fastest route from screen to table |
| Tables a program reads | `ST05` | SQL trace |

Three things that always apply:

1. Almost all business tables have `MANDT` (client). ABAP SQL filters it automatically, so do not write it in `WHERE`.
2. Documents are usually split in two: **header** (one row per document) and **items** (many rows). This is like `@OneToMany` in JPA.
3. Many code fields have a separate text table, selected by the language column `SPRAS`.

## Dictionary and development objects

| Table | Content | Main key | Used for |
|---|---|---|---|
| `T000` | List of clients | `MANDT` | Check clients and their settings |
| `TADIR` | Catalogue of all development objects | `PGMID`, `OBJECT`, `OBJ_NAME` | Find which package an object is in (`DEVCLASS`) |
| `TRDIR` | List of programs | `NAME` | Find `Z*` programs, author, change date |
| `TSTC` | List of T-codes | `TCODE` | Find the program behind a T-code (`PGMNA`) |
| `DD02L` | List of tables and structures | `TABNAME` | Check the kind of table |
| `DD03L` | Fields per table | `TABNAME`, `FIELDNAME` | Find tables that have a certain field |
| `E070` | Transport request header | `TRKORR` | Transport status and owner |
| `E071` | Objects inside a transport | `TRKORR`, `AS4POS` | Check which objects travel along |

## Organisation and Finance master data

| Table | Content | Main key | Frequently used fields |
|---|---|---|---|
| `T001` | Company codes | `BUKRS` | `BUTXT` name, `WAERS` currency, `KTOPL` chart of accounts |
| `SKA1` | GL accounts at chart of accounts level | `KTOPL`, `SAKNR` | Account type |
| `SKB1` | GL accounts at company code level | `BUKRS`, `SAKNR` | Settings per company |
| `SKAT` | GL account names | `SPRAS`, `KTOPL`, `SAKNR` | `TXT20`, `TXT50` |
| `T003` | Document types | `BLART` | Rules per document type |
| `CSKS` | Cost centers | `KOKRS`, `KOSTL`, `DATBI` | Valid until `DATBI` |
| `CEPC` | Profit centers | `PRCTR`, `DATBI`, `KOKRS` | Valid until `DATBI` |

## Accounting documents

| Table | Content | Main key | Frequently used fields |
|---|---|---|---|
| `BKPF` | Journal header | `BUKRS`, `BELNR`, `GJAHR` | `BLART`, `BUDAT`, `BLDAT`, `XBLNR` reference, `USNAM`, `STBLG` reversal number, `AWKEY` originating document key |
| `BSEG` | Journal items | `BKPF` key + `BUZEI` | `HKONT` account, `SHKZG` debit `S` or credit `H`, `DMBTR` local amount, `WRBTR` document amount, `KOSTL`, `AUGBL` clearing |
| `ACDOCA` | Universal Journal (S/4HANA) | `RLDNR`, `RBUKRS`, `GJAHR`, `BELNR`, `DOCLN` | `RACCT` account, `HSL` local amount, `WSL` transaction amount, `DRCRK`, `RCNTR`, `PRCTR`, `BUDAT` |

::warn
In `BKPF` and `BSEG`, amounts are always positive and the debit or credit side is in `SHKZG`. In `ACDOCA`, credit amounts are stored as negative. Misreading the sign is a common source of reconciliation differences.
::end

In S/4HANA, new reports should read `ACDOCA` or the official CDS views on top of it, for example `I_JournalEntry` and `I_JournalEntryItem`.

The old index tables for open and cleared items still show up often in code:

| Table | Content |
|---|---|
| `BSIS`, `BSAS` | GL account items: open, cleared |
| `BSID`, `BSAD` | Customer items: open, cleared |
| `BSIK`, `BSAK` | Vendor items: open, cleared |

## Customers, vendors and materials

| Table | Content | Main key |
|---|---|---|
| `BUT000` | Business Partner (S/4HANA) | `PARTNER` |
| `KNA1` | Customer, general data | `KUNNR` |
| `KNB1` | Customer per company code | `KUNNR`, `BUKRS` |
| `LFA1` | Vendor, general data | `LIFNR` |
| `LFB1` | Vendor per company code | `LIFNR`, `BUKRS` |
| `MARA` | Material, general data | `MATNR` |
| `MAKT` | Material names | `MATNR`, `SPRAS` |
| `MARC` | Material per plant | `MATNR`, `WERKS` |
| `MARD` | Stock per storage location | `MATNR`, `WERKS`, `LGORT` |

In S/4HANA, customers and vendors are created through transaction `BP`. `KNA1` and `LFA1` are still filled and can still be read.

## Purchasing, sales and warehousing

| Table | Content | Main key |
|---|---|---|
| `EKKO` | Purchase order header | `EBELN` |
| `EKPO` | Purchase order items | `EBELN`, `EBELP` |
| `MKPF` | Material document header (ECC) | `MBLNR`, `MJAHR` |
| `MSEG` | Material document items (ECC) | `MBLNR`, `MJAHR`, `ZEILE` |
| `MATDOC` | Material documents, header and items (S/4HANA) | `KEY1` to `KEY6`, searched by `MBLNR` |
| `VBAK` | Sales order header | `VBELN` |
| `VBAP` | Sales order items | `VBELN`, `POSNR` |
| `LIKP`, `LIPS` | Delivery header and items | `VBELN`, `POSNR` |
| `VBRK`, `VBRP` | Billing header and items | `VBELN`, `POSNR` |
| `PRCD_ELEMENTS` | Prices and conditions (replaces `KONV`) | `KNUMV`, `KPOSN` |

## Integration, jobs, users and logs

| Table | Content | Main key | Used for |
|---|---|---|---|
| `EDIDC` | IDoc header | `DOCNUM` | `STATUS`, `MESTYP`, direction `DIRECT` |
| `EDID4` | IDoc segment content | `DOCNUM`, `SEGNUM` | The data sent |
| `EDIDS` | IDoc status history | `DOCNUM`, `LOGDAT`, `LOGTIM`, `COUNTR` | Reason for failure |
| `TBTCO` | Background job status | `JOBNAME`, `JOBCOUNT` | `F` finished, `A` aborted, `R` running |
| `TBTCP` | Steps inside a job | `JOBNAME`, `JOBCOUNT`, `STEPCOUNT` | Program and variant |
| `USR02` | User logon data | `BNAME` | Lock status and validity |
| `AGR_USERS` | Roles per user | `AGR_NAME`, `UNAME` | Who has which role |
| `BALHDR` | Application log header | `LOGNUMBER` | `OBJECT`, `SUBOBJECT`. Read through `SLG1` |

::warn
`USR02` contains sensitive data. Access is restricted; do not export it or show it in custom reports.
::end

## Example header and item join

Find the journal items of one company code in the current month:

```abap
DATA(awal_bulan) = CONV d( |{ sy-datum(6) }01| ).

SELECT h~belnr, h~budat, h~blart,
       i~buzei, i~hkont, i~shkzg, i~dmbtr
  FROM bkpf AS h
  INNER JOIN bseg AS i
    ON  i~bukrs = h~bukrs
    AND i~belnr = h~belnr
    AND i~gjahr = h~gjahr
  WHERE h~bukrs = '1000'
    AND h~budat BETWEEN @awal_bulan AND @sy-datum
  INTO TABLE @DATA(items)
  UP TO 100 ROWS.
```

::java
This is the same as a `JOIN FETCH` between a header entity and its items. The difference is that the key is a composite of three columns, not a single `id`.
::end

::warn
Do not `INSERT`, `UPDATE` or `DELETE` SAP standard tables. Change data through a BAPI, an official API or a transaction, so validations and change history keep working. In ABAP Cloud, standard tables are read through released CDS views, not directly.
::end

::lat Trace from screen to table
Open a journal in `FB03`. Find the table and field name for the account number, then view the same row in `SE16N`.
::jawab
Put the cursor on the account, press `F1`, open Technical Information. In `SE16N` fill in `BUKRS`, `BELNR` and `GJAHR`. Fill all three, because a document number alone can repeat across years and company codes.
::end

::quiz Why should a `SELECT` on `BKPF` include `BUKRS`, `BELNR` and `GJAHR`?
- So that `MANDT` is filtered
+ Because the three together identify one document
- Because `BELNR` is not a field of `BKPF`
> The same document number can be used again in another year or company code.
::end
