@@ al11 | Integrasi | AL11 and files on the application server | 16 | Klasik
**AL11** is the T-code for viewing directories on the SAP application server. File-based integration is still very common: bank statement files, journal uploads, reports to regulators.

## Terms

| Term | Meaning |
|---|---|
| Application server file | A file on the SAP server's disk, viewed through `AL11` |
| Presentation server file | A file on the user's laptop |
| Logical path / file | Path alias in T-code `FILE`, so DEV/QAS/PRD can use different paths without code changes |
| `DIR_TRANS`, `DIR_HOME`, ... | Standard directory parameters in AL11 |

Helper T-codes: `CG3Y` (download from the server), `CG3Z` (upload to the server). Their availability depends on the system. `AL11` is display only, and it cuts off long lines. Do not conclude a file is truncated from AL11 alone.

::java
AL11 ≈ `ls` and `cat` on a volume mounted into a pod. That folder is usually an NFS share also accessed by an SFTP server or PI/PO.
::end

## Writing a file

```abap
DATA(lv_path) = `/interface/out/loan_20261219.csv`.

OPEN DATASET lv_path FOR OUTPUT IN TEXT MODE ENCODING UTF-8
     WITH UNIX LINEFEED MESSAGE DATA(lv_msg).
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( reason = |Cannot open: { lv_msg }| ).
ENDIF.

TRANSFER `loan_id;name;amount` TO lv_path.
LOOP AT lt_loan INTO DATA(ls_loan).
  TRANSFER |{ ls_loan-loan_id };{ ls_loan-customer_name };{ ls_loan-principal CURRENCY = ls_loan-currency }|
    TO lv_path.
ENDLOOP.

CLOSE DATASET lv_path.
```

## Reading a file

```abap
DATA lv_line TYPE string.

OPEN DATASET lv_path FOR INPUT IN TEXT MODE ENCODING UTF-8
     SKIPPING BYTE-ORDER MARK.
IF sy-subrc = 0.
  DO.
    READ DATASET lv_path INTO lv_line.
    IF sy-subrc <> 0.
      EXIT.                          " akhir file
    ENDIF.
    SPLIT lv_line AT ';' INTO TABLE DATA(lt_col).
  ENDDO.
  CLOSE DATASET lv_path.
ENDIF.
```

## Do not hardcode paths

```abap
CALL FUNCTION 'FILE_GET_NAME'
  EXPORTING  logical_filename = 'Z_LOAN_OUT'
             parameter_1      = sy-datum
  IMPORTING  file_name        = lv_path
  EXCEPTIONS file_not_found   = 1
             OTHERS           = 2.
```

If the file name comes from user input, validate it first with `FILE_VALIDATE_NAME` to prevent directory traversal.

## Listing files in a folder

Commonly used: FM `EPS2_GET_DIRECTORY_LISTING`. Check its status on your system, because it is not an official API.

## A tidy folder pattern

- `/in`: incoming files
- `/process`: being processed
- `/archive`: done
- `/error`: failed

Move files when finished so they are not read twice. The sender writes with a `.tmp` name and then renames, so SAP does not read a half-written file.

