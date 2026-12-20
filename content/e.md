@@ al11 | Integrasi | AL11 dan file di application server | 16 | Klasik
**AL11** adalah T-code untuk melihat direktori di application server SAP. Integrasi berbasis file masih sangat umum: file mutasi bank, upload jurnal, laporan ke regulator.

## Istilah

| Istilah | Arti |
|---|---|
| Application server file | File di disk server SAP, dilihat lewat `AL11` |
| Presentation server file | File di laptop user |
| Logical path / file | Alias path di T-code `FILE`, supaya DEV/QAS/PRD beda path tanpa ubah kode |
| `DIR_TRANS`, `DIR_HOME`, ... | Parameter direktori standar di AL11 |

T-code pembantu: `CG3Y` (unduh dari server), `CG3Z` (unggah ke server). Ketersediaannya tergantung sistem. `AL11` hanya untuk melihat, dan tampilannya memotong baris panjang. Jangan menyimpulkan file terpotong hanya dari AL11.

::java
AL11 ≈ `ls` dan `cat` di volume yang di-mount ke pod. Biasanya folder itu NFS share yang juga diakses server SFTP atau PI/PO.
::end

## Menulis file

```abap
DATA(lv_path) = `/interface/out/loan_20261219.csv`.

OPEN DATASET lv_path FOR OUTPUT IN TEXT MODE ENCODING UTF-8
     WITH UNIX LINEFEED MESSAGE DATA(lv_msg).
IF sy-subrc <> 0.
  RAISE EXCEPTION NEW zcx_loan_error( reason = |Gagal buka: { lv_msg }| ).
ENDIF.

TRANSFER `loan_id;nama;nilai` TO lv_path.
LOOP AT lt_loan INTO DATA(ls_loan).
  TRANSFER |{ ls_loan-loan_id };{ ls_loan-customer_name };{ ls_loan-principal CURRENCY = ls_loan-currency }|
    TO lv_path.
ENDLOOP.

CLOSE DATASET lv_path.
```

## Membaca file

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

## Path jangan di-hardcode

```abap
CALL FUNCTION 'FILE_GET_NAME'
  EXPORTING  logical_filename = 'Z_LOAN_OUT'
             parameter_1      = sy-datum
  IMPORTING  file_name        = lv_path
  EXCEPTIONS file_not_found   = 1
             OTHERS           = 2.
```

Kalau nama file berasal dari input user, validasi dulu dengan `FILE_VALIDATE_NAME` untuk mencegah directory traversal.

## Daftar file di folder

Umum dipakai: FM `EPS2_GET_DIRECTORY_LISTING`. Cek statusnya di sistemmu, karena ini bukan API resmi.

## Pola folder yang rapi

- `/in`: file masuk
- `/process`: sedang diproses
- `/archive`: selesai
- `/error`: gagal

Pindahkan file setelah selesai supaya tidak terbaca dua kali. Pengirim menulis dengan nama `.tmp` lalu rename, supaya SAP tidak membaca file setengah jadi.

