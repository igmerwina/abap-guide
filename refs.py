# Bacaan lanjutan per bab. Semua tautan publik dan dicek bisa dibuka (21 dan 22 Desember 2026).
# Format: id bab -> daftar (judul sumber, url, alasan membaca dalam satu kalimat).

KD = 'https://help.sap.com/docs/abap-cloud/abap-keywords-standard-abap/'
CS = 'https://github.com/SAP-samples/abap-cheat-sheets/blob/main/'
CA = 'https://github.com/SAP/styleguides/blob/main/clean-abap/CleanABAP.md'
RC = CS + '22_Released_ABAP_Classes.md'

def kd(slug, judul, ket): return (f'ABAP Keyword Documentation: {judul}', KD + slug, ket)
def cs(file, judul, ket, anchor=''): return (f'ABAP cheat sheet: {judul}', CS + file + anchor, ket)
def ca(anchor, judul, ket): return (f'Clean ABAP: {judul}', CA + anchor, ket)

JOURNAL_API = ('SAP Community: User Guide for Journal Entry Post API', 'https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-sap/user-guide-for-journal-entry-post-api-on-s-4-hana-cloud/ba-p/13424193', 'Panduan SAP untuk API SOAP posting jurnal, termasuk cara mengujinya.')
FLIGHT = ('GitHub SAP-samples: ABAP Flight Reference Scenario', 'https://github.com/SAP-samples/abap-platform-refscen-flight', 'Contoh RAP lengkap dari SAP dengan data flight yang sama seperti di playground.')
CORE = ('SAP Learning: Acquiring Core ABAP Skills', 'https://learning.sap.com/learning-journey/acquire-core-abap-skills', 'Kursus gratis SAP untuk dasar ABAP modern sampai RAP.')
CHEAT = ('GitHub SAP-samples: ABAP cheat sheets', 'https://github.com/SAP-samples/abap-cheat-sheets', 'Kumpulan ringkasan sintaks dari SAP, lengkap dengan contoh yang bisa dijalankan.')

