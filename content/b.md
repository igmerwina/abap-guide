@@ hana | HANA dan data | Konsep HANA dan code pushdown | 12 | Konsep
## Kenapa HANA cepat

- **In-memory**: data utama ada di RAM. Disk dipakai untuk persistensi dan log.
- **Column store**: data disimpan per kolom, bukan per baris. Menjumlahkan satu kolom dari 100 juta baris hanya membaca kolom itu.
- **Kompresi**: kolom yang nilainya berulang (company code, currency) jadi sangat kecil.
- **Paralel**: agregasi dipecah ke banyak core.

Kelemahannya: `SELECT *` mahal karena harus merangkai ulang semua kolom, dan update satu per satu lebih mahal daripada batch.

## Code pushdown

Aturan lama: "ambil data ke application server, hitung di ABAP". Aturan HANA: **hitung di database, kirim hasilnya saja**.

```abap
" Lama: tarik 5 juta baris, jumlahkan di ABAP
SELECT * FROM zloan_itm INTO TABLE @DATA(lt_all).
LOOP AT lt_all INTO DATA(ls). lv_total += ls-interest. ENDLOOP.

" HANA: satu baris yang pindah lewat jaringan
SELECT SUM( interest ) FROM zloan_itm INTO @DATA(lv_total2).
```

Urutan pilihan:

1. **ABAP SQL** biasa.
2. **CDS view** kalau logikanya dipakai ulang atau untuk OData.
3. **AMDP** (SQLScript) hanya kalau dua di atas tidak cukup.

::java
Sama seperti menghindari `findAll().stream().mapToLong()`. Bedanya, di ABAP pushdown adalah gaya default yang diharapkan, bukan optimasi belakangan.
::end

## Perubahan model data di S/4HANA

S/4HANA menghapus banyak tabel agregat karena HANA bisa menjumlahkan langsung.

| ECC | S/4HANA |
|---|---|
| BSEG, FAGLFLEXA, COEP, ANEP, ... | Satu tabel **ACDOCA** (Universal Journal) |
| GLT0, FAGLFLEXT (total) | Dihitung saat dibaca, tersedia sebagai view kompatibilitas |
| MKPF + MSEG | **MATDOC** |
| KNA1, LFA1 dipelihara terpisah | **Business Partner** sebagai pintu masuk |
| BSIS, BSAS, BSID, BSAD, BSIK, BSAK | View di atas BSEG |

Kode lama yang SELECT ke `BSIS` masih jalan karena ada view kompatibilitas. Kode yang **menulis** ke tabel itu tidak.

## HANA tidak menjamin urutan

Di database lama, `SELECT` tanpa ORDER BY sering kebetulan urut primary key. Di HANA tidak. `READ TABLE ... BINARY SEARCH` setelah SELECT tanpa SORT akan menghasilkan data salah secara acak. Ini temuan wajib saat migrasi ke S/4HANA.

::lat Temukan masalah HANA
```abap
SELECT * FROM zloan_hdr INTO TABLE @DATA(lt).
READ TABLE lt INTO DATA(ls) WITH KEY loan_id = '0000000005' BINARY SEARCH.
```
Sebutkan dua masalah.
::jawab
(1) `SELECT *` tanpa WHERE: ambil semua kolom dan baris. (2) BINARY SEARCH tanpa urutan terjamin. Perbaikan: `SELECT SINGLE loan_id, status FROM zloan_hdr WHERE loan_id = '0000000005' INTO @DATA(ls)`.
::end

::quiz Kenapa SELECT * lebih merugikan di HANA?
- HANA tidak mendukung *
+ Data per kolom harus dirangkai ulang jadi baris
- Karena RAM terbatas
> Column store paling cepat kalau hanya beberapa kolom yang dibaca.
::end

::quiz Tabel utama jurnal akuntansi di S/4HANA adalah...
- GLT0
- BSIS
+ ACDOCA
> Universal Journal menyatukan FI, CO, asset, dan material ledger dalam satu tabel baris.
::end