::warn
**AL11 dan ABAP Cloud.** `OPEN DATASET` ditolak di ABAP for Cloud Development. Gantinya: file dikirim lewat SFTP dan Integration Suite, upload lewat Fiori/RAP, atau API langsung. Cloud Integration juga [tidak bisa membaca AL11 langsung](https://userapps.support.sap.com/sap/support/knowledge/en/3343395), jadi foldernya harus dibuka lewat server SFTP.
::end

## Masalah umum

| Gejala | Penyebab |
|---|---|
| `sy-subrc = 8` saat OPEN | Folder tidak ada, atau user OS `<sid>adm` tidak punya izin |
| Dump `DATASET_NOT_OPEN` | Lupa cek hasil OPEN |
| Karakter aneh di awal | BOM UTF-8, pakai SKIPPING BYTE-ORDER MARK |
| File ada tapi tidak ketemu | Beberapa app server, foldernya lokal dan bukan shared |
| Otorisasi gagal | Objek `S_DATASET` |

::lat Tulis dan lihat
Buat report yang menulis 3 baris ke folder sementara DEV, lalu buka di AL11.
::jawab
Minta path yang boleh dipakai ke tim Basis. Setelah jalan, buka `AL11` → klik direktori → klik file. Kalau file tidak muncul, cek kamu sedang di app server mana (`SM51`), karena folder bisa saja lokal per server.
::end

::quiz READ DATASET mengembalikan sy-subrc 4. Artinya?
- File rusak
+ Sudah mencapai akhir file
- Tidak punya izin
> Itu tanda berhenti yang normal, sama dengan readLine() mengembalikan null.
::end

::quiz File hanya muncul di AL11 kalau login ke server tertentu. Kenapa?
- AL11 cache
+ Folder bersifat lokal di server itu, bukan shared mount
- Beda client
> Pastikan folder interface ada di shared filesystem.
::end

@@ file2 | Integrasi | Dari file CSV ke jurnal: end to end | 16 | Klasik
Bab ini menyatukan AL11 dan GL posting. Ini pola tugas yang sangat sering diberikan ke developer ABAP baru.

## Format file

```text
ext_id;tgl;akun;cost_center;nilai;teks
TX001;20261219;113100;;10000000;Piutang
TX001;20261219;111200;;-9900000;Bank
TX001;20261219;410500;;-100000;Admin
TX002;20261219;620100;CC100;500000;Beban sewa
TX002;20261219;111200;;-500000;Bank
```

Beberapa baris dengan `ext_id` yang sama membentuk satu jurnal.

## Coba parser-nya

Ubah isi file, lalu lihat jurnal mana yang lolos. Coba rusak satu tanggal atau satu nilai.

{{SIM_CSV}}

## Desain class

| Class | Tugas |
|---|---|
| `ZCL_FILE_READER` | Baca dataset, kembalikan `string_table` |
| `ZCL_JOURNAL_PARSER` | Teks → struktur, kumpulkan error per baris |
| `ZCL_JOURNAL_POSTER` | Panggil BAPI atau BO RAP |
| `ZCL_POST_LOG` | Idempotency dan hasil |
| `ZCL_JOURNAL_IMPORT` | Orkestrasi |
| `ZFI_JOURNAL_IMPORT` | Report tipis dengan parameter path dan mode test |

```abap
METHOD parse.
  LOOP AT it_lines INTO DATA(lv_line) FROM 2.        " lewati header
    DATA(lv_row) = sy-tabix.
    IF condense( lv_line ) IS INITIAL.
      CONTINUE.
    ENDIF.

    SPLIT lv_line AT ';' INTO TABLE DATA(lt_col).
    IF lines( lt_col ) < 6.
      APPEND VALUE #( row = lv_row text = 'Jumlah kolom kurang' ) TO rs_result-errors.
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

Kelompokkan per `ext_id`:

```abap
LOOP AT ls_parsed-items INTO DATA(ls_item)
     GROUP BY ( ext_id = ls_item-ext_id ) INTO DATA(ls_group).
  DATA(lt_one) = VALUE tt_item( FOR m IN GROUP ls_group ( m ) ).
  " bangun jurnal, cek total = 0, posting, tulis log
ENDLOOP.
```

::warn
Cost center kosong jangan diberi `ALPHA = IN` menjadi `0000000000` lalu dikirim. Kalau inputnya kosong, biarkan kosong. Cek hasilnya di debugger.
::end

## Keputusan yang harus disepakati dengan user

1. Kalau satu jurnal salah, apakah yang lain tetap diposting? (Biasanya ya.)
2. Siapa yang memperbaiki, dan apakah file dikirim ulang penuh atau hanya yang gagal?
3. Apakah ada baris trailer berisi jumlah baris dan total untuk kontrol?
4. Format angka, tanggal, encoding, dan pemisah.

## Upload dari laptop

Di SAP GUI: `CL_GUI_FRONTEND_SERVICES=>GUI_UPLOAD`. Di Fiori: RAP dengan field attachment (`@Semantics.largeObject`), lalu proses isinya di action. Untuk Excel di ABAP Cloud, gunakan XCO XLSX (`xco_cp_xlsx`).

::lat Tambah mode test
Tambahkan parameter `p_test`. Saat aktif, program menampilkan hasil tanpa posting. Di mana percabangannya ditaruh?
::jawab
Di poster, bukan di report: implementasi `ZCL_JOURNAL_POSTER_CHECK` memanggil `BAPI_ACC_DOCUMENT_CHECK`. Report hanya memilih implementasi. Dengan begitu seluruh alur parsing dan validasi sama persis dengan mode asli. Buat mode test sebagai default.
::end

::quiz Baris 57 punya nilai "12x00". Perilaku terbaik?
- Program dump
- Lewati diam-diam
+ Catat error baris 57, tolak jurnal itu, lanjut ke jurnal lain
> Jurnal yang kehilangan satu baris juga tidak balance, jadi seluruh ext_id itu ditolak.
::end

@@ idoc | Integrasi | IDoc dan ALE | 14 | Klasik
**IDoc (Intermediate Document)** adalah format pesan asinkron milik SAP. Dipakai antar sistem SAP, dan antara SAP dengan PI/PO.

## Anatomi

- **Control record** (`EDIDC`): pengirim, penerima, tipe pesan, status.
- **Data record** (`EDID4`): segmen bertingkat, mirip elemen XML.
- **Status record** (`EDIDS`): riwayat.

| Istilah | Arti | Padanan |
|---|---|---|
| Basic type | Struktur, misalnya `ORDERS05` | Schema |
| Message type | Arti bisnis, misalnya `ORDERS` | Nama event |
| Partner profile (`WE20`) | Aturan per mitra | Konfigurasi consumer/producer |
| Port (`WE21`) | Tujuan teknis | Alamat broker |
| Process code | Fungsi pemroses | Listener method |

::java
IDoc ≈ pesan Kafka yang tersimpan di tabel, dengan status per pesan dan UI untuk replay. Retry dan dead letter bawaan, tinggal diproses ulang.
::end

## Status

| Status | Arti |
|---|---|
| 03 | Outbound: dikirim ke port |
| 12 | Outbound: dispatch OK |
| 02 | Outbound: gagal kirim ke port |
| 64 | Inbound: siap diproses |
| 53 | Inbound: **berhasil** |
| 51 | Inbound: **gagal di aplikasi** |
| 56 | Inbound: error (sering partner profile) |

## T-code

| T-code | Fungsi |
|---|---|
| `WE02` / `WE05` | Lihat IDoc |
| `BD87` | Proses ulang |
| `WE19` | Buat IDoc test dari yang sudah ada |
| `WE30`, `WE31` | Buat tipe dan segmen |
| `WE60` | Dokumentasi struktur |
| `SM58` | tRFC yang gagal terkirim |

## Posting jurnal lewat IDoc

Tersedia tipe pesan standar untuk dokumen akuntansi, termasuk yang dihasilkan dari BAPI `ACC_DOCUMENT` (generator `BDBG`). Fungsi inbound-nya memanggil BAPI yang sama dengan bab sebelumnya, jadi semua pengetahuan error-nya berlaku.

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

    " proses, lalu laporkan status
    APPEND VALUE #( docnum = ls_ctrl-docnum
                    status = '53'
                    msgty  = 'S' msgid = 'ZLOAN' msgno = '001' ) TO idoc_status.
  ENDLOOP.
ENDFUNCTION.
```

Commit dilakukan framework ALE, bukan fungsimu.

::lat IDoc status 51
Ada 40 IDoc status 51 dengan pesan "Posting period 012 2026 is not open". Apa langkahmu?
::jawab
Ini error data/konfigurasi, bukan kode. Minta tim Finance membuka periode atau menentukan tanggal. Setelah itu proses ulang massal di `BD87`. Jangan kirim ulang dari sumber, karena akan membuat IDoc baru dan jurnal dobel.
::end

::quiz IDoc inbound status 53 berarti?
- Menunggu
+ Dokumen aplikasi berhasil diposting
- Gagal, perlu diulang
> 51 gagal di aplikasi, 53 sukses, 64 siap diproses.
::end

@@ http | Integrasi | REST, RFC, dan koneksi Spring Boot ke SAP | 18 | Keduanya
## ABAP memanggil REST API

Cara klasik dengan destination `SM59` (tipe G untuk HTTP eksternal):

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

Cara ABAP Cloud:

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

Bungkus dengan `TRY ... CATCH cx_web_http_client_error cx_http_dest_provider_error`.

## Sertifikat dan koneksi

| Masalah | Cek |
|---|---|
| SSL handshake gagal | `STRUST`: impor sertifikat server ke PSE SSL Client |
| Timeout / connection refused | `SM59` → Connection Test, firewall, proxy |
| Detail trace HTTP | `SMICM` → trace file |
| Service inbound 403/404 | `SICF`: node aktif? otorisasi? |

`STRUST` adalah truststore Java-mu. Masa berlaku sertifikat yang habis adalah penyebab klasik integrasi mati mendadak.

## Java memanggil BAPI lewat JCo

```java
JCoDestination dest = JCoDestinationManager.getDestination("S4_DEV");
JCoRepository repo  = dest.getRepository();
JCoFunction post    = repo.getFunction("BAPI_ACC_DOCUMENT_POST");

JCoStructure hdr = post.getImportParameterList().getStructure("DOCUMENTHEADER");
hdr.setValue("COMP_CODE", "1000");
hdr.setValue("DOC_TYPE", "SA");
// ... isi tanggal, ACCOUNTGL, CURRENCYAMOUNT

JCoContext.begin(dest);                 // WAJIB: satu sesi untuk post + commit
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
Tanpa `JCoContext.begin/end`, panggilan post dan commit bisa memakai koneksi berbeda dari pool. Hasilnya: nomor dokumen kembali, tapi jurnal tidak pernah tersimpan.
::end

## Pilih cara integrasi

| Kebutuhan | Pilihan |
|---|---|
| Baca data real-time | OData dari CDS/RAP |
| Tulis transaksi, butuh jawaban | OData Web API atau SOAP API standar |
| Sistem lama, hanya ada BAPI | RFC lewat JCo |
| Volume besar, boleh telat | IDoc, file, atau event |
| Banyak sistem, transformasi rumit | Middleware (PI/PO, Integration Suite) |

::lat Diagnosa 5 menit
Interface ke bank mati sejak pagi. `SM59` connection test: "SSL handshake failed". Langkahmu?
::jawab
(1) `STRUST` → PSE yang dipakai destination → cek tanggal kedaluwarsa sertifikat server dan CA. (2) Bandingkan dengan sertifikat baru dari bank. (3) Impor root/intermediate baru, simpan, dan restart ICM kalau perlu (`SMICM`). (4) Tes ulang, lalu proses pesan yang gagal.
::end

::quiz Post BAPI dari JCo mengembalikan nomor dokumen tapi data tidak ada. Penyebab khas?
- Versi JDK
+ Commit dipanggil di sesi/koneksi berbeda
- Encoding
> Pakai JCoContext.begin dan end supaya stateful.
::end

@@ pipo1 | Integrasi | PI/PO: konsep dan arsitektur | 16 | Klasik
**SAP PI (Process Integration)** adalah middleware. **SAP PO (Process Orchestration)** adalah PI ditambah BPM (workflow) dan BRM (aturan bisnis) dalam satu server Java. Orang kantor biasanya menyebut semuanya "PIPO".

::java
PI/PO ≈ Apache Camel atau Spring Integration yang punya UI konfigurasi, katalog, dan monitoring. Server PO sendiri berjalan di Java, jadi log dan mapping-nya akan terasa akrab.
::end

## Peran

1. Menerima pesan dari sistem A dengan protokol apa pun.
2. Menentukan tujuan (routing).
3. Mengubah format (mapping).
4. Mengirim ke sistem B dengan protokol lain.
5. Mencatat, mengulang, dan memberi alert.

## Komponen

| Komponen | Isi | Padanan |
|---|---|---|
| **SLD** System Landscape Directory | Daftar sistem dan produk | Service registry |
| **ESR** Enterprise Services Repository | Desain: struktur data, interface, mapping | Repo schema + kode mapper |
| **ID** Integration Directory | Konfigurasi: siapa ke siapa, lewat adapter apa | `application.yml` per environment |
| **AAE / AEX** Advanced Adapter Engine | Mesin runtime Java | Runtime Camel |
| **Integration Server** | Mesin ABAP, hanya di dual-stack | Runtime lama |
| **NWDS** | IDE berbasis Eclipse untuk iFlow | IntelliJ |

**Dual-stack** (ABAP + Java) adalah gaya PI lama. PO 7.5 umumnya **Java-only**. Cek yang mana di kantormu, karena cara monitoring-nya berbeda.

## Adapter

| Adapter | Untuk |
|---|---|
| IDoc | SAP ↔ PI |
| RFC | Panggil FM/BAPI |
| Proxy (XI 3.0) | ABAP Proxy |
| SOAP / REST | Web service |
| File (NFS/FTP/FTPS) | File, termasuk folder yang terlihat di AL11 |
| SFTP | File aman |
| JDBC | Langsung ke database |
| JMS | Message queue |

## Quality of Service

| QoS | Arti | Contoh |
|---|---|---|
| **BE** Best Effort | Sinkron, tanpa jaminan ulang | Cek saldo |
| **EO** Exactly Once | Asinkron, dijamin sekali | Posting jurnal |
| **EOIO** Exactly Once In Order | Asinkron, sekali dan berurutan | Update master data |

EOIO memakai antrean. Satu pesan gagal akan **menahan semua pesan di belakangnya**, mirip satu partisi Kafka dengan poison message.

## Alur pesan

1. Sender adapter menerima, memberi message ID, menyimpan pesan.
2. Receiver determination: ke siapa?
3. Interface determination: interface dan mapping apa?
4. Mapping.
5. Receiver adapter mengirim.
6. Status disimpan.

## Masa depan PI/PO

Mainstream maintenance PI/PO 7.5 berakhir **31 Desember 2027**. Extended maintenance tersedia sampai akhir 2030, tapi itu opsi berbayar. Penerusnya **SAP Integration Suite**. Jadi: belajar PI/PO untuk merawat dan memigrasi, bukan untuk membangun hal baru besar-besaran. Sumber: [SAP Learning](https://learning.sap.com/courses/sap-process-orchestration-to-sap-integration-suite-migration/understanding-the-rationale-for-a-migration).

::lat Pilih QoS
Tentukan QoS: (1) Spring Boot minta saldo akun, (2) kirim 10.000 jurnal malam hari, (3) sinkron perubahan status nasabah yang urutannya penting.
::jawab
(1) BE, sinkron. (2) EO: tiap jurnal berdiri sendiri, kegagalan satu tidak menahan yang lain. (3) EOIO dengan queue per nasabah atau kelompok, supaya satu masalah tidak menahan semuanya.
::end

::quiz Interface EOIO macet total sejak satu pesan error. Kenapa?
- Adapter mati
+ Pesan berikutnya menunggu giliran karena harus berurutan
- Mapping lambat
> Perbaiki atau batalkan pesan paling depan, antrean akan jalan lagi.
::end

@@ pipo2 | Integrasi | PI/PO: membuat interface | 20 | Klasik
Contoh kasus: microservice mengirim jurnal lewat REST/JSON, PI/PO meneruskannya ke SAP.

## Tahap desain (ESR)

1. **Software Component Version + namespace**, misalnya `urn:company:loan:journal`.
2. **Data Type** (atau impor XSD sebagai *External Definition*).
3. **Message Type**: elemen akar dari data type.
4. **Service Interface**: outbound (pengirim) dan inbound (penerima), sync atau async.
5. **Message Mapping**: hubungkan field.
6. **Operation Mapping**: pasangkan interface sumber, tujuan, dan mapping.

Kalau tujuannya IDoc atau RFC, strukturnya **diimpor** dari sistem SAP, tidak dibuat manual.

::java
Data Type = class DTO. Message Type = `@XmlRootElement`. Service Interface = interface `@WebService`. Message Mapping = MapStruct dengan UI drag and drop. Operation Mapping = konfigurasi mapper mana untuk endpoint mana.
::end

## Tahap konfigurasi (ID)

Di PO Java-only, pakai **Integrated Configuration (ICO)** atau iFlow di NWDS. Satu objek berisi semuanya:

| Tab | Isi |
|---|---|
| Inbound Processing | Sender channel |
| Receiver | Aturan routing |
| Receiver Interfaces | Operation mapping |
| Outbound Processing | Receiver channel |
| Advanced Settings | Logging, staging |

**Communication Channel** menyimpan detail adapter: URL, user, folder, polling interval.

Di dual-stack klasik, isinya terpecah jadi Sender Agreement, Receiver Determination, Interface Determination, dan Receiver Agreement.

## Jenis mapping

| Jenis | Kapan |
|---|---|
| Graphical | 80% kasus |
| UDF (User Defined Function) | Logika kecil Java di dalam graphical |
| **Java mapping** | Transformasi rumit, file besar |
| XSLT | Transformasi XML murni |
| ABAP mapping | Hanya dual-stack |

## Java mapping

Di sini kamu langsung produktif:

```java
import com.sap.aii.mapping.api.*;
import java.io.*;

public class JournalMapping extends AbstractTransformation {

    @Override
    public void transform(TransformationInput in, TransformationOutput out)
            throws StreamTransformationException {
        String msgId = in.getInputHeader().getMessageId();
        getTrace().addInfo("Mapping jurnal " + msgId);

        try (InputStream is = in.getInputPayload().getInputStream();
             OutputStream os = out.getOutputPayload().getOutputStream()) {

            // parse is, bangun XML tujuan, tulis ke os
            // pakai StAX untuk pesan besar, jangan DOM

        } catch (Exception e) {
            throw new StreamTransformationException("Mapping gagal: " + e.getMessage(), e);
        }
    }
}
```

Build jadi JAR, unggah ke ESR sebagai **Imported Archive**, pilih di Operation Mapping. Perhatikan versi JDK: server PO 7.5 memakai Java lama, jadi jangan memakai fitur Java modern seperti `record` atau `var`.

## Konsep queue dan context

Ini yang paling membingungkan di graphical mapping. Setiap field dibaca sebagai **antrean nilai** yang dipisah **context change** (batas induk). Fungsi penting: `removeContexts`, `splitByValue`, `collapseContexts`, `useOneAsMany`, `createIf`, `mapWithDefault`. Kalau jumlah baris keluaran salah, buka **Display Queue** dan bandingkan context-nya.

## File adapter ke folder AL11

Channel File dengan transport protocol **NFS** membaca folder yang di-mount ke server PO. Kalau folder itu sama dengan yang terlihat di AL11, maka pola lengkapnya:

ABAP menulis file di folder AL11 → PO polling folder → konversi isi (File Content Conversion: CSV ke XML) → mapping → kirim ke API → file diarsipkan.

::lat Rancang objek
Sebutkan semua objek ESR untuk kasus JSON jurnal → `BAPI_ACC_DOCUMENT_POST`.
::jawab
Data type dan message type untuk jurnal (dari XSD), service interface outbound, impor RFC `BAPI_ACC_DOCUMENT_POST` dari S/4, message mapping (satu item sumber menghasilkan satu baris ACCOUNTGL dan satu baris CURRENCYAMOUNT), operation mapping. Kendala: BAPI butuh commit. RFC adapter punya opsi *Commit Handling*, tapi lebih aman memanggil **FM wrapper Z** atau ABAP Proxy yang melakukan posting, log, dan commit sendiri.
::end

::quiz Objek yang menyimpan URL, user, dan folder tujuan adalah?
- Message mapping
+ Communication channel
- Service interface
> Itu bagian konfigurasi di Integration Directory, berbeda per environment.
::end

@@ pipo3 | Integrasi | PI/PO: ABAP proxy, monitoring, troubleshooting | 16 | Klasik
## ABAP Proxy

Cara paling rapi menghubungkan SAP dengan PI/PO. Interface dari ESR di-generate jadi class/interface ABAP lewat `SPROXY`.

**Inbound** (PI → SAP): kamu mengisi method:

```abap
METHOD zii_journal_in~post_async.
  TRY.
      DATA(ls_journal) = map_to_internal( input-journal_mt ).
      NEW zcl_journal_import( )->post_one( ls_journal ).
    CATCH zcx_journal_error INTO DATA(lx).
      " fault supaya PI/SXMB_MONI mencatat error aplikasi dan bisa di-restart
      RAISE EXCEPTION TYPE zcx_fmt_journal_fault
        EXPORTING standard = VALUE #( fault_text = lx->get_text( ) ).
  ENDTRY.
ENDMETHOD.
```

**Outbound** (SAP → PI):

```abap
TRY.
    NEW zco_loan_status_out( )->send_async( output = ls_output ).
    COMMIT WORK.       " pesan async baru terkirim setelah commit
  CATCH cx_ai_system_fault INTO DATA(lx).
ENDTRY.
```

::warn
Outbound async tanpa `COMMIT WORK` tidak pernah terkirim, dan tidak ada error. Ini kasus "pesannya hilang" yang paling sering.
::end

## Monitoring

| Tempat | Alat |
|---|---|
| Sisi Java (PO) | `/pimon` di browser: Message Monitor, Channel Monitor, Queue Monitor |
| Sisi ABAP | `SXMB_MONI` (pesan proxy), `SXI_MONITOR` |
| Antrean qRFC | `SMQ1` (keluar), `SMQ2` (masuk) |
| IDoc | `WE02`, `SM58` |
| Konfigurasi proxy | `SXMB_ADM`, `SLDCHECK` |

## Melacak satu pesan

1. Dapatkan ID bisnis dari user, misalnya nomor transaksi.
2. Cari di Message Monitor berdasarkan waktu dan interface. Kalau *User-Defined Search* aktif, bisa langsung cari nomor transaksi.
3. Buka **Audit Log**: langkah demi langkah dengan jam.
4. Salin **message ID**, cari ID yang sama di `SXMB_MONI` di sisi SAP.
5. Lihat payload sebelum dan sesudah mapping.

Message ID itu trace ID-mu. Sama seperti correlation ID di log microservice.

## Error umum

| Pesan | Lapisan | Tindakan |
|---|---|---|
| Channel merah, "Connection refused" | Jaringan/tujuan | Cek tujuan dan firewall, restart channel |
| "Mapping failed ... cannot create target element" | Mapping | Field wajib kosong di sumber, test dengan payload itu |
| HTTP 401/403 | Kredensial | User/password di channel, sertifikat |
| Status *Holding* | EOIO | Cari pesan paling depan di queue |
| *To Be Delivered* lama | Adapter engine | Thread adapter penuh |
| Application error di SXMB_MONI | Kode ABAP | Cek fault, perbaiki data, restart |
| Error "HTTP_RESP_STATUS_CODE_NOT_OK" | Koneksi ke PO | `SM59` tipe H, status server PO |

## Siapa yang memperbaiki

- Error sistem (jaringan, server): tunggu pulih, pesan akan otomatis diulang atau direstart.
- Error aplikasi (periode tutup, akun salah): perbaiki data atau konfigurasi, lalu restart pesan yang sama.
- Jangan minta pengirim mengirim ulang sebelum yakin pesan lama dibatalkan.

::lat Telusuri
Microservice mengirim jurnal, dapat HTTP 200 dari PO, tapi jurnal tidak ada di SAP. Di mana kamu mencari?
::jawab
200 pada interface async hanya berarti PO **menerima**. Urutan cek: (1) Message Monitor PO, apakah *Delivered*? (2) Kalau Delivered, `SXMB_MONI` di SAP dengan message ID yang sama. (3) Application error atau masih di antrean (`SMQ2`)? (4) `SLG1` atau tabel log Z. Biasanya ketemu di langkah 3.
::end

::quiz Proxy outbound async dipanggil tapi tidak muncul di SXMB_MONI. Penyebab?
+ Tidak ada COMMIT WORK
- Mapping salah
- Channel mati
> Pesan baru ditulis ke antrean saat commit.
::end

@@ cpi | Integrasi | Integration Suite: penerus PI/PO | 12 | Modern
**SAP Integration Suite** adalah platform integrasi cloud SAP. Bagian utamanya **Cloud Integration** (dulu dan masih sering disebut **CPI**).

## PI/PO ke Integration Suite

| PI/PO | Integration Suite |
|---|---|
| ESR + ID + ICO | **iFlow** (satu diagram BPMN) |
| Java mapping, UDF | **Groovy script**, message mapping, XSLT |
| Communication channel | Adapter di dalam iFlow |
| SLD | Tidak ada |
| `/pimon` | Monitor Integrations and APIs |
| Alias kredensial di channel | Security Material |
| BPM | SAP Build Process Automation |
| File adapter NFS | Tidak ada. Pakai SFTP |

Selain Cloud Integration ada **API Management**, **Event Mesh**, **Open Connectors**, dan **Integration Advisor**. Kalau data tidak boleh keluar dari data center, ada **Edge Integration Cell** yang menjalankan runtime di Kubernetes milik sendiri.

::java
Runtime Cloud Integration dibangun di atas Apache Camel. iFlow = Camel route, exchange property dan header artinya sama, Groovy script menerima object `Message`. Pengalaman Java-mu langsung terpakai.
::end

## Contoh Groovy

```groovy
import com.sap.gateway.ip.core.customdev.util.Message
import groovy.json.JsonSlurper

Message processData(Message message) {
    def json  = new JsonSlurper().parse(message.getBody(Reader))
    def total = json.items.sum { it.amount as BigDecimal }

    if (total.compareTo(BigDecimal.ZERO) != 0) {
        throw new IllegalStateException("Jurnal ${json.externalId} tidak balance: ${total}")
    }
    message.setHeader("X-External-Id", json.externalId)
    return message
}
```

## Menyambung ke on-premise

**Cloud Connector** dipasang di jaringan internal dan membuka tunnel keluar ke cloud. Tidak perlu membuka port masuk di firewall. Setiap host dan path yang boleh diakses harus didaftarkan.

## Pola async yang aman

Terima → simpan ke **JMS queue** → balas 202 → iFlow kedua mengambil dari queue → panggil SAP → retry otomatis → dead letter setelah N kali. Pola ini menggantikan EO milik PI/PO.

## Rencana migrasi

1. Jalankan **Migration Assessment** untuk menginventarisasi ICO dan tingkat kesulitannya.
2. Buang interface yang sudah tidak dipakai. Jumlahnya sering mengejutkan.
3. Pindahkan yang sederhana dengan migration tooling.
4. Tulis ulang yang rumit. Kadang jawabannya bukan iFlow, tapi API langsung.
5. Jalan paralel, bandingkan payload, lalu pindah per interface.

::lat Pilah interface
Mana yang paling sulit dipindah? (a) SOAP ke SOAP dengan graphical mapping, (b) file NFS dari AL11 dengan content conversion, (c) ccBPM/BPM dengan langkah persetujuan.
::jawab
(c) paling sulit, perlu desain ulang. (b) sedang: perlu server SFTP di depan folder dan penggantian content conversion dengan CSV-to-XML converter. (a) paling mudah, biasanya bisa dimigrasi dengan tool.
::end

::quiz Cloud Integration perlu membaca file di folder AL11. Apa yang dibutuhkan?
- Adapter NFS
+ Server SFTP yang membuka folder itu
- Akses SAP GUI
> Cloud Integration tidak punya akses filesystem ke server SAP.
::end

@@ event | Integrasi | Event-driven: dari RAP ke Kafka | 12 | Modern
## Business event di RAP

Deklarasi di BDEF:

```abap
  event LoanApproved parameter ZA_LoanApproved;
```

Memicu di saver class:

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

Butuh `with additional save` di BDEF.

Event hanya terbit kalau transaksi berhasil. Masalah dual-write yang biasanya kamu selesaikan dengan outbox sudah ditangani framework.

## Konsumsi lokal

```abap
CLASS lhe_loan DEFINITION INHERITING FROM cl_abap_behavior_event_handler.
  PRIVATE SECTION.
    METHODS on_approved FOR ENTITY EVENT events FOR Loan~LoanApproved.
ENDCLASS.
```

Handler jalan asinkron di sesi lain, mirip `@TransactionalEventListener(AFTER_COMMIT)` + `@Async`.

## Keluar ke sistem lain

Event binding memberi nama topic, lalu **Enterprise Event Enablement** (T-code `/IWXBE/CONFIG`) mengirimnya ke:

- **SAP Event Mesh**
- **Advanced Event Mesh** (berbasis Solace)
- Kafka, biasanya lewat jembatan di Integration Suite (Kafka adapter) atau connector

Formatnya **CloudEvents**. Object standar juga menerbitkan event, misalnya business partner atau purchase order berubah. Daftarnya di [api.sap.com](https://api.sap.com).

::java
Event SAP umumnya **tipis** (notification event): hanya key. Consumer memanggil OData untuk detail. Kalau mau event tebal, isi `parameter` sendiri. Pertimbangannya sama dengan event-carried state transfer.
::end

## Kapan event, kapan bukan

| Kebutuhan | Pilihan |
|---|---|
| Beri tahu banyak sistem bahwa sesuatu terjadi | Event |
| Butuh jawaban langsung | API sinkron |
| Pindah jutaan baris | CDC / Datasphere / file |
| Posting jurnal dari luar | API atau queue dengan idempotency, bukan event notifikasi |

::lat Rancang alur
Setelah pinjaman disetujui di SAP, microservice notifikasi (Spring Boot + Kafka) harus mengirim SMS. Gambarkan alurnya.
::jawab
RAP action approve → status berubah → save → `LoanApproved` terbit → Event Mesh → iFlow atau connector → topic Kafka `loan.approved` → Spring `@KafkaListener` → cek idempotency pakai event ID → kirim SMS. Kalau butuh nomor HP, listener memanggil OData SAP atau event dibuat tebal (perhatikan data pribadi).
::end

::quiz Transaksi RAP di-rollback setelah RAISE ENTITY EVENT. Apakah event terkirim?
- Ya
+ Tidak
- Tergantung broker
> Event terikat ke transaksi dan baru dikirim setelah commit.
::end