REFS = {
 'peta': [CORE, kd('abap-glossary', 'ABAP Glossary', 'Kamus resmi istilah ABAP dan SAP.'), CHEAT],
 'setup': [
  ('SAP Tutorial: Install Eclipse dan ABAP Development Tools', 'https://developers.sap.com/tutorials/abap-install-adt.html', 'Langkah resmi memasang ADT di Eclipse.'),
  ('SAP Tutorial: Create an SAP BTP ABAP Environment Trial User', 'https://developers.sap.com/tutorials/abap-environment-trial-onboarding.html', 'Cara mendapatkan sistem ABAP trial gratis.'),
  CORE],
 'transport': [
  ('SAP Help: Change and Transport System, Overview', 'https://help.sap.com/saphelp_snc700_ehp04/helpdata/en/3b/dfba3692dc635ce10000009b38f839/content.htm', 'Konsep dasar CTS: landscape, client, dan strategi transport.'),
  ('SAP Support: Change and Transport System', 'https://support.sap.com/en/tools/software-logistics-tools/change-and-transport-system.html', 'Halaman induk SAP untuk semua alat transport.'),
  cs('22_Released_ABAP_Classes.md', 'membuat dan me-release transport lewat kode', 'Contoh API transport di ABAP Cloud.', '#programmatically-creating-and-releasing-transport-requests')],
 'dasar': [
  cs('16_Data_Types_and_Objects.md', 'Data Types and Data Objects', 'Tipe data, DATA, TYPES, dan konstanta.'),
  cs('13_Program_Flow_Logic.md', 'Program Flow Logic', 'IF, CASE, LOOP, DO, dan WHILE.'),
  kd('abap-program-flow-logic', 'Program Flow Logic', 'Rujukan resmi struktur kontrol.')],
 'ddic': [
  cs('26_ABAP_Dictionary.md', 'ABAP Dictionary', 'Tabel, data element, domain, dan structure.'),
  kd('abap-dictionary-ddic', 'ABAP Dictionary (DDIC)', 'Rujukan resmi semua objek DDIC.')],
 'itab': [
  cs('01_Internal_Tables.md', 'Internal Tables', 'Jenis tabel, key, READ, LOOP, dan ekspresi tabel.'),
  cs('11_Internal_Tables_Grouping.md', 'Grouping Internal Tables', 'LOOP AT GROUP, padanan groupingBy di Java.'),
  kd('internal-tables-itab', 'Internal Tables (itab)', 'Rujukan resmi statement dan fungsi tabel.')],
 'modern': [
  cs('05_Constructor_Expressions.md', 'Constructor Expressions', 'VALUE, NEW, CORRESPONDING, REDUCE, COND, dan SWITCH.'),
  kd('abap-creating-objects-and-values', 'Creating Objects and Values', 'Rujukan resmi constructor expression.'),
  ca('#language', 'Language', 'Kapan memakai gaya fungsional dan kapan tidak.')],
 'sql': [
  cs('03_ABAP_SQL.md', 'ABAP SQL', 'SELECT, JOIN, agregasi, dan subquery dengan contoh.'),
  cs('31_WHERE_Conditions.md', 'WHERE Conditions', 'Semua bentuk kondisi WHERE.'),
  kd('abap-database-access', 'Database Access', 'Rujukan resmi akses database.')],
 'oop': [
  cs('04_ABAP_Object_Orientation.md', 'ABAP Object Orientation', 'Class, interface, inheritance, dan event.'),
  cs('34_OO_Design_Patterns.md', 'OO Design Patterns', 'Factory, singleton, dan pola lain di ABAP.'),
  ('GitHub SAP-samples: ABAP OO basics', 'https://github.com/SAP-samples/abap-oo-basics', 'Kode contoh untuk seri video SAP tentang dasar OOP ABAP.'),
  kd('abap-abap-objects', 'ABAP Objects', 'Rujukan resmi bahasa OOP ABAP.')],
 'exception': [
  cs('27_Exceptions.md', 'Exceptions and Runtime Errors', 'Class exception, TRY CATCH, dan RAISE.'),
  ca('#error-handling', 'Error Handling', 'Aturan memakai exception dan message.')],
 'modular': [
  cs('17_SAP_LUW.md', 'SAP LUW', 'COMMIT WORK, update task, dan transaksi di ABAP.'),
  kd('abap-calling-and-exiting-program-units', 'Calling and Exiting Program Units', 'CALL FUNCTION, CALL METHOD, dan SUBMIT.')],
 'classic': [
  cs('20_Selection_Screens_Lists.md', 'Selection Screens and Classic Lists', 'PARAMETERS, SELECT-OPTIONS, dan event report.'),
  cs('18_Dynpro.md', 'Dynpro', 'Layar klasik, PBO, dan PAI.'),
  kd('abap-sap-gui-user-dialogs', 'SAP GUI User Dialogs', 'Rujukan resmi semua dialog SAP GUI.')],
 'debug': [
  cs('22_Released_ABAP_Classes.md', 'Call Stack', 'Membaca call stack dari kode.', '#call-stack'),
  cs('33_ABAP_Release_News.md', 'ABAP Release News', 'Fitur per rilis, berguna saat kode jalan di satu sistem tapi gagal di sistem lain.'),
  kd('abap-programming-guidelines', 'ABAP Programming Guidelines', 'Aturan resmi SAP untuk kode yang mudah dianalisis.')],
 'cc': [
  ('GitHub SAP: Clean ABAP style guide', CA, 'Panduan lengkap yang menjadi dasar modul ini.'),
  ('GitHub SAP: Clean ABAP cheat sheet', 'https://github.com/SAP/styleguides/blob/main/clean-abap/cheat-sheet/CheatSheet.md', 'Ringkasan satu halaman.'),
  ca('#how-to', 'How to', 'Cara memulai dan merapikan kode lama sedikit demi sedikit.')],
 'cc-nama': [ca('#names', 'Names', 'Aturan nama yang deskriptif.'), ca('#constants', 'Constants', 'Konstanta dan ENUM.'), ca('#variables', 'Variables', 'Deklarasi inline dan cakupan variabel.')],
 'cc-method': [ca('#classes', 'Classes', 'Ukuran class, interface, dan konstruktor.'), ca('#methods', 'Methods', 'Parameter, panjang method, dan nilai kembali.')],
 'cc-logika': [ca('#booleans', 'Booleans', 'abap_bool dan xsdbool.'), ca('#conditions', 'Conditions', 'Kondisi positif dan sederhana.'), ca('#ifs', 'Ifs', 'Menghindari IF bersarang.')],
 'cc-tabel': [ca('#tables', 'Tables', 'Jenis tabel, READ, dan LOOP yang bersih.'), ca('#strings', 'Strings', 'Template string dan backtick.'), cs('32_Performance_Notes.md', 'Performance Notes', 'Pola SQL dan tabel yang cepat.')],
 'cc-error': [ca('#error-handling', 'Error Handling', 'Exception versus message.'), ca('#comments', 'Comments', 'Kapan komentar membantu.'), ca('#formatting', 'Formatting', 'Pretty printer dan tata letak.'), ca('#testing', 'Testing', 'Unit test dan test double.')],
 'hana': [
  cs('32_Performance_Notes.md', 'Performance Notes', 'Prinsip code pushdown dan akses database yang efisien.'),
  kd('abap-database-access', 'Database Access', 'ABAP SQL, AMDP, dan Native SQL dalam satu peta.')],
 'cds': [
  cs('15_CDS_View_Entities.md', 'CDS View Entities', 'Sintaks view entity, association, dan ekspresi.'),
  kd('abap-core-data-services-abap-cds', 'ABAP CDS', 'Rujukan resmi CDS.')],
 'cds2': [
  cs('15_CDS_View_Entities.md', 'CDS View Entities', 'Parameter dan annotation dengan contoh.'),
  cs('25_Authorization_Checks.md', 'Authorization Checks', 'Access control (DCL) untuk CDS.'),
  kd('abap-core-data-services-abap-cds', 'ABAP CDS', 'Daftar lengkap annotation dan DCL.')],
 'amdp': [cs('12_AMDP.md', 'AMDP', 'Method AMDP dan SQLScript dengan contoh.'), kd('abap-database-access', 'Database Access', 'Posisi AMDP di antara cara akses database lain.')],
 'perf': [cs('32_Performance_Notes.md', 'Performance Notes', 'Daftar periksa performa SQL dan tabel.'), kd('itab-performance-notes', 'itab Performance Notes', 'Catatan resmi performa internal table.')],
 'clean': [
  cs('19_ABAP_for_Cloud_Development.md', 'ABAP for Cloud Development', 'Apa yang boleh dan tidak di ABAP Cloud.'),
  cs('22_Released_ABAP_Classes.md', 'Released ABAP Classes', 'Pengganti API lama yang sudah dirilis SAP.'),
  ('SAP Learning: Practicing Clean Core Extensibility', 'https://learning.sap.com/learning-journey/practicing-clean-core-extensibility-for-sap-s-4hana-cloud', 'Kursus gratis tentang clean core dan model ekstensi.')],
 'rap1': [
  ('SAP Tutorial Mission: Build an SAP Fiori App Using RAP', 'https://developers.sap.com/mission.sap-fiori-abap-rap100.html', 'Latihan RAP langkah demi langkah dari SAP.'),
  kd('abap-rap-business-objects', 'ABAP RAP Business Objects', 'Rujukan resmi RAP.'), FLIGHT],
 'rap2': [
  cs('36_RAP_Behavior_Definition_Language.md', 'RAP Behavior Definition Language', 'Validation, determination, action, dan draft dalam BDEF.'),
  ('GitHub SAP-samples: RAP openSAP course', 'https://github.com/SAP-samples/abap-platform-rap-opensap', 'Kode latihan kursus RAP dari SAP.'), FLIGHT],
 'eml': [cs('08_EML_ABAP_for_RAP.md', 'EML, ABAP for RAP', 'READ, MODIFY, COMMIT ENTITIES dengan contoh.'), kd('abap-rap-business-objects', 'ABAP RAP Business Objects', 'Rujukan resmi EML.')],
 'odata': [
  ('SAP Tutorial: Generate a RAP Business Service With The Wizard', 'https://developers.sap.com/tutorials/abap-environment-rap-generator.html', 'Membuat service OData dan aplikasi Fiori dengan wizard.'),
  ('SAP Tutorial: Prepare a RAP-based OData service', 'https://developers.sap.com/tutorials/fiori-tools-rap-prepare-service.html', 'Membuat dan mempratinjau service untuk Fiori elements.')],
 'enhance': [cs('35_BAdIs.md', 'BAdIs', 'Mendefinisikan dan mengimplementasi BAdI.'), kd('abap-enhancements', 'Enhancements', 'Rujukan resmi semua teknik enhancement.')],
 'auth': [cs('25_Authorization_Checks.md', 'Authorization Checks', 'AUTHORITY-CHECK dan otorisasi di RAP.'), kd('abap-authorizations', 'Authorizations', 'Rujukan resmi otorisasi.')],
 'test': [
  cs('14_ABAP_Unit_Tests.md', 'ABAP Unit Tests', 'Test class, assertion, dan test double.'),
  ca('#testing', 'Testing', 'Aturan menulis test yang mudah dirawat.'),
  ('GitHub SAP: code pal for ABAP', 'https://github.com/SAP/code-pal-for-abap', 'Pemeriksaan ATC tambahan dari SAP untuk aturan Clean ABAP.')],
 'fi': [
  ('SAP Learning: Explaining the Basic Concepts of Postings and Documents', 'https://learning.sap.com/learning-journeys/outlining-the-record-to-report-process-in-sap-s-4hana/explaining-the-basic-concepts-of-postings-and-documents_af02b1a9-7fdb-4f1a-88c9-f3121d7624f1', 'Dokumen dan posting dari sisi bisnis.'),
  ('SAP Learning: Discussing the Universal Journal', 'https://learning.sap.com/courses/outlining-cost-management-and-profitability-analysis/discussing-the-concept-of-the-universal-journal_f62cf151-5562-44f5-8ff6-df16fb232e94', 'Kenapa ACDOCA menjadi satu sumber data keuangan.')],
 'glbapi': [
  ('SAP Community: Role of BTE RWBAPI01 in BAPI_ACC_DOCUMENT_POST', 'https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-members/role-of-bte-process-rwbapi01-in-bapi-acc-document-post/ba-p/13406863', 'Cara mengisi field yang tidak tersedia di parameter BAPI.'),
  cs('17_SAP_LUW.md', 'SAP LUW', 'Kenapa BAPI butuh BAPI_TRANSACTION_COMMIT.')],
 'glrap': [JOURNAL_API, cs('08_EML_ABAP_for_RAP.md', 'EML, ABAP for RAP', 'Dasar memanggil I_JournalEntryTP lewat EML.')],
 'glrobust': [cs('17_SAP_LUW.md', 'SAP LUW', 'Transaksi dan rollback yang menjadi dasar posting aman.'), cs('22_Released_ABAP_Classes.md', 'Application Log', 'Mencatat hasil posting dengan API resmi.', '#application-log'), JOURNAL_API],
 'al11': [kd('abap-accessing-application-server', 'Accessing the Application Server', 'OPEN DATASET, READ DATASET, dan file di server.'), cs('07_String_Processing.md', 'String Processing', 'SPLIT dan fungsi string untuk membaca baris file.')],
 'file2': [cs('07_String_Processing.md', 'String Processing', 'Memecah dan membersihkan baris CSV.'), cs('22_Released_ABAP_Classes.md', 'Writing Internal Table Content to CSV', 'Membuat CSV dengan API resmi.', '#writing-internal-table-content-to-csv'), kd('abap-accessing-application-server', 'Accessing the Application Server', 'Rujukan resmi file di application server.')],
 'idoc': [
  ('SAP Help: Status Monitor for ALE Messages (BD87)', 'https://help.sap.com/saphelp_em92/helpdata/en/4a/b7c1736dbe6d8be10000000a42189c/content.htm', 'Memantau dan memproses ulang IDoc.'),
  ('Wikipedia: IDoc', 'https://en.wikipedia.org/wiki/IDoc', 'Gambaran umum IDoc dan T-code yang sering dipakai.')],
 'http': [
  kd('abap-internet-communication', 'Internet Communication', 'HTTP client dan server di ABAP.'),
  cs('22_Released_ABAP_Classes.md', 'Calling Services', 'Memanggil HTTP dari ABAP Cloud.', '#calling-services'),
  cs('21_XML_JSON.md', 'XML and JSON', 'Mengubah data ABAP ke JSON dan sebaliknya.'),
  ('SAP Cloud SDK for Java', 'https://sap.github.io/cloud-sdk/docs/java/overview-cloud-sdk-for-java', 'Library resmi untuk memanggil OData SAP dari Java.')],
 'pipo1': [('SAP Help: Operating SAP NetWeaver PI', 'https://help.sap.com/saphelp_nw73/helpdata/en/0e/77d8255ffa49bbb4e4c476c87376db/content.htm', 'Komponen PI dan alat monitoringnya.'), ('SAP Developers: SAP Integration Suite', 'https://developers.sap.com/topics/integration-suite.html', 'Penerus PI/PO yang perlu kamu kenal.')],
 'pipo2': [('SAP Help: Operating SAP NetWeaver PI', 'https://help.sap.com/saphelp_nw73/helpdata/en/0e/77d8255ffa49bbb4e4c476c87376db/content.htm', 'ES Repository, Integration Directory, dan transportnya.')],
 'pipo3': [('SAP Help: Operating SAP NetWeaver PI', 'https://help.sap.com/saphelp_nw73/helpdata/en/0e/77d8255ffa49bbb4e4c476c87376db/content.htm', 'SXMB_MONI, Adapter Engine, dan pemantauan antrean.'), kd('abap-internet-communication', 'Internet Communication', 'Dasar komunikasi yang dipakai proxy.')],
 'cpi': [('SAP Developers: SAP Integration Suite', 'https://developers.sap.com/topics/integration-suite.html', 'Tutorial dan gambaran Integration Suite dari SAP.')],
 'event': [
  ('SAP Tutorial: Create a RAP Business Event', 'https://developers.sap.com/tutorials/abap-environment-create-rap-business-events.html', 'Membuat dan memicu event dari RAP.'),
  ('SAP Learning: Raising and Handling Business Events', 'https://learning.sap.com/courses/building-transactional-apps-with-the-abap-restful-application-programming-model/raising-and-handling-business-events', 'RAISE ENTITY EVENT dan handler lokal.')],
 'job': [cs('22_Released_ABAP_Classes.md', 'Application Jobs', 'Menjadwalkan job dengan API resmi.', '#application-jobs'), cs('22_Released_ABAP_Classes.md', 'Parallel Processing', 'Memproses data secara paralel.', '#parallel-processing'), cs('22_Released_ABAP_Classes.md', 'Running Code in the Background', 'bgPF untuk proses di belakang.', '#running-code-in-the-background')],
 'lock': [cs('22_Released_ABAP_Classes.md', 'Locking', 'Lock object lewat API resmi.', '#locking'), cs('22_Released_ABAP_Classes.md', 'Handling Number Ranges', 'Mengambil nomor dari number range.', '#handling-number-ranges'), cs('22_Released_ABAP_Classes.md', 'Application Log', 'Menulis dan membaca application log.', '#application-log')],
 'tcode': [kd('abap-glossary', 'ABAP Glossary', 'Istilah yang sering muncul di laporan error.'), ('SAP Help: Status Monitor for ALE Messages (BD87)', 'https://help.sap.com/saphelp_em92/helpdata/en/4a/b7c1736dbe6d8be10000000a42189c/content.htm', 'Alat support yang paling sering dipakai untuk IDoc.')],
 'devops': [
  ('abapGit Docs', 'https://docs.abapgit.org/', 'Panduan resmi abapGit.'),
  ('GitHub abaplint', 'https://github.com/abaplint/abaplint', 'Linter ABAP yang bisa jalan di CI, juga dipakai mesin playground ini.'),
  ('GitHub SAP: ABAP file formats', 'https://github.com/SAP/abap-file-formats', 'Format file objek ABAP untuk disimpan di Git.'),
  cs('22_Released_ABAP_Classes.md', 'Programmatic ATC Check', 'Menjalankan ATC dari kode.', '#programmatic-abap-test-cockpit-atc-check')],
 'capstone': [FLIGHT, JOURNAL_API, ca('', 'Clean ABAP', 'Periksa kode proyekmu dengan panduan ini.')],
 'kamus': [CORE, CHEAT, kd('abap-keyword-documentation', 'Keyword Documentation', 'Rujukan resmi semua statement ABAP.')],
}