@@ cds | HANA dan data | CDS view entity | 18 | Modern
**CDS (Core Data Services)** adalah view yang jauh lebih pintar dari SQL view biasa. Di ABAP modern, CDS adalah lapisan model data untuk semuanya: report, OData, RAP, otorisasi.

```abap
@AccessControl.authorizationCheck: #CHECK
@EndUserText.label: 'Pinjaman'
define view entity ZI_Loan
  as select from zloan_hdr as Loan
  association [0..*] to ZI_LoanItem as _Item
    on $projection.LoanId = _Item.LoanId
{
  key Loan.loan_id        as LoanId,
      Loan.customer_name  as CustomerName,
      Loan.status         as Status,

      case Loan.status
        when 'A' then 'Aktif'
        when 'C' then 'Lunas'
        else 'Proses'
      end                 as StatusText,

      @Semantics.amount.currencyCode: 'Currency'
      Loan.principal      as Principal,
      Loan.currency       as Currency,
      Loan.start_date     as StartDate,

      dats_days_between( Loan.start_date, $session.system_date ) as AgeInDays,

      _Item
}
```

Dipakai seperti tabel:

```abap
SELECT FROM ZI_Loan
  FIELDS LoanId, CustomerName, StatusText
  WHERE AgeInDays > 30
  INTO TABLE @DATA(lt_old).
```

::java
CDS view ≈ `@Entity` + `@Formula` + relasi lazy + aturan `@PreAuthorize` per baris, dalam satu file deklaratif. Semua diterjemahkan jadi SQL di HANA.
::end

## Association = relasi lazy

`association` tidak langsung JOIN. JOIN baru dibuat kalau ada yang mengakses field-nya:

```abap
" Tidak ada JOIN
SELECT LoanId FROM ZI_Loan INTO TABLE @DATA(a).

" JOIN otomatis karena _Item dipakai (path expression)
SELECT LoanId, \_Item-DueDate AS due_date FROM ZI_Loan INTO TABLE @DATA(b).
```

Di dalam CDS lain penulisannya `_Item.DueDate`.

## Agregasi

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

## Lapisan VDM

SAP menyusun CDS bertingkat. Ikuti polanya:

| Awalan | Lapisan | Padanan |
|---|---|---|
| `ZI_` | Interface / basic view | Domain model |
| `ZR_` | Root view untuk RAP | Aggregate root |
| `ZC_` | Consumption / projection | DTO response |

View standar SAP juga begitu: `I_JournalEntry`, `I_GLAccount`, `I_Supplier`, `I_CompanyCode`. **Cari dulu view I_ dari SAP sebelum SELECT ke tabel aslinya.**

::warn
Tutorial lama memakai `define view` dengan `@AbapCatalog.sqlViewName`. Itu generasi lama. Untuk objek baru, pakai `define view entity`.
::end

