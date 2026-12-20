@@ clean | ABAP modern | Clean core dan ABAP Cloud | 14 | Modern
## Masalah yang mau diselesaikan

Perusahaan menumpuk ribuan program Z yang menyentuh tabel dan fungsi internal SAP. Setiap upgrade, semuanya harus dites dan diperbaiki. **Clean core** artinya: kode tambahan boleh ada, tapi tidak mengikat ke bagian dalam SAP.

::java
Bayangkan library yang kamu pakai lewat package `internal.*` dan reflection. Setiap naik versi, aplikasimu rusak. Clean core = hanya pakai public API.
::end

## Level A sampai D

Sejak Agustus 2025 SAP memakai konsep level, menggantikan model 3-tier yang masih banyak disebut di artikel lama.

| Level | Isi | Sikap |
|---|---|---|
| **A** | Hanya released API dan extension point, gaya ABAP Cloud | Target untuk semua kode baru |
| **B** | Memakai classic API yang terdokumentasi, misalnya banyak BAPI | Masih dianggap baik |
| **C** | Mengakses objek internal SAP | Risiko, harus dikelola |
| **D** | Modifikasi, tulis langsung ke tabel SAP, objek yang dilarang | Hindari dan bersihkan |

Sumber: [SAP News](https://news.sap.com/?p=236525) dan [SAP Learning](https://learning.sap.com/courses/practicing-clean-core-extensibility-for-sap-s-4hana-cloud/explaining-extensibility-model-best-practices_e290f382-800e-40ef-a203-85a13115f487).

## Apa itu ABAP Cloud

ABAP Cloud adalah **cara development**, bukan produk cloud. Bisa dipakai di on-premise mulai rilis 2022. Cirinya:

- Class/objek diset ke language version **ABAP for Cloud Development**.
- Compiler menolak statement lama: `WRITE`, `PERFORM`, `CALL SCREEN`, `OPEN DATASET`, Dynpro.
- Compiler menolak objek SAP yang tidak di-*release*.
- Model programnya RAP, UI-nya Fiori, tools-nya ADT.

## Mencari pengganti

1. Buka objek lama di ADT, lihat tab **Properties → API State**. Kalau ada "successor", tampil di sana.
2. Cari di [Cloudification Repository Viewer](https://sap.github.io/abap-atc-cr-cv-s4hc/).
3. Cari API di [api.sap.com](https://api.sap.com).

| Lama | Pengganti |
|---|---|
| `SELECT ... FROM bkpf` | `I_JournalEntry` |
| `SELECT ... FROM acdoca` | `I_JournalEntryItem` |
| `BAPI_ACC_DOCUMENT_POST` | `I_JournalEntryTP` |
| `sy-datum` | `cl_abap_context_info=>get_system_date( )` |
| `cl_http_client` | `cl_web_http_client_manager` |
| `BAL_LOG_*` | `cl_bali_log` |

## Kalau belum ada API yang released

Buat **wrapper**: class klasik yang membungkus BAPI, lalu kamu release sendiri (contract C1) supaya bisa dipanggil dari kode ABAP Cloud. Nanti kalau SAP merilis API resmi, cukup ganti isi wrapper.

```abap
" Interface bersih yang dilihat kode cloud
INTERFACE zif_journal_poster PUBLIC.
  METHODS post IMPORTING is_journal     TYPE zif_journal_types=>ty_journal
               RETURNING VALUE(rs_key)  TYPE zif_journal_types=>ty_key
               RAISING   zcx_journal_error.
ENDINTERFACE.
```

Ini anti-corruption layer, pola yang sudah kamu kenal dari microservices.

::lat Klasifikasi
Beri level: (1) class yang memanggil I_JournalEntryTP, (2) report yang memanggil BAPI_ACC_DOCUMENT_POST, (3) program yang SELECT tabel internal SAP tanpa view resmi, (4) UPDATE ke BSEG.
::jawab
(1) A. (2) B, karena BAPI itu classic API terdokumentasi; pastikan statusnya di Cloudification Repository. (3) C umumnya. (4) D.
::end

::quiz ABAP Cloud bisa dipakai di S/4HANA on-premise?
- Tidak, hanya di cloud
+ Bisa, mulai rilis 2022
- Bisa di semua rilis termasuk ECC
> ABAP Cloud adalah model development. Untuk on-premise, SAP merekomendasikannya mulai S/4HANA 2022.
::end

@@ rap1 | ABAP modern | RAP dasar: Spring Boot versi SAP | 20 | Modern
**RAP (ABAP RESTful Application Programming Model)** adalah framework resmi untuk membuat aplikasi transaksi dan API. Kalau kamu paham Spring Boot, RAP paling cepat nyambung.

::java
| Spring Boot | RAP |
|---|---|
| `@Entity` | CDS root view entity |
| DTO | CDS projection view |
| `JpaRepository` | Managed scenario, CRUD otomatis |
| `@Service` + validasi | Behavior definition + behavior implementation |
| `@Transactional` | Fase interaction lalu save sequence |
| `@RestController` | Service definition + service binding |
| `@Version` | ETag |
| Swagger UI | Preview Fiori Elements |
::end

## Lapisan objek

1. Tabel database `zloan`
2. CDS root view `ZR_Loan`
3. Behavior definition (BDEF) `ZR_Loan`
4. Behavior implementation class `ZBP_R_LOAN`
5. Projection view `ZC_Loan` dan projection behavior
6. Service definition `ZUI_LOAN`
7. Service binding `ZUI_LOAN_O4` (OData V4)

## Root view

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Pinjaman'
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

Dengan ini saja kamu sudah punya CRUD lengkap, locking, dan ETag, tanpa menulis SQL.

## Managed atau unmanaged

| Skenario | Kapan |
|---|---|
| **Managed** | Tabel milik sendiri. Framework yang INSERT/UPDATE |
| **Managed + unmanaged save** | CRUD otomatis, tapi simpan lewat BAPI |
| **Unmanaged** | Bungkus logika lama sepenuhnya |

## Generator

Klik kanan tabel di ADT → **Generate ABAP Repository Objects** → pilih OData UI Service. Semua lapisan terbentuk dalam hitungan detik, seperti Spring Initializr plus scaffolding CRUD. Cara terbaik belajar: generate, lalu baca hasilnya.

::lat Aplikasi pertama
Buat tabel `zloan_<inisial>` dengan UUID key dan field admin, jalankan generator, publish service binding, lalu klik Preview.
::jawab
Urutan: tabel → activate → Generate Objects → cek nama → Finish → buka service binding → **Publish** → pilih entity → **Preview**. Aplikasi Fiori list report terbuka di browser. Kalau tombol Create tidak muncul, cek `use create;` di projection behavior. Semua ini bisa dilakukan di trial cloud gratis.
::end

::quiz Di RAP managed, siapa yang menulis INSERT ke tabel?
- Kamu, di class behavior
+ Framework RAP
- Service binding
> Seperti JpaRepository.save(). Kamu fokus ke validasi dan aksi bisnis.
::end

::quiz Tabel lama hanya boleh diisi lewat BAPI. Pilih skenario apa?
- Managed murni
+ Managed dengan unmanaged save, atau unmanaged
- Tidak bisa memakai RAP
> Framework tetap mengurus buffer dan draft, kamu yang menentukan cara simpan.
::end

@@ rap2 | ABAP modern | RAP lanjut: validation, determination, action, draft | 20 | Modern
## Menambah logika bisnis di BDEF

```abap
  determination setInitialStatus on modify { create; }
  validation checkPrincipal on save { create; field Principal; }

  action ( features : instance ) approve result [1] $self;
  internal action recalcSchedule;
```

| Konsep | Kapan jalan | Padanan |
|---|---|---|
| Determination | Otomatis isi nilai | `@PrePersist` |
| Validation | Sebelum simpan, bisa menolak | `@Valid` + validator |
| Action | Dipanggil user/API | `POST /loans/{id}/approve` |
| Feature control | Tombol aktif atau tidak | `@PreAuthorize` + state machine |
| Side effects | Refresh field di UI | - |

## Implementasi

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
                                 text     = 'Pokok pinjaman harus lebih dari 0' )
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

Tiga parameter yang muncul di mana-mana:

- `keys`: daftar instance yang diproses. **Selalu jamak**, jangan anggap satu.
- `failed`: instance yang ditolak.
- `reported`: pesan untuk user.

## Dua fase

1. **Interaction phase**: create, update, action, determination on modify. Perubahan masih di *transactional buffer* (mirip persistence context).
2. **Save sequence**: validation on save → `finalize` → `check_before_save` → *point of no return* → `adjust_numbers` → `save`. Setelah titik itu tidak boleh gagal.

::warn
Di dalam RAP **dilarang** memakai `COMMIT WORK`, `ROLLBACK WORK`, atau BAPI yang commit sendiri. Framework yang memegang transaksi. Melanggar berarti dump `BEHAVIOR_ILLEGAL_STATEMENT`.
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

Draft menyimpan input user yang belum selesai di tabel terpisah. User bisa menutup browser dan lanjut besok. Validasi baru wajib lolos saat Activate.

## Parent-child

`composition [0..*] of ZR_LoanItem as _Item` di root dan `association to parent ZR_Loan` di child. Hapus parent otomatis menghapus child, seperti `cascade = ALL, orphanRemoval = true`.

::lat Cegah approve dua kali
Tombol Approve harus mati kalau status sudah `A`. Method apa yang diisi?
::jawab
Feature control instance:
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
Ini berlaku di UI maupun saat API dipanggil langsung.
::end

::quiz Kenapa parameter `keys` harus selalu di-LOOP?
- Karena sintaksnya wajib
+ Karena framework bisa mengirim banyak instance sekaligus
- Karena urutannya acak
> Memproses hanya keys[ 1 ] adalah bug yang baru terlihat saat user memilih beberapa baris.
::end

::quiz COMMIT WORK di dalam action RAP akan...
- Mempercepat simpan
- Diabaikan
+ Menyebabkan dump
> RAP memegang kendali transaksi, sama seperti kamu tidak memanggil connection.commit() di dalam @Transactional.
::end

@@ eml | ABAP modern | EML: memanggil business object dari ABAP | 12 | Modern
**EML (Entity Manipulation Language)** adalah sintaks untuk memakai BO RAP dari kode ABAP: milikmu atau milik SAP. Ini "service layer client" bawaan bahasa.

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

" SIMPAN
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

| Simbol | Arti |
|---|---|
| `%cid` | ID sementara dari pemanggil, untuk mencocokkan hasil |
| `%tky` | Key lengkap (termasuk penanda draft) |
| `%data` | Semua field data |
| `%control` | Penanda field mana yang diisi |
| `%param` | Parameter atau hasil action |
| `%msg` | Object pesan |
| `%pid` | ID sementara untuk late numbering |

::java
`MODIFY` = `repository.save()` ke persistence context. `COMMIT ENTITIES` = `flush()` + commit. Keduanya bisa gagal, jadi **dua-duanya harus dicek**: FAILED dari MODIFY dan FAILED dari COMMIT.
::end

## Late numbering

Beberapa BO SAP baru memberi nomor saat save. Nomor final diambil dengan `CONVERT KEY` di antara `COMMIT ENTITIES BEGIN` dan `END`, atau dari response commit. Kamu akan memakainya di bab GL posting modern.

## IN LOCAL MODE

Dipakai hanya **di dalam** implementasi BO sendiri. Melewati cek otorisasi dan feature control supaya logika internal tidak terhalang.

::lat Buat 3 pinjaman sekaligus
Gunakan satu MODIFY untuk membuat 3 instance, lalu cetak UUID masing-masing.
::jawab
Isi `WITH VALUE #( ( %cid = 'L1' ... ) ( %cid = 'L2' ... ) ( %cid = 'L3' ... ) )`, lalu:
```abap
LOOP AT ls_mapped-loan INTO DATA(ls_map).
  out->write( |{ ls_map-%cid } -> { ls_map-LoanUuid }| ).
ENDLOOP.
```
`%cid` harus unik di setiap request.
::end

::quiz MODIFY ENTITIES sukses tanpa FAILED, tapi data tidak ada di tabel. Kenapa?
- Salah nama entity
+ Belum COMMIT ENTITIES, atau commit-nya gagal dan tidak dicek
- RAP tidak menyimpan ke DB
> Validation on save baru jalan saat commit.
::end

@@ odata | ABAP modern | Service, OData, dan Fiori Elements | 14 | Modern
## Dari CDS ke API

```abap
@EndUserText.label: 'Service pinjaman'
define service ZUI_LOAN {
  expose ZC_Loan     as Loan;
  expose ZC_LoanItem as LoanItem;
}
```

Lalu buat **service binding** dan pilih tipe:

| Binding | Untuk |
|---|---|
| OData V4 - UI | Aplikasi Fiori |
| OData V4 - Web API | Dipanggil sistem lain, misalnya Spring Boot |
| OData V2 | Kompatibilitas lama |

## OData dalam 2 menit

OData adalah REST dengan query standar:

```http
GET  /Loan?$filter=Status eq 'A' and Principal gt 1000000&$top=20&$orderby=Principal desc
GET  /Loan(LoanUuid=...)?$expand=_Item
POST /Loan
POST /Loan(...)/com.sap.gateway.srvd.zui_loan.v0001.approve
```

Filter, paging, sort, dan expand gratis dari framework. Kamu tidak menulis endpoint satu per satu.

## Memanggil dari Spring Boot

Request tulis butuh **CSRF token** kalau memakai sesi/basic auth:

```java
// 1. Ambil token
ResponseEntity<String> res = rest.exchange(baseUrl, HttpMethod.GET,
    new HttpEntity<>(headers("X-CSRF-Token", "Fetch")), String.class);
String token = res.getHeaders().getFirst("x-csrf-token");
List<String> cookies = res.getHeaders().get(HttpHeaders.SET_COOKIE);

// 2. Kirim POST dengan token DAN cookie yang sama
HttpHeaders h = new HttpHeaders();
h.set("X-CSRF-Token", token);
h.put(HttpHeaders.COOKIE, cookies.stream().map(c -> c.split(";", 2)[0]).toList());
h.setContentType(MediaType.APPLICATION_JSON);
rest.exchange(baseUrl + "/Loan", HttpMethod.POST, new HttpEntity<>(body, h), String.class);
```

403 "CSRF token validation failed" hampir selalu karena cookie sesi tidak ikut dikirim.

## Fiori Elements

Template UI yang digerakkan annotation: List Report, Object Page, Worklist, Analytical List Page. Untuk aplikasi CRUD internal, ini cukup dan tidak butuh developer frontend. Kalau butuh layar khusus, pakai SAPUI5 bebas atau *building blocks*.

## Aktivasi di sistem on-premise

- OData V4: publish lewat T-code `/IWFND/V4_ADMIN`.
- OData V2: `/IWFND/MAINT_SERVICE`.
- Node HTTP aktif di `SICF`.
- Error: `/IWFND/ERROR_LOG`, dan cek juga `/IWBEP/ERROR_LOG` di backend.

Sistem lama banyak memakai **SEGW** (Gateway Service Builder) dengan class `*_DPC_EXT` dan `*_MPC_EXT`. Kalau perlu mengubahnya, logikanya ada di method redefinition di `DPC_EXT`.

::lat Tulis URL
Ambil 10 pinjaman aktif terbesar beserta angsurannya, hanya kolom ID, nama, dan pokok.
::jawab
```http
GET /Loan?$filter=Status eq 'A'&$orderby=Principal desc&$top=10
    &$select=LoanId,CustomerName,Principal&$expand=_Item
```
::end

::quiz Microservice Java perlu membuat data lewat RAP. Binding yang tepat?
- OData V4 UI
+ OData V4 Web API
- OData V2 UI
> Web API tidak membawa metadata UI dan punya kontrak yang lebih stabil untuk integrasi.
::end

@@ enhance | ABAP modern | Enhancement: BAdI, exit, dan field custom | 14 | Keduanya
Cara menyisipkan logika ke proses standar SAP, dari yang paling disarankan:

| Teknik | Bentuk | Level |
|---|---|---|
| **Key user extensibility** | Field dan logika lewat aplikasi Fiori, tanpa ADT | A |
| **Released BAdI** | Implement interface di titik resmi | A |
| **BAdI klasik** (`SE18`/`SE19`) | Sama, tapi tidak released | B |
| **User exit / customer exit** (`CMOD`, `SMOD`) | Include atau FM kosong untuk diisi | B |
| **Validation/substitution FI** (`GGB0`, `GGB1`) | Aturan konfigurasi posting | B |
| **Implicit enhancement** | Menyisip di awal/akhir method SAP | D |
| **Modification** | Mengubah kode SAP dengan access key | D |

::java
BAdI ≈ interface + `ServiceLoader`/Spring bean yang dipanggil framework di titik tertentu. Kamu menyediakan implementasinya, SAP yang memanggil.
::end

## Contoh BAdI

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

## Cara menemukan BAdI

1. Debug: breakpoint di `CL_EXITHANDLER=>GET_INSTANCE` (BAdI klasik), jalankan transaksinya, lihat nama yang lewat.
2. Statement breakpoint untuk `GET BADI` (BAdI baru).
3. Cari di dokumentasi SAP Help atau di ADT: **Released Objects → BAdI definition**.

## Menambah field

- **Append structure**: field `ZZ...` ke tabel standar yang mengizinkan.
- **CI_COBL**: field tambahan di coding block akuntansi, dipakai agar field custom ikut sampai ACDOCA.
- **Custom Fields app**: cara key user, otomatis meneruskan field ke CDS, UI, dan API yang didukung.

::warn
Kode di BAdI posting jalan untuk **semua** posting, termasuk MM, SD, payroll. Batasi di baris pertama dengan company code, document type, atau T-code. Jangan COMMIT, jangan panggil HTTP, dan jangan biarkan exception lolos.
::end

::lat Pilih teknik
"Semua jurnal manual dengan document type SA wajib punya reference." Teknik apa yang paling ringan?
::jawab
Tanpa kode: set field Reference jadi **required** di konfigurasi document type (`OBA7`, opsi *Reference number*). Kalau aturannya lebih rumit, pakai FI validation (`GGB0`/`OB28`). Baru kalau tidak cukup, BAdI. Di SAP, cek konfigurasi dulu sebelum menulis kode.
::end

::quiz Teknik mana yang paling berisiko saat upgrade?
- Released BAdI
+ Modification kode SAP
- Key user field
> Modifikasi harus ditinjau ulang satu per satu di setiap upgrade (SPAU).
::end

@@ auth | ABAP modern | Otorisasi | 10 | Keduanya
## Konsep

- **Authorization object**: aturan dengan beberapa field. Contoh `F_BKPF_BUK` punya field `BUKRS` (company code) dan `ACTVT` (aktivitas).
- **Role** (`PFCG`): kumpulan nilai otorisasi + menu. Diberikan ke user.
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
Role + object ≈ `hasAuthority("JOURNAL_CREATE")` ditambah atribut data (company code). Jadi sejak awal modelnya ABAC, bukan hanya RBAC. Dan **tidak otomatis**: kalau kamu tidak menulis cek, tidak ada cek.
::end

## Di tiap lapisan

| Lapisan | Cara |
|---|---|
| T-code | `S_TCODE`, otomatis |
| CDS baca | Access control (DCL) |
| RAP tulis | `get_global_authorizations`, `get_instance_authorizations` |
| Service OData | Objek `S_SERVICE` / `S_START` |
| File AL11 | `S_DATASET` |
| RFC | `S_RFC` |
| Job | `S_BTCH_JOB` |

## Debug masalah akses

1. User mendapat pesan "not authorized".
2. Minta user langsung buka `SU53`. Terlihat objek dan nilai yang gagal.
3. Untuk yang lebih lengkap, trace di `STAUTHTRACE`.
4. Kirim hasilnya ke tim security untuk ditambah di role.

::warn
Posting otomatis dari interface memakai **user teknis** (tipe System atau Communication). Jangan beri `SAP_ALL`. Beri hanya company code, document type, dan RFC/service yang dibutuhkan. Auditor selalu memeriksa ini.
::end

::lat Cek di RAP
Hanya user dengan ACTVT 02 boleh Approve. Di method apa ceknya?
::jawab
`get_instance_authorizations` (kalau bergantung data) atau `get_global_authorizations` (kalau umum). Di BDEF: `authorization master ( instance )`. Isi `result` dengan `%action-approve = if_abap_behv=>auth-unauthorized` kalau AUTHORITY-CHECK gagal.
::end

::quiz T-code apa untuk melihat cek otorisasi terakhir yang gagal?
- SU01
+ SU53
- SM30
> SU53 menampilkan objek, field, dan nilai yang dibutuhkan versus yang dimiliki.
::end

@@ test | ABAP modern | ABAP Unit, test double, dan ATC | 14 | Keduanya
## Unit test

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

## Mock database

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

Semua `SELECT` ke `ZLOAN_HDR` di class yang dites otomatis dialihkan ke tabel tiruan. Kode produksi tidak perlu diubah.

## Integration test RAP

Pakai EML di test, dan `cl_botd_txbufdbl_bo_test_env` atau `cl_botd_mockemlapi_bo_test_env` untuk meniru BO lain, misalnya `I_JournalEntryTP`.

## ATC: SonarQube-nya SAP

**ABAP Test Cockpit** memeriksa performa, keamanan, kesiapan S/4HANA, dan level clean core. Klik kanan objek → Run As → ATC. Banyak perusahaan memasang ATC sebagai syarat release transport.

Untuk gaya kode, baca [Clean ABAP](https://github.com/SAP/styleguides) dan pakai plugin **ABAP cleaner**.

::lat Test yang gagal dulu
Tulis test untuk aturan "pokok 0 harus ditolak" pada method `validate( iv_principal )` yang melempar `zcx_loan_error`.
::jawab
```abap
METHOD zero_principal_rejected.
  TRY.
      mo_cut->validate( 0 ).
      cl_abap_unit_assert=>fail( 'Harusnya ditolak' ).
    CATCH zcx_loan_error.
      " sesuai harapan
  ENDTRY.
ENDMETHOD.
```
::end

::quiz Apa kegunaan cl_osql_test_environment?
- Mengisi data dummy di PRD
+ Mengganti tabel DB dengan tiruan selama test
- Mengukur performa SQL
> Mirip database in-memory untuk test, tanpa menyentuh data asli.
::end