# Modul RICEFW
_HELP = 'https://help.sap.com/'
_SC = 'https://community.sap.com/t5/'
REFS.update({
 'ricefw': [
  ('LeanIX: What is RICEFW in SAP?', 'https://www.leanix.net/en/wiki/ea/sap-ricefw', 'Penjelasan tiap huruf dan variasi singkatan WRICEF.'),
  ('SAP Community: RICEFW Concept', _SC + 'enterprise-architecture-blog-posts/ricefw-concept/ba-p/13663088', 'Posisi RICEFW di fase realisasi proyek.')],
 'rice-r': [
  cs('20_Selection_Screens_Lists.md', 'Selection Screens and Classic Lists', 'PARAMETERS, SELECT-OPTIONS, dan event report.'),
  ('SAP Help: SAP List Viewer with Integrated Data Access', _HELP + 'saphelp_snc700_ehp04/helpdata/en/ef/eb734c8e6f41939c39fa15ce51eb4e/content.htm', 'Dokumentasi resmi ALV with IDA.'),
  ('SAP Tutorial: CDS view di ALV with IDA', 'https://developers.sap.com/tutorials/abap-dev-adt-use-cds-view.html', 'Latihan menampilkan CDS view dengan IDA.')],
 'rice-i': [
  kd('abap-internet-communication', 'Internet Communication', 'HTTP client dan server di ABAP.'),
  ('SAP Help: Status Monitor for ALE Messages (BD87)', _HELP + 'saphelp_em92/helpdata/en/4a/b7c1736dbe6d8be10000000a42189c/content.htm', 'Memantau dan memproses ulang IDoc.'),
  JOURNAL_API],
 'rice-c': [
  ('SAP KBA 2988692: versi S/4HANA Migration Cockpit', 'https://userapps.support.sap.com/sap/support/knowledge/en/2988692', 'Status LTMC dan aplikasi Migrate Your Data.'),
  ('SAP Community: LTMC Decommissioned or Replaced?', 'https://blogs.sap.com/2021/08/15/ltmc-migration-cockpit-decommissioned-or-replaced/', 'Cerita peralihan dari LTMC ke aplikasi Fiori.')],
 'rice-e': [
  cs('35_BAdIs.md', 'BAdIs', 'Mendefinisikan dan mengimplementasi BAdI.'),
  kd('abap-enhancements', 'Enhancements', 'Rujukan resmi semua teknik enhancement.')],
 'rice-f': [
  ('SAP Learning: Using Forms in SAP S/4HANA', 'https://learning.sap.com/learning-journey/getting-started-with-sap-forms-service-by-adobe/using-forms-in-sap-s-4hana_d6303f15-f634-4b91-8ed4-2c0324293c15', 'Perbandingan teknologi form dan edisi S/4HANA.'),
  ('SAP Help: Smart Forms, memanggil function module', _HELP + 'doc/erp2005_ehp_07/6.07/en-US/4e/569e191c3e4f4ae10000000a42189e/content.htm', 'Kenapa nama function module harus dicari dulu.'),
  ('SAP Help: memanggil Adobe Form dari program', _HELP + 'doc/saphelp_nw74/7.4.16/en-us/86/42247cbc414b2b802b3f39e7996051/content.htm', 'Urutan FP_JOB_OPEN sampai form dipanggil.')],
 'rice-w': [
  ('SAP Learning: Explaining Workflow at SAP', 'https://learning.sap.com/courses/sap-workflow-overview-basics-strategy-and-extensibility/explaining-workflow-at-sap-and-in-sap-s-4hana', 'Gambaran semua pilihan workflow di SAP.'),
  ('SAP Learning: Explaining Flexible Workflow', 'https://learning.sap.com/courses/sap-workflow-overview-basics-strategy-and-extensibility/explaining-flexible-workflow', 'Cara kerja flexible workflow dan Manage Workflows.'),
  ('SAP Community: Flexible Workflow vs SAP Business Workflow', _SC + 'technology-blog-posts-by-sap/sap-s-4hana-flexible-workflow-overview-and-comparison-with-sap-business/ba-p/13390529', 'Perbandingan klasik dan flexible.')],
})
REFS.update({
 'gui-menu': [
  ('SAP Learning: Describing SAP GUI Functions, Help, and Personalization', 'https://learning.sap.com/courses/technical-implementation-and-operation-i-of-sap-s-4hana-and-sap-business-suite/describing-sap-gui-functions-help-and-personalization', 'Command field, menu, bantuan, dan personalisasi.'),
  ('SAP Help: Entering a Transaction Code', _HELP + 'saphelp_em92/helpdata/en/4d/6b8ed80f241783e10000000a42189b/content.htm', 'Cara memakai command field.'),
  ('SAP Help: System Function Bar', _HELP + 'saphelp_me60/helpdata/en/4d/692708a5bd1745e10000000a42189b/content.htm', 'Arti ikon dan tombol keyboardnya.')],
 'glosarium': [
  ('SAP Corporate Glossary', 'https://www.sap.com/documents/2024/02/a889f80c-ae7e-0010-bca6-c68f7e60039b.html', 'Glosarium resmi SAP untuk istilah produk dan bisnis.'),
  kd('abap-glossary', 'ABAP Glossary', 'Definisi resmi istilah ABAP.')],
})
REFS.update({'tabel': [
  ('SAP Learning: Data Model Simplifications di S/4HANA Sales', 'https://learning.sap.com/courses/functions-innovations-in-sap-s-4hana-sales/identifying-data-model-simplifications-in-sap-s-4hana_fd1c3867-7016-40f1-9e98-3d44a5e81f25', 'Tabel status yang dihapus dan PRCD_ELEMENTS.'),
  ('SAP Community: Inventory Management Tables, New Simplified Data Model', 'https://community.sap.com/t5/enterprise-resource-planning-blog-posts-by-sap/sap-s-4hana-inventory-management-tables-new-simplified-data-model-nsdm/ba-p/13497469', 'Hubungan MATDOC dengan MKPF dan MSEG.'),
  cs('26_ABAP_Dictionary.md', 'ABAP Dictionary', 'Tabel, key, dan tipe di DDIC.'),
  cs('03_ABAP_SQL.md', 'ABAP SQL', 'SELECT dan JOIN dengan contoh.')]})