::lat View tunggakan
Buat CDS yang menampilkan angsuran belum dibayar dan sudah lewat jatuh tempo, lengkap dengan jumlah hari telat.
::jawab
```abap
@AccessControl.authorizationCheck: #NOT_REQUIRED
@EndUserText.label: 'Angsuran menunggak'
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

::quiz Association di CDS kapan menjadi JOIN?
- Selalu, saat view diaktifkan
+ Saat field dari association itu dipakai
- Tidak pernah
> Itu keuntungan utama dibanding menulis JOIN langsung: yang tidak dipakai tidak dibayar.
::end

@@ cds2 | HANA dan data | CDS lanjutan: parameter, annotation, otorisasi | 16 | Modern
## Parameter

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

## Annotation UI

CDS bisa membawa metadata tampilan. Fiori Elements membacanya dan membuat layar tanpa JavaScript. Taruh di **metadata extension** supaya view tetap bersih:

```abap
@Metadata.layer: #CORE
annotate entity ZC_Loan with
{
  @UI.lineItem:       [{ position: 10 }]
  @UI.selectionField: [{ position: 10 }]
  @UI.identification: [{ position: 10 }]
  LoanId;

  @UI.lineItem: [{ position: 20, label: 'Nasabah' }]
  @Search.defaultSearchElement: true
  CustomerName;
}
```

## Annotation penting lain

| Annotation | Fungsi |
|---|---|
| `@Semantics.amount.currencyCode` | Pasangkan nilai dengan mata uang |
| `@ObjectModel.text.element` | Kolom teks untuk kode |
| `@Consumption.valueHelpDefinition` | Dropdown / search help |
| `@Analytics.query: true` | Query analitik |
| `@Metadata.allowExtensions: true` | Boleh diberi metadata extension |

## Access control: row-level security

```abap
@EndUserText.label: 'Otorisasi pinjaman'
@MappingRole: true
define role ZI_LOAN {
  grant select on ZI_LoanWithCompany
    where ( CompanyCode ) =
      aspect pfcg_auth( F_BKPF_BUK, BUKRS, ACTVT = '03' );
}
```

Setiap `SELECT` ke view ini otomatis difilter sesuai role user. Tidak perlu `IF` di kode. Penyebab umum "datanya ada di SE16N tapi kosong di Fiori" adalah access control.

## Table function dan extend

- **Table function**: CDS yang isinya dihitung oleh AMDP (bab berikutnya).
- **Extend view entity**: menambah field Z ke CDS standar tanpa modifikasi:

```abap
extend view entity I_SomeStandardView with {
  ZZCustomField
}
```

Hanya berlaku kalau view standar mengizinkan ekstensi.

## Custom entity

Kalau datanya bukan dari database (misalnya hasil panggil REST), buat **custom entity** dan implementasikan `if_rap_query_provider` di class ABAP. Konsumen melihatnya seperti entity biasa.

::lat Cari penyebab
User A melihat 100 pinjaman di Fiori, user B melihat 0. Di `SE16N` keduanya melihat data yang sama. Cek apa?
::jawab
Cek object **access control (DCL)** untuk CDS itu, lalu nilai otorisasi user B (`SU53` atau `PFCG`). SE16N membaca tabel langsung dan tidak lewat DCL, makanya hasilnya beda.
::end

::quiz Annotation UI sebaiknya ditaruh di mana?
- Di tabel database
+ Di metadata extension terpisah
- Di class ABAP
> Memisahkan tampilan dari model data, mirip memisahkan DTO dari entity.
::end

@@ amdp | HANA dan data | AMDP dan SQLScript | 14 | Modern
**AMDP (ABAP Managed Database Procedure)** adalah stored procedure HANA yang ditulis di dalam method class ABAP. Dipakai kalau ABAP SQL dan CDS tidak cukup: logika bertahap, fungsi khusus HANA, perhitungan berat.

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

Perhatikan di dalam method itu **bukan ABAP**:

- Statement diakhiri titik koma.
- Variabel dibaca dengan `:nama`.
- Filter client **tidak otomatis**. Wajib ditulis sendiri.
- Semua tabel yang dipakai didaftarkan di `USING`.
- Parameter harus pass by value: `VALUE(...)`.

::java
AMDP ≈ native query atau stored procedure, tapi ikut di-transport bersama class, jadi tidak ada drift antara kode dan DB.
::end

## Kapan tidak perlu AMDP

Window function seperti `RANK( ) OVER`, CTE (`WITH`), dan banyak fungsi agregat sekarang sudah ada di ABAP SQL. Coba dulu di sana. AMDP sulit di-unit test dan mengikat ke HANA.

```abap
SELECT FROM zloan_hdr
  FIELDS loan_id, principal,
         RANK( ) OVER( ORDER BY principal DESCENDING ) AS rnk
  INTO TABLE @DATA(lt_rank).