::warn
**AL11 and ABAP Cloud.** `OPEN DATASET` is rejected in ABAP for Cloud Development. Instead, files are sent through SFTP and Integration Suite, uploaded through Fiori/RAP, or data goes through an API. Cloud Integration also [cannot read AL11 directly](https://userapps.support.sap.com/sap/support/knowledge/en/3343395), so the folder has to be exposed through an SFTP server.
::end

## Common problems

| Symptom | Cause |
|---|---|
| `sy-subrc = 8` on OPEN | Folder does not exist, or OS user `<sid>adm` has no permission |
| `DATASET_NOT_OPEN` dump | The OPEN result was not checked |
| Strange characters at the start | UTF-8 BOM, use SKIPPING BYTE-ORDER MARK |
| The file exists but is not found | Several app servers, and the folder is local, not shared |
| Authorisation failure | Object `S_DATASET` |

::lat Write and look
Create a report that writes 3 lines into a temporary folder on DEV, then open it in AL11.
::jawab
Ask the Basis team for a path you may use. After running it, open `AL11` → click the directory → click the file. If the file does not show up, check which app server you are on (`SM51`), because the folder may be local to each server.
::end

::quiz READ DATASET returns sy-subrc 4. What does it mean?
- The file is corrupt
+ The end of the file has been reached
- No permission
> It is the normal stop signal, the same as readLine() returning null.
::end

::quiz A file appears in AL11 only when you log on to a particular server. Why?
- AL11 cache
+ The folder is local to that server, not a shared mount
- A different client
> Make sure the interface folder is on a shared filesystem.
::end

@@ file2 | Integrasi | From CSV file to journal: end to end | 16 | Klasik
This chapter combines AL11 and GL posting. It is a task pattern very often given to new ABAP developers.

## File format

```text
ext_id;date;account;cost_center;amount;text
TX001;20261219;113100;;10000000;Receivable
TX001;20261219;111200;;-9900000;Bank
TX001;20261219;410500;;-100000;Admin
TX002;20261219;620100;CC100;500000;Beban sewa
TX002;20261219;111200;;-500000;Bank
```

Several lines with the same `ext_id` form one journal.

## Try the parser

Change the file content and see which journals pass. Try breaking a date or an amount.

{{SIM_CSV}}

## Class design

| Class | Job |
|---|---|
| `ZCL_FILE_READER` | Read the dataset, return a `string_table` |
| `ZCL_JOURNAL_PARSER` | Text → structure, collect errors per line |
| `ZCL_JOURNAL_POSTER` | Call the BAPI or RAP BO |
| `ZCL_POST_LOG` | Idempotency and results |
| `ZCL_JOURNAL_IMPORT` | Orchestration |
| `ZFI_JOURNAL_IMPORT` | Thin report with path and test mode parameters |

The order of work:

{{D:file2}}

```abap
METHOD parse.
  LOOP AT it_lines INTO DATA(lv_line) FROM 2.        " lewati header
    DATA(lv_row) = sy-tabix.
    IF condense( lv_line ) IS INITIAL.
      CONTINUE.
    ENDIF.

    SPLIT lv_line AT ';' INTO TABLE DATA(lt_col).
    IF lines( lt_col ) < 6.
      APPEND VALUE #( row = lv_row text = 'Not enough columns' ) TO rs_result-errors.
      CONTINUE.
    ENDIF.

    TRY.
        APPEND VALUE #( ext_id = lt_col[ 1 ]
                        date   = lt_col[ 2 ]
                        glacc  = |{ lt_col[ 3 ] ALPHA = IN WIDTH = 10 }|
                        kostl  = |{ lt_col[ 4 ] ALPHA = IN WIDTH = 10 }|
                        amount = CONV #( lt_col[ 5 ] )
                        text   = lt_col[ 6 ] ) TO rs_result-items.
      CATCH cx_sy_conversion_error INTO DATA(lx).
        APPEND VALUE #( row = lv_row text = lx->get_text( ) ) TO rs_result-errors.
    ENDTRY.
  ENDLOOP.
ENDMETHOD.
```

Group by `ext_id`:

```abap
LOOP AT ls_parsed-items INTO DATA(ls_item)
     GROUP BY ( ext_id = ls_item-ext_id ) INTO DATA(ls_group).
  DATA(lt_one) = VALUE tt_item( FOR m IN GROUP ls_group ( m ) ).
  " build the journal, check total = 0, post, write the log
ENDLOOP.
```

::warn
Do not apply `ALPHA = IN` to an empty cost center, turning it into `0000000000`, and send that. If the input is empty, leave it empty. Check the result in the debugger.
::end

## Decisions to agree with the user

1. If one journal is wrong, are the others still posted? (Usually yes.)
2. Who fixes it, and is the whole file resent or only the failures?
3. Is there a trailer line with the row count and totals as a control?
4. Number format, date format, encoding and delimiter.

## Uploading from a laptop

In SAP GUI: `CL_GUI_FRONTEND_SERVICES=>GUI_UPLOAD`. In Fiori: RAP with an attachment field (`@Semantics.largeObject`), then process the content in an action. For Excel in ABAP Cloud, use XCO XLSX (`xco_cp_xlsx`).

::lat Add a test mode
Add a parameter `p_test`. When on, the program shows the results without posting. Where do you put the branch?
::jawab
In the poster, not in the report: an implementation `ZCL_JOURNAL_POSTER_CHECK` calls `BAPI_ACC_DOCUMENT_CHECK`. The report only picks the implementation. That way the whole parsing and validation flow is exactly the same as in the real mode. Make test mode the default.
::end

::quiz Line 57 has the amount "12x00". Best behaviour?
- The program dumps
- Skip it silently
+ Record the error on line 57, reject that journal, continue with the others
> A journal missing one line also does not balance, so the whole ext_id is rejected.
::end

@@ idoc | Integrasi | IDoc and ALE | 14 | Klasik
An **IDoc (Intermediate Document)** is SAP's asynchronous message format. It is used between SAP systems, and between SAP and PI/PO.

## Anatomy

- **Control record** (`EDIDC`): sender, receiver, message type, status.
- **Data records** (`EDID4`): hierarchical segments, like XML elements.
- **Status records** (`EDIDS`): history.

| Term | Meaning | Equivalent |
|---|---|---|
| Basic type | The structure, for example `ORDERS05` | Schema |
| Message type | Business meaning, for example `ORDERS` | Event name |
| Partner profile (`WE20`) | Rules per partner | Consumer/producer configuration |
| Port (`WE21`) | Technical destination | Broker address |
| Process code | Processing function | Listener method |

::java
An IDoc ≈ a Kafka message stored in a table, with a status per message and a replay UI. Retry and dead letter are built in; you just reprocess.
::end

## Status

| Status | Meaning |
|---|---|
| 03 | Outbound: passed to the port |
| 12 | Outbound: dispatch OK |
| 02 | Outbound: failed to pass to the port |
| 64 | Inbound: ready to be processed |
| 53 | Inbound: **successful** |
| 51 | Inbound: **failed in the application** |
| 56 | Inbound: error (often the partner profile) |

The usual paths:

{{D:idoc_in}}

{{D:idoc_out}}

## T-codes

| T-code | Function |
|---|---|
| `WE02` / `WE05` | Display IDocs |
| `BD87` | Reprocess |
| `WE19` | Create a test IDoc from an existing one |
| `WE30`, `WE31` | Create types and segments |
| `WE60` | Structure documentation |
| `SM58` | tRFCs that failed to send |

## Posting journals through IDoc

Standard message types exist for accounting documents, including ones generated from the `ACC_DOCUMENT` BAPI (generator `BDBG`). Their inbound function calls the same BAPI as in the earlier chapter, so everything you know about its errors applies.

## Custom inbound function

```abap
FUNCTION z_idoc_input_loan.
  LOOP AT idoc_contrl INTO DATA(ls_ctrl).
    LOOP AT idoc_data INTO DATA(ls_data) WHERE docnum = ls_ctrl-docnum.
      CASE ls_data-segnam.
        WHEN 'Z1LOANHDR'.
          DATA(ls_hdr) = CONV z1loanhdr( ls_data-sdata ).
      ENDCASE.
    ENDLOOP.

    " process, then report the status
    APPEND VALUE #( docnum = ls_ctrl-docnum
                    status = '53'
                    msgty  = 'S' msgid = 'ZLOAN' msgno = '001' ) TO idoc_status.
  ENDLOOP.
ENDFUNCTION.
```

The ALE framework does the commit, not your function.

::lat IDoc status 51
There are 40 IDocs in status 51 with the message "Posting period 012 2026 is not open". What do you do?
::jawab
This is a data or configuration error, not code. Ask Finance to open the period or decide on a date. Then mass reprocess in `BD87`. Do not resend from the source, because that creates new IDocs and duplicate journals.
::end

::quiz What does inbound IDoc status 53 mean?
- Waiting
+ The application document was posted successfully
- Failed, needs retry
> 51 failed in the application, 53 success, 64 ready to process.
::end

@@ http | Integrasi | REST, RFC and connecting Spring Boot to SAP | 18 | Keduanya
## ABAP calling a REST API

The classic way with an `SM59` destination (type G for external HTTP):

```abap
cl_http_client=>create_by_destination(
  EXPORTING  destination = 'Z_LOAN_API'
  IMPORTING  client      = DATA(lo_client)
  EXCEPTIONS OTHERS      = 1 ).
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( ).
ENDIF.

lo_client->request->set_method( 'POST' ).
cl_http_utility=>set_request_uri( request = lo_client->request uri = '/v1/loans/notify' ).
lo_client->request->set_content_type( 'application/json' ).
lo_client->request->set_cdata( /ui2/cl_json=>serialize(
  data        = ls_payload
  pretty_name = /ui2/cl_json=>pretty_mode-camel_case ) ).

lo_client->send( EXCEPTIONS OTHERS = 1 ).
lo_client->receive( EXCEPTIONS OTHERS = 1 ).
lo_client->response->get_status( IMPORTING code = DATA(lv_code) ).
DATA(lv_body) = lo_client->response->get_cdata( ).
lo_client->close( ).
```

The ABAP Cloud way:

```abap
DATA(lo_dest) = cl_http_destination_provider=>create_by_comm_arrangement(
                  comm_scenario = 'Z_LOAN_SCENARIO'
                  service_id    = 'Z_LOAN_REST' ).
DATA(lo_http) = cl_web_http_client_manager=>create_by_http_destination( lo_dest ).
DATA(lo_req)  = lo_http->get_http_request( ).
lo_req->set_uri_path( '/v1/loans/notify' ).
lo_req->set_header_field( i_name = 'Content-Type' i_value = 'application/json' ).
lo_req->set_text( lv_json ).
DATA(lo_res)  = lo_http->execute( if_web_http_client=>post ).
DATA(lv_status) = lo_res->get_status( )-code.
DATA(lv_text)   = lo_res->get_text( ).
lo_http->close( ).
```

Wrap it in `TRY ... CATCH cx_web_http_client_error cx_http_dest_provider_error`.

## Certificates and connections

| Problem | Check |
|---|---|
| SSL handshake fails | `STRUST`: import the server certificate into the SSL Client PSE |
| Timeout / connection refused | `SM59` → Connection Test, firewall, proxy |
| HTTP trace details | `SMICM` → trace file |
| Inbound service 403/404 | `SICF`: is the node active? authorisation? |

`STRUST` is your Java truststore. An expired certificate is the classic cause of an integration suddenly dying.

## Java calling a BAPI through JCo

```java
JCoDestination dest = JCoDestinationManager.getDestination("S4_DEV");
JCoRepository repo  = dest.getRepository();
JCoFunction post    = repo.getFunction("BAPI_ACC_DOCUMENT_POST");

JCoStructure hdr = post.getImportParameterList().getStructure("DOCUMENTHEADER");
hdr.setValue("COMP_CODE", "1000");
hdr.setValue("DOC_TYPE", "SA");
// ... fill dates, ACCOUNTGL, CURRENCYAMOUNT

JCoContext.begin(dest);                 // REQUIRED: one session for post + commit
try {
    post.execute(dest);
    JCoTable ret = post.getTableParameterList().getTable("RETURN");
    boolean error = false;
    for (int i = 0; i < ret.getNumRows(); i++) {
        ret.setRow(i);
        error |= "EA".contains(ret.getString("TYPE"));
    }
    JCoFunction end = repo.getFunction(error ? "BAPI_TRANSACTION_ROLLBACK"
                                             : "BAPI_TRANSACTION_COMMIT");
    if (!error) end.getImportParameterList().setValue("WAIT", "X");
    end.execute(dest);
} finally {
    JCoContext.end(dest);
}
```

::warn
Without `JCoContext.begin/end`, the post call and the commit may use different connections from the pool. The result: a document number comes back, but the journal is never saved.
::end

## Choosing the integration method

| Need | Choice |
|---|---|
| Read data in real time | OData from CDS/RAP |
| Write a transaction and need an answer | OData Web API or a standard SOAP API |
| Old system, only a BAPI exists | RFC through JCo |
| High volume, delay acceptable | IDoc, file or event |
| Many systems, complex transformation | Middleware (PI/PO, Integration Suite) |

::lat 5-minute diagnosis
The interface to the bank has been down since the morning. `SM59` connection test: "SSL handshake failed". Your steps?
::jawab
(1) `STRUST` → the PSE used by the destination → check the expiry dates of the server and CA certificates. (2) Compare with the new certificate from the bank. (3) Import the new root/intermediate, save, and restart ICM if needed (`SMICM`). (4) Test again, then process the failed messages.
::end

::quiz A BAPI post from JCo returns a document number but the data is not there. Typical cause?
- JDK version
+ The commit was called in a different session/connection
- Encoding
> Use JCoContext.begin and end to make it stateful.
::end

@@ pipo1 | Integrasi | PI/PO: concepts and architecture | 16 | Klasik
**SAP PI (Process Integration)** is middleware. **SAP PO (Process Orchestration)** is PI plus BPM (workflow) and BRM (business rules) in one Java server. People at work usually call all of it "PIPO".

::java
PI/PO ≈ Apache Camel or Spring Integration with a configuration UI, catalogue and monitoring. The PO server itself runs on Java, so its logs and mappings will feel familiar.
::end

## Its role

1. Receives messages from system A over any protocol.
2. Decides the destination (routing).
3. Changes the format (mapping).
4. Sends to system B over another protocol.
5. Records, retries and alerts.

## Components

| Component | Content | Equivalent |
|---|---|---|
| **SLD** System Landscape Directory | List of systems and products | Service registry |
| **ESR** Enterprise Services Repository | Design: data structures, interfaces, mappings | Schema repo + mapper code |
| **ID** Integration Directory | Configuration: who sends to whom, through which adapter | `application.yml` per environment |
| **AAE / AEX** Advanced Adapter Engine | Java runtime engine | Camel runtime |
| **Integration Server** | ABAP engine, only in dual-stack | The old runtime |
| **NWDS** | Eclipse-based IDE for iFlows | IntelliJ |

**Dual-stack** (ABAP + Java) is the old PI style. PO 7.5 is generally **Java-only**. Check which one your company has, because monitoring differs.

## Adapters

| Adapter | For |
|---|---|
| IDoc | SAP ↔ PI |
| RFC | Calling FMs/BAPIs |
| Proxy (XI 3.0) | ABAP Proxy |
| SOAP / REST | Web services |
| File (NFS/FTP/FTPS) | Files, including folders visible in AL11 |
| SFTP | Secure files |
| JDBC | Straight to a database |
| JMS | Message queue |

## Quality of Service

| QoS | Meaning | Example |
|---|---|---|
| **BE** Best Effort | Synchronous, no retry guarantee | Balance check |
| **EO** Exactly Once | Asynchronous, guaranteed once | Journal posting |
| **EOIO** Exactly Once In Order | Asynchronous, once and in order | Master data updates |

EOIO uses a queue. One failed message **holds back every message behind it**, like one Kafka partition with a poison message.

## Message flow

{{D:pipo}}

## The future of PI/PO

Mainstream maintenance for PI/PO 7.5 ends on **31 December 2027**. Extended maintenance is available until the end of 2030, but it is a paid option. The successor is **SAP Integration Suite**. So: learn PI/PO to maintain and migrate, not to build large new things. Source: [SAP Learning](https://learning.sap.com/courses/sap-process-orchestration-to-sap-integration-suite-migration/understanding-the-rationale-for-a-migration).

::lat Choose the QoS
Pick the QoS: (1) Spring Boot asks for an account balance, (2) sending 10,000 journals overnight, (3) syncing customer status changes where order matters.
::jawab
(1) BE, synchronous. (2) EO: each journal stands alone, one failure does not hold the others. (3) EOIO with a queue per customer or group, so one problem does not hold everything.
::end

::quiz An EOIO interface has been completely stuck since one message failed. Why?
- The adapter is down
+ The following messages wait their turn because order is required
- The mapping is slow
> Fix or cancel the message at the head, and the queue moves again.
::end

@@ pipo2 | Integrasi | PI/PO: building an interface | 20 | Klasik
Example case: a microservice sends a journal over REST/JSON and PI/PO forwards it to SAP.

## Design stage (ESR)

1. **Software Component Version + namespace**, for example `urn:company:loan:journal`.
2. **Data Type** (or import an XSD as an *External Definition*).
3. **Message Type**: the root element of the data type.
4. **Service Interface**: outbound (sender) and inbound (receiver), sync or async.
5. **Message Mapping**: connect the fields.
6. **Operation Mapping**: pair the source interface, target interface and mapping.

If the target is an IDoc or RFC, its structure is **imported** from the SAP system, not created by hand.

::java
Data Type = DTO class. Message Type = `@XmlRootElement`. Service Interface = a `@WebService` interface. Message Mapping = MapStruct with a drag and drop UI. Operation Mapping = configuration of which mapper serves which endpoint.
::end

## Configuration stage (ID)

On Java-only PO, use an **Integrated Configuration (ICO)** or an iFlow in NWDS. One object holds everything:

| Tab | Content |
|---|---|
| Inbound Processing | Sender channel |
| Receiver | Routing rules |
| Receiver Interfaces | Operation mapping |
| Outbound Processing | Receiver channel |
| Advanced Settings | Logging, staging |

A **Communication Channel** stores adapter details: URL, user, folder, polling interval.

On classic dual-stack, this is split into Sender Agreement, Receiver Determination, Interface Determination and Receiver Agreement.

## Mapping types

| Type | When |
|---|---|
| Graphical | 80% of cases |
| UDF (User Defined Function) | Small Java logic inside a graphical mapping |
| **Java mapping** | Complex transformations, large files |
| XSLT | Pure XML transformation |
| ABAP mapping | Dual-stack only |

## Java mapping

Here you are productive right away:

```java
import com.sap.aii.mapping.api.*;
import java.io.*;

public class JournalMapping extends AbstractTransformation {

    @Override
    public void transform(TransformationInput in, TransformationOutput out)
            throws StreamTransformationException {
        String msgId = in.getInputHeader().getMessageId();
        getTrace().addInfo("Mapping journal " + msgId);

        try (InputStream is = in.getInputPayload().getInputStream();
             OutputStream os = out.getOutputPayload().getOutputStream()) {

            // parse is, build the target XML, write to os
            // use StAX for large messages, not DOM

        } catch (Exception e) {
            throw new StreamTransformationException("Mapping failed: " + e.getMessage(), e);
        }
    }
}
```

Build it into a JAR, upload it to the ESR as an **Imported Archive**, and select it in the Operation Mapping. Mind the JDK version: a PO 7.5 server runs an old Java, so do not use modern Java features such as `record` or `var`.

## Queues and context

This is the most confusing part of graphical mapping. Each field is read as a **queue of values** separated by **context changes** (parent boundaries). Important functions: `removeContexts`, `splitByValue`, `collapseContexts`, `useOneAsMany`, `createIf`, `mapWithDefault`. If the number of output rows is wrong, open **Display Queue** and compare the contexts.

## File adapter to an AL11 folder

A File channel with transport protocol **NFS** reads a folder mounted on the PO server. If it is the same folder you see in AL11, the full pattern is:

ABAP writes a file into the AL11 folder → PO polls the folder → content conversion (File Content Conversion: CSV to XML) → mapping → send to the API → the file is archived.

::lat Design the objects
List all the ESR objects for the JSON journal → `BAPI_ACC_DOCUMENT_POST` case.
::jawab
Data type and message type for the journal (from the XSD), an outbound service interface, the imported RFC `BAPI_ACC_DOCUMENT_POST` from S/4, a message mapping (one source item produces one ACCOUNTGL row and one CURRENCYAMOUNT row), and an operation mapping. The catch: the BAPI needs a commit. The RFC adapter has a *Commit Handling* option, but it is safer to call a **Z wrapper FM** or an ABAP Proxy that does the posting, logging and commit itself.
::end

::quiz Which object stores the URL, user and target folder?
- Message mapping
+ Communication channel
- Service interface
> It is part of the configuration in the Integration Directory and differs per environment.
::end

@@ pipo3 | Integrasi | PI/PO: ABAP proxy, monitoring, troubleshooting | 16 | Klasik
## ABAP Proxy

The neatest way to connect SAP with PI/PO. The interface from the ESR is generated into an ABAP class/interface through `SPROXY`.

**Inbound** (PI → SAP): you fill in the method:

```abap
METHOD zii_journal_in~post_async.
  TRY.
      DATA(ls_journal) = map_to_internal( input-journal_mt ).
      NEW zcl_journal_import( )->post_one( ls_journal ).
    CATCH zcx_journal_error INTO DATA(lx).
      " fault so PI/SXMB_MONI records an application error and can restart it
      RAISE EXCEPTION TYPE zcx_fmt_journal_fault
        EXPORTING standard = VALUE #( fault_text = lx->get_text( ) ).
  ENDTRY.
ENDMETHOD.
```

**Outbound** (SAP → PI):

```abap
TRY.
    NEW zco_loan_status_out( )->send_async( output = ls_output ).
    COMMIT WORK.       " the async message is only sent after commit
  CATCH cx_ai_system_fault INTO DATA(lx).
ENDTRY.
```

::warn
An async outbound call without `COMMIT WORK` is never sent, and there is no error. This is the most frequent "the message disappeared" case.
::end

## Monitoring

| Place | Tool |
|---|---|
| Java side (PO) | `/pimon` in the browser: Message Monitor, Channel Monitor, Queue Monitor |
| ABAP side | `SXMB_MONI` (proxy messages), `SXI_MONITOR` |
| qRFC queues | `SMQ1` (outbound), `SMQ2` (inbound) |
| IDoc | `WE02`, `SM58` |
| Proxy configuration | `SXMB_ADM`, `SLDCHECK` |

## Tracing one message

1. Get a business ID from the user, for example a transaction number.
2. Search in Message Monitor by time and interface. If *User-Defined Search* is active, you can search by transaction number directly.
3. Open the **Audit Log**: step by step with timestamps.
4. Copy the **message ID** and look for the same ID in `SXMB_MONI` on the SAP side.
5. Look at the payload before and after mapping.

That message ID is your trace ID. It is the same as a correlation ID in microservice logs.

## Common errors

| Message | Layer | Action |
|---|---|---|
| Red channel, "Connection refused" | Network/target | Check the target and firewall, restart the channel |
| "Mapping failed ... cannot create target element" | Mapping | A mandatory field is empty in the source; test with that payload |
| HTTP 401/403 | Credentials | User/password in the channel, certificates |
| Status *Holding* | EOIO | Find the message at the head of the queue |
| *To Be Delivered* for a long time | Adapter engine | Adapter threads are full |
| Application error in SXMB_MONI | ABAP code | Check the fault, fix the data, restart |
| Error "HTTP_RESP_STATUS_CODE_NOT_OK" | Connection to PO | `SM59` type H, PO server status |

## Who fixes it

- System errors (network, server): wait for recovery; messages are retried automatically or restarted.
- Application errors (closed period, wrong account): fix the data or configuration, then restart the same message.
- Do not ask the sender to resend before you are sure the old message is cancelled.

::lat Trace it
A microservice sends a journal and gets HTTP 200 from PO, but the journal is not in SAP. Where do you look?
::jawab
A 200 on an async interface only means PO has **received** it. Check in order: (1) PO Message Monitor, is it *Delivered*? (2) If Delivered, `SXMB_MONI` in SAP with the same message ID. (3) Application error or still in a queue (`SMQ2`)? (4) `SLG1` or the Z log table. It is usually found at step 3.
::end

::quiz An async outbound proxy was called but does not appear in SXMB_MONI. Cause?
+ No COMMIT WORK
- Wrong mapping
- Channel down
> The message is only written to the queue at commit.
::end

@@ cpi | Integrasi | Integration Suite: the successor to PI/PO | 12 | Modern
**SAP Integration Suite** is SAP's cloud integration platform. Its main part is **Cloud Integration** (formerly, and still often, called **CPI**).

## PI/PO to Integration Suite

| PI/PO | Integration Suite |
|---|---|
| ESR + ID + ICO | **iFlow** (a single BPMN diagram) |
| Java mapping, UDF | **Groovy script**, message mapping, XSLT |
| Communication channel | Adapter inside the iFlow |
| SLD | None |
| `/pimon` | Monitor Integrations and APIs |
| Credential alias in a channel | Security Material |
| BPM | SAP Build Process Automation |
| NFS file adapter | None. Use SFTP |

Besides Cloud Integration there are **API Management**, **Event Mesh**, **Open Connectors** and **Integration Advisor**. If data may not leave your data centre, **Edge Integration Cell** runs the runtime on your own Kubernetes.

::java
The Cloud Integration runtime is built on Apache Camel. An iFlow = a Camel route, exchange properties and headers mean the same, and Groovy scripts receive a `Message` object. Your Java experience applies directly.
::end

## Groovy example

```groovy
import com.sap.gateway.ip.core.customdev.util.Message
import groovy.json.JsonSlurper

Message processData(Message message) {
    def json  = new JsonSlurper().parse(message.getBody(Reader))
    def total = json.items.sum { it.amount as BigDecimal }

    if (total.compareTo(BigDecimal.ZERO) != 0) {
        throw new IllegalStateException("Journal ${json.externalId} is not balanced: ${total}")
    }
    message.setHeader("X-External-Id", json.externalId)
    return message
}
```

## Connecting to on-premise

**Cloud Connector** is installed in the internal network and opens an outbound tunnel to the cloud. No inbound firewall port is needed. Every host and path that may be accessed must be registered.

## A safe async pattern

Receive → store in a **JMS queue** → reply 202 → a second iFlow takes it from the queue → calls SAP → automatic retry → dead letter after N attempts. This pattern replaces PI/PO's EO.

## Migration plan

1. Run a **Migration Assessment** to inventory the ICOs and their difficulty.
2. Remove interfaces that are no longer used. The number is often surprising.
3. Move the simple ones with migration tooling.
4. Rewrite the complex ones. Sometimes the answer is not an iFlow but a direct API.
5. Run in parallel, compare payloads, then switch interface by interface.

::lat Sort the interfaces
Which is the hardest to move? (a) SOAP to SOAP with graphical mapping, (b) NFS files from AL11 with content conversion, (c) ccBPM/BPM with approval steps.
::jawab
(c) is the hardest and needs a redesign. (b) is medium: it needs an SFTP server in front of the folder and a CSV-to-XML converter instead of content conversion. (a) is the easiest and can usually be migrated with the tool.
::end

::quiz Cloud Integration needs to read files in an AL11 folder. What is required?
- An NFS adapter
+ An SFTP server that exposes the folder
- SAP GUI access
> Cloud Integration has no filesystem access to the SAP server.
::end

@@ event | Integrasi | Event-driven: from RAP to Kafka | 12 | Modern
## Business events in RAP

Declaration in the BDEF:

```abap
  event LoanApproved parameter ZA_LoanApproved;
```

Raising it in the saver class:

```abap
METHOD save_modified.
  IF update-loan IS NOT INITIAL.
    RAISE ENTITY EVENT ZR_Loan~LoanApproved
      FROM VALUE #( FOR loan IN update-loan WHERE ( Status = 'A' )
                    ( LoanUuid = loan-LoanUuid
                      %param   = VALUE #( LoanId = loan-LoanId ) ) ).
  ENDIF.
ENDMETHOD.
```

This needs `with additional save` in the BDEF.

The event is only published if the transaction succeeds. The dual-write problem you normally solve with an outbox is already handled by the framework.

## Local consumption

```abap
CLASS lhe_loan DEFINITION INHERITING FROM cl_abap_behavior_event_handler.
  PRIVATE SECTION.
    METHODS on_approved FOR ENTITY EVENT events FOR Loan~LoanApproved.
ENDCLASS.
```

The handler runs asynchronously in another session, like `@TransactionalEventListener(AFTER_COMMIT)` + `@Async`.

## Out to other systems

An event binding gives the topic name, then **Enterprise Event Enablement** (T-code `/IWXBE/CONFIG`) sends it to:

- **SAP Event Mesh**
- **Advanced Event Mesh** (based on Solace)
- Kafka, usually through a bridge in Integration Suite (Kafka adapter) or a connector

The format is **CloudEvents**. Standard objects also publish events, for example when a business partner or purchase order changes. The list is at [api.sap.com](https://api.sap.com).

::java
SAP events are usually **thin** (notification events): only the key. The consumer calls OData for details. If you want fat events, fill `parameter` yourself. The trade-offs are the same as with event-carried state transfer.
::end

## When to use events, and when not

| Need | Choice |
|---|---|
| Tell many systems that something happened | Event |
| Need an immediate answer | Synchronous API |
| Move millions of rows | CDC / Datasphere / file |
| Post journals from outside | API or queue with idempotency, not a notification event |

::lat Design the flow
After a loan is approved in SAP, a notification microservice (Spring Boot + Kafka) must send an SMS. Describe the flow.
::jawab
RAP approve action → status changes → save → `LoanApproved` is published → Event Mesh → iFlow or connector → Kafka topic `loan.approved` → Spring `@KafkaListener` → idempotency check on the event ID → send SMS. If the phone number is needed, the listener calls SAP OData or the event is made fat (watch out for personal data).
::end

::quiz A RAP transaction is rolled back after RAISE ENTITY EVENT. Is the event sent?
- Yes
+ No
- Depends on the broker
> The event is tied to the transaction and is only sent after commit.
::end
