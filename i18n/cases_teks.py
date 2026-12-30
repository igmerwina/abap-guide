# Teks soal versi Inggris: id -> (judul, cerita, [petunjuk], [pesan aturan])
TEKS = {
'alpha': ("GL account lost its leading zeros",
"""The treasury team sends a CSV containing account `113100`. Every SELECT on the journal table returns nothing, even though the data exists. The cause: the database stores accounts with 10 digits.

**Task:** complete `normalisasi`. Numeric accounts are padded with leading zeros to 10 digits. Surrounding spaces are removed. Accounts with letters such as `BANK01` are left alone, and empty input stays empty.""",
["Remove the spaces first with `condense( )`.", "`|{ lv ALPHA = IN }|` needs a fixed-length variable. Copy it into `TYPE c LENGTH 10` first."], []),
'rupiah': ("Upload fails because of the format 1.500.000,00",
"""The upload program dumps with `CONVT_NO_NUMBER` every time a user saves Excel in Indonesian number format. Finance wants one broken line not to stop the whole file.

**Task:** complete `parse`. Turn Indonesian-format text (dot for thousands, comma for decimals) into a number. If the text is not a number, set `ev_ok` to `abap_false` and do not dump.""",
["Remove all dots first, then turn the comma into a dot. `REPLACE ALL OCCURRENCES OF`.", "Wrap the assignment in `TRY ... CATCH cx_sy_conversion_no_number`. Careful, empty text must be rejected too."], []),
'cicilan': ("Instalment total is off by one rupiah",
"""Rp10,000,000 divided over 3 months gives 3,333,333 per month. Three instalments total 9,999,999 and the payoff journal is always 1 rupiah off.

**Task:** complete `jadwal`. Instalments are rounded down to whole rupiah, and **the last instalment absorbs the remainder** so the total equals the principal exactly.""",
["Use the `DIV` operator to round down.", "Last instalment = principal minus the normal instalment times (tenor - 1)."], []),
'salinan': ("Discount calculated but never saved",
"""A promo code cuts interest by 10% for loans with status `A`. In the debugger the value changes, but the final result is the same as before.

**Task:** find and fix the bug in `potong_bunga`. Loans with a status other than `A` must not change.""",
["`INTO` creates a copy of the row.", "Replace it with `ASSIGNING FIELD-SYMBOL(<ls>)`."], []),
'cabang': ("Unpaid interest report per branch",
"""The area manager wants the total **unpaid** interest per branch, for loans with status `A` only, sorted by branch code.

Tables: `ZLOAN_HDR` (loan_id, status, branch, ...) and `ZLOAN_ITM` (loan_id, installment_no, interest, paid, ...). The field `paid` contains `X` when paid.

**Task:** fill `rekap` with **one** SELECT. Do not calculate in a LOOP.""",
["`INNER JOIN` on loan_id, then `GROUP BY h~branch`.", "Use `SUM( i~interest ) AS bunga` and `INTO CORRESPONDING FIELDS OF TABLE @rt_rekap`."],
["Do not use LOOP. Let the database do the summing."]),
'rute': ("Route search is empty although data exists",
"""The office travel app calls this method as the user types the departure city. The user types `Jakarta` and gets nothing. Yet `SPFLI` has three routes from Jakarta, stored in capitals: `JAKARTA`.

**Task:** fix `dari`. Upper case, lower case and surrounding spaces in the input must not matter. Sort the result by departure time (`DEPTIME`).""",
["Convert the input first: `to_upper( condense( iv_kota ) )`.", "Add `ORDER BY deptime` before `INTO`."], []),
'driver': ("A night job suddenly reads the whole table",
"""A job that normally takes 2 minutes ran for 3 hours on a public holiday. There were no new loans that day, so the driver table for `FOR ALL ENTRIES` was empty.

**Task:** fix `ambil_item` so that an empty driver table produces an empty table.""",
["If the driver is empty, the WHERE condition is ignored and every row is read.", "Add `IF it_loan IS INITIAL. RETURN. ENDIF.`"], []),
'okupansi': ("Flights that are almost full",
"""The revenue team uses this report to raise the price of nearly full flights. The report looks odd: flights with a full business class never appear.

It turns out occupancy is calculated from economy class only. `SFLIGHT` has three column pairs: `SEATSMAX`/`SEATSOCC` (economy), `_B` (business) and `_F` (first).

**Task:** fix `hampir_penuh`. Calculate the percentage over **all classes**: total occupied seats × 100 / total seats, rounded to an integer. Take flights from `iv_tanggal` onwards. Sort by highest percentage, then earliest date.""",
["Add up the three occupied columns and the three capacity columns. You can do it in the SELECT (`seatsocc + seatsocc_b + seatsocc_f AS isi`) or in a LOOP.", "A variable of type `i` rounds the division commercially, which is what is asked. Finally: `SORT rt_hasil BY persen DESCENDING fldate ASCENDING`."], []),
'omzet': ("Revenue per airline without mixing currencies",
"""The booking revenue report is used in board meetings. There are three complaints:

1. Cancelled bookings (`CANCELLED = 'X'`) are counted.
2. Airlines without any booking yet, such as Qantas, do not appear at all. The board thinks the data is missing.
3. Airline name and currency are missing, so Rupiah and Euro figures look comparable.

**Task:** fill `rekap` with **one** SELECT from `SCARR` and `SBOOK`. One row per airline, ordered by airline code, with name, currency (`CURRCODE`), total `LOCCURAM` and the number of non-cancelled bookings. Airlines without bookings show a total of 0.""",
["Start from `SCARR` then `LEFT OUTER JOIN sbook`. If you start from SBOOK, airlines without bookings are certainly lost.", "Put the not-cancelled condition in ON, not WHERE: `ON b~carrid = c~carrid AND b~cancelled = @space`. In WHERE, the Qantas row with empty SBOOK columns is thrown away too.", "`SUM( b~loccuram ) AS total, COUNT( b~bookid ) AS jumlah` then `GROUP BY c~carrid, c~carrname, c~currcode`."],
["Do not use LOOP. Let the database do the summing."]),
'nplus': ("SELECT inside a LOOP",
"""ST05 shows thousands of identical SELECTs from one report. This is the same N+1 as in JPA.

**Task:** rewrite `sisa_pokok` so that no SELECT is inside a LOOP. The result must stay the same: unpaid remaining principal per active loan, ordered by loan_id. Active loans with all instalments paid still appear with value 0.""",
["Fetch the total per loan_id just once with `GROUP BY` and keep it in an internal table.", "Paid-off loans do not appear in the GROUP BY result. Read with `READ TABLE` and treat it as 0 if not found. `LEFT OUTER JOIN` also works, but be careful where you put the `paid` condition."],
["There is still a SELECT inside a LOOP."]),
'umur': ("Arrears ageing for the collectability report",
"""The collection team wants arrears grouped by age: `1-30`, `31-60` and `>60` days from the reference date. Items due today or later are not counted.

**Task:** complete `kelompok`. The result is always three rows in the order above, even when the amount is 0.""",
["In ABAP you get a date difference by subtracting: `iv_acuan - ls-jatuh`.", "Prepare three rows first with `VALUE #( )`, then add values in the LOOP. `COND` is good for choosing the label."], []),
'alokasi': ("Allocate a payment to the oldest instalments",
"""A customer pays Rp2,500,000 at once. The money must cover the oldest instalment first, then the next. An instalment may be partly paid.

**Task:** complete `alokasi`. Fill the field `bayar` on each instalment, and return the excess money in `ev_lebih`. The input is **not necessarily sorted** by due date.""",
["`SORT ct_angsur BY jatuh.` at the start.", "For each row: paid = the smaller of the remaining money and the bill. There is a built-in `nmin( val1 = ... val2 = ... )`, or use a plain IF."], []),
'balance': ("Which journal does not balance?",
"""One file contains many journals. Debit is positive, credit negative. Before posting, send back the list of `ext_id`s whose total is not zero so the sender can fix them.

**Task:** complete `tidak_balance`. The result is comma-separated text ordered by ext_id, for example `TX002,TX005`. Empty if everything balances.""",
["`LOOP AT ... GROUP BY ( ext_id = ... )` then `LOOP AT GROUP`. Or `COLLECT` into a totals table.", "Join a `string_table` with `concat_lines_of( table = ... sep = `,` )`."], []),
'status': ("Double approval and skipped status",
"""An audit found loans that were paid off without ever being approved, and loans approved twice.

Rule: `P` (in process) may only go to `A` (active). `A` may only go to `C` (paid off). Anything else is rejected.

**Task:** complete `ubah` in class `lcl_loan`. Raise `lcx_loan` with the text `P to C rejected` (old status to new status), and the status must not change when rejected.""",
["Join the old and new status into one text, then check it with CASE.", "`RAISE EXCEPTION TYPE lcx_loan EXPORTING iv_teks = |...|.`"], []),
'csv': ("Read a journal file from an AL11 folder",
"""The file `/interface/in/jurnal.csv` is already on the playground server (see the AL11 files tab). The first line is a header. Some lines contain broken values.

**Task:** complete `baca`. Return the valid lines in `et_baris` with 10-digit accounts, and the file line numbers of broken lines in `et_salah`. The program must not dump. If the file does not exist, both tables are empty.""",
["Pattern: `OPEN DATASET ... FOR INPUT IN TEXT MODE ENCODING UTF-8`, check `sy-subrc`, then `DO` + `READ DATASET` + `EXIT`.", "`SPLIT lv_baris AT ';' INTO TABLE lt_kolom`. Convert values inside TRY, and keep the line number from `sy-index` in a variable before any other statement."], []),
'tulis': ("Send a file to the bank with control lines",
"""The bank rejects files without control lines. The requested format:

```text
H|20261219
D|0000000001|2000000
D|0000000004|4000000
T|2|6000000
```

`H` holds the date, `D` one line per payment, `T` the number of D lines and the total amount.

**Task:** complete `tulis`. Running it twice must overwrite the file, not append.""",
["`FOR OUTPUT` overwrites, `FOR APPENDING` appends.", "`TRANSFER |...| TO iv_path.` Inside a string template, a pipe character is written `\\|`."], []),
'return': ('"Error in document" alone does not help',
"""Users only see the generic message `RW 609` and always call IT. The real cause is in the next RETURN rows.

**Task:** complete `ringkas`. Join all messages of type `E` and `A` as `ID NUMBER: text`, separated by `; `. Skip RW 609. Empty if there is no error.""",
["`LOOP AT it_return INTO ... WHERE type = 'E' OR type = 'A'`.", "`id` and `message` have fixed-length types. Inside a string template trailing spaces are dropped automatically."], []),
'posting': ("Post a loan disbursement through a BAPI",
"""When a loan is disbursed, the system creates a journal: debit Receivables `113100` for the principal, credit Bank `111200` for the principal minus the admin fee, credit Admin income `410500` for the admin fee.

The playground provides mock `BAPI_ACC_DOCUMENT_POST` and `BAPI_TRANSACTION_COMMIT`. Saved journals appear in table `ZMOCK_JOURNAL` (Tables tab).

**Task:** complete `cairkan`. Company code `1000`, type `SA`, currency `IDR`, reference = loan ID. Return the 10-digit document number, or empty on failure.""",
["Remember three things: leading zeros on accounts, credits are negative, and COMMIT.", "The document number is the first 10 characters of `obj_key`: `lv_key(10)`. If RETURN contains type E, call `BAPI_TRANSACTION_ROLLBACK`."], []),
'dobel': ("A Spring Boot retry creates a duplicate journal",
"""A microservice timed out after 30 seconds and sent the request again. The first posting had actually succeeded, so there are two journals.

`lcl_fi=>posting` is provided: it posts and returns the document number, or empty on failure, **without commit**. Log table: `ZFI_POST_LOG` (external_id, status, belnr, ...).

**Task:** complete `proses`.
- An external ID that already succeeded (status `S`) returns the old number without posting again.
- Success is logged with status `S` and the document number. Failure is logged with status `E`.
- An external ID that failed before may be retried.""",
["Start with `SELECT SINGLE ... FROM zfi_post_log WHERE external_id = ... AND status = 'S'`.", "Use `MODIFY zfi_post_log` (upsert), because the error row from the first attempt already exists.", "Order on failure: rollback first, then write log E, then commit."], []),
'rekon': ("Reconcile log and journals",
"""Every morning Finance asks: \"does everything recorded as successful really have a journal?\"

**Task:** complete `selisih`. Return the findings as text, ordered:
- `MISSING <external_id>`: log status `S` but the document is not in `ZMOCK_JOURNAL`.
- `ORPHAN <belnr>`: the document is in the journal but not in the log with status `S`.

All MISSING first (by external_id), then ORPHAN (by belnr). One document has several lines, so it must not appear more than once.""",
["Get the list of unique numbers: `SELECT DISTINCT belnr FROM zmock_journal`.", "Keep both lists in internal tables, then check with `line_exists( )`."], []),
'import': ("Mini project: import journals from file to posting",
"""Put it all together. The file `/interface/in/jurnal.csv` contains four journals: two correct, one unbalanced, one with a broken amount.

**Task:** complete `jalankan`. One failed journal must not stop the others. Return one row per `ext_id` in file order:
- `TX001 S` if posted (and saved in the database).
- `TX003 E` if failed.

The cost center from column 4 must be passed on, otherwise TX002 is rejected because it is an expense account.""",
["Split into small methods: read the file, group by ext_id, post one journal.", "If a single line is broken, the whole ext_id is E. Do not post the rest.", "COMMIT per successful journal, ROLLBACK per failed one."], []),
'rata': ("Refactor: flatten nested IFs",
"""This code is **already correct**, but the reviewer rejects it because of three levels of IF. This is a clean code exercise: the result must stay the same, only the shape improves.

Business rule: a penalty of 2% of the amount if the loan is active and 1 to 30 days late, 5% if more than 30 days. Otherwise zero.

**Task:** rewrite `hitung_denda` without an IF inside an IF.""",
["Invert the condition: if not active or not late, `RETURN` right away.", "`COND #( )` suits the choice between 2% and 5%."],
["There is still an IF inside an IF."]),
'ajaib': ("Refactor: remove magic numbers and obsolete syntax",
"""Legacy code from 2005. The result is correct, but nobody dares change it because it is unclear what `'A'`, `7` and `150000` mean.

Their real meaning: active status, reminder days before the due date, and the minimum bill amount.

**Task:** rewrite `perlu_diingatkan`.
- Each of those values may appear only in a `CONSTANTS` declaration.
- No `MOVE`, `COMPUTE`, `ADD`, `SUBTRACT`, `EQ`, `GE`, `LE`.""",
["`CONSTANTS status_aktif TYPE c LENGTH 1 VALUE 'A'.` and so on.", "The three conditions can be combined in one `xsdbool( ... AND ... AND ... )`."],
["There is still obsolete syntax.", "There are still magic values outside the constant declarations.", "There are no named constants yet."]),
'raksasa': ("Refactor: split a giant method",
"""One method validates, totals, determines the status and builds the text. Errors are reported through an `rc` number whose meaning only the author knows.

**Task:** split `ringkas` without changing its results.
- The name, parameters and result content of `ringkas` stay the same.
- At least 3 new helper methods, and no method longer than 15 lines.
- Validation failures use an exception class, not `rc`. `ringkas` catches it and returns the error text.""",
["Start with the easiest to separate: `total`, `validasi`, `label_status`.", "Create `lcx_invalid` with an attribute `teks`. `validasi` uses `RAISING lcx_invalid`.", "After splitting, `ringkas` is just: TRY, call validation, build the text, CATCH, return the error text."],
["It still uses the rc code.", "There is no custom exception class yet.", "Fewer than three helper methods.", "There is still a method longer than 15 lines."]),
}