```

::warn
Hindari CURSOR dan loop per baris di SQLScript. Itu membatalkan keuntungan paralel HANA. Tulis sebagai rangkaian SELECT (deklaratif).
::end

::lat Pilih alat
Untuk tiap kebutuhan, pilih ABAP SQL, CDS, atau AMDP: (1) total bunga per cabang untuk OData, (2) cek apakah ID ada, (3) alokasi FIFO pembayaran ke ratusan ribu tagihan dengan langkah bertahap.
::jawab
(1) CDS. (2) ABAP SQL. (3) AMDP layak dipertimbangkan, tapi coba dulu window function `SUM( ) OVER( ... ROWS BETWEEN ...)` di ABAP SQL/CDS untuk running total.
::end

::quiz Apa yang harus kamu tulis sendiri di AMDP, padahal otomatis di ABAP SQL?
- GROUP BY
+ Filter client
- Nama kolom
> Lupa filter client berarti mencampur data antar client.
::end

@@ perf | HANA dan data | Performance tuning | 14 | Keduanya
## Lima aturan emas SQL

1. **Kecilkan jumlah baris**: WHERE yang tepat.
2. **Kecilkan jumlah kolom**: jangan `SELECT *`.
3. **Kecilkan jumlah panggilan**: tidak ada SELECT di LOOP.
4. **Cari lewat index** untuk pengambilan sedikit baris.
5. **Jangan bebani DB dengan hal sia-sia**: buffer tabel konfigurasi kecil.

Di HANA, aturan 2 dan 3 naik jadi yang paling penting.

## Alat ukur

| Alat | Pertanyaan yang dijawab |
|---|---|
| `SAT` atau ABAP Profiling di ADT | Waktu habis di ABAP atau DB? |
| `ST05` | SQL mana yang lambat atau berulang? |
| `SQLM` + `SWLT` | SQL terberat di PRD selama berminggu-minggu |
| `ST12` | Gabungan trace ABAP + SQL |
| PlanViz (HANA) | Execution plan detail |
| ATC / Code Inspector | Pola buruk dari analisis statis |

## Cara kerja yang disarankan

1. Jalankan `SAT`. Lihat pembagian ABAP vs Database.
2. Kalau DB dominan: `ST05` → "Identical Selects" dan "Summarize".
3. Kalau ABAP dominan: cari nested LOOP dengan standard table, dan konversi berulang.
4. Perbaiki **satu** hal, ukur ulang.

## Memproses data besar

```abap
" Baca bertahap supaya memori aman
SELECT FROM zloan_itm
  FIELDS loan_id, installment_no, interest
  WHERE paid = ''
  ORDER BY PRIMARY KEY
  INTO TABLE @DATA(lt_chunk)
  PACKAGE SIZE 10000.

  " proses lt_chunk di sini. JANGAN COMMIT WORK di dalam loop ini

ENDSELECT.
```

`COMMIT WORK` di dalam `SELECT ... ENDSELECT` menutup cursor DB dan membuat dump. Kalau butuh commit per paket, baca key-nya dulu atau pakai `OPEN CURSOR WITH HOLD`.

## Paralel

- aRFC dengan `STARTING NEW TASK` dan batas task.
- Framework SPTA atau `CL_ABAP_PARALLEL`.
- Pecah jadi beberapa job berdasarkan rentang key.

::java
Tidak ada `@Async` + thread pool di dalam satu sesi. Paralel di ABAP berarti **sesi lain di work process lain**: tidak berbagi memori, masing-masing punya LUW sendiri.
::end

::lat Diagnosa
Program closing jalan 4 jam. SAT: ABAP 92%, DB 8%. Ada `LOOP AT lt_a. LOOP AT lt_b WHERE key = lt_a-key.` dengan 80.000 dan 400.000 baris, keduanya STANDARD. Solusi?
::jawab
Itu sampai 32 miliar perbandingan. Ubah `lt_b` jadi SORTED TABLE dengan non-unique key, atau tambah secondary sorted key. Loop dalam jadi pencarian biner, biasanya turun dari jam ke detik atau menit. Pertimbangkan juga memindahkan join ke SQL.
::end

::quiz ST05 menunjukkan SELECT yang sama persis 5.000 kali. Solusi pertama?
- Tambah index
+ Simpan hasilnya di hashed table atau gabungkan jadi satu query
- Tambah RAM HANA
> Identical select adalah masalah jumlah panggilan, bukan masalah kecepatan satu query.
::end
