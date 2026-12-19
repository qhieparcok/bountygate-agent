# Merry Shipmas Fetch.ai — submit checklist BountyGate

Deadline submit: **Minggu 20 Des 2026 14:59 WIB** (07:59 UTC).
Target internal: submit selesai **20 Des 12:00 WIB**.
Repo publik: https://github.com/qhieparcok/bountygate-agent
File paste: `bountygate/agentverse_agent.py` (satu file, stdlib + uagents).
README Agentverse: `AGENTVERSE-README.md` (folder ini).
Agent: **@bountygate** —
`agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5`
(running, AgentChatProtocol v0.3.0).

## Verifikasi resmi (audit 19 Des 2026 ±14:10 WIB)

Sumber yang benar-benar difetch hari ini:

- Rules: https://merryshipmas.com/rules
- Hackpack Fetch.ai:
  https://innovationlab.fetch.ai/events/hackathons/merry-shipmas-2026-a-christmas-hackathon-by-nerdconf-x-fetch-ai/hackpack
- Challenges guide: https://merryshipmas.com/challenges

Temuan:

- **Deadline persis terkonfirmasi**: rules "Sun 20 Dec, 07:59 UTC Submit
  closes (Sat 19 Dec, 23:59 PT)" = Minggu 20 Des 14:59 WIB. Target
  internal 12:00 WIB tetap.
- **Feedback 2/2/1 terkonfirmasi** (rules, "Feedback 2/2/1 submit gate"):
  beri 2 catatan kualifikasi — uji 2 proyek builder lain **≥45 detik
  tiap proyek memakai tester link dari app**, catatan konkret apa yang
  jalan dan apa yang harus berubah; catatan <45 detik tersimpan untuk
  peer tapi **tidak dihitung** gate; proyek tim sendiri tidak pernah
  dihitung. Terima 2 catatan (publish versi pertama yang jalan). Ship 1
  perubahan: publish versi update yang **langsung terkait feedback**,
  jelaskan apa yang diubah. Submit terbuka setelah 2/2/1 lolos.
- **7 syarat wajib Fetch.ai terkonfirmasi** (hackpack, "Mandatory
  Requirements"): (1) register ≥1 agent di Agentverse; (2) implementasi
  Agent Chat Protocol (ACP); (3) discoverable + bisa dipakai langsung
  lewat ASI:One; (4) masalah nyata yang jelas; (5) eksekusi tool nyata
  atau orkestrasi multi-agent; (6) alur utama selesai di dalam
  percakapan ASI:One tanpa frontend khusus; (7) repo GitHub publik
  dengan instruksi run/test yang jelas.
- **Video demo terkonfirmasi sebagai deliverable hackpack** (bukan di
  rules): "A video of working demonstration of the agent performing its
  primary task inside ASI:One", diberikan ke submission agent bersama
  agent terdaftar, repo publik, dan penjelasan masalah + kenapa orang
  memilih agent ini. Format/host/durasi video tidak dirinci di
  rules/hackpack/challenges yang difetch.
- **Konflik repo**: challenges guide bilang repo GitHub tidak wajib
  untuk Fetch.ai, hackpack bilang wajib. Rules menetapkan hierarki:
  challenge brief menang atas Builder Rules. Ikuti hackpack — repo
  publik tetap disertakan (sudah ada).
- **Bukti yang diminta challenges guide** untuk Fetch.ai: alamat
  `agent1q...` terverifikasi di Agentverse, direct handle URL ASI:One
  format `https://asi1.ai/ai/<handle>` (bukan asi1.ai generik), dan
  1-line example prompt; balasan <20 detik dengan ChatAcknowledgement
  langsung.
- **Setelah submit**: People's Choice voting di ASI:One 20 Des 08:00 UTC
  – 23 Des 23:59 UTC; judging 21–23 Des. Agent harus tetap running
  selama itu.
- **Jalur submission peserta ONLINE: TIDAK ditemukan konfirmasi resmi.**
  Hackpack hanya mencantumkan 4 submission agent per kota
  (London/Bengaluru/San Francisco/New York) plus rujukan ke dokumen
  Google "full information"
  (https://docs.google.com/document/d/1FVEkc9NBQde2-4w55zIlTqDg0-zdnoH046MsSNyUeIc/edit?usp=sharing)
  yang isinya tidak terbaca lewat fetch (hanya judul "Merry Shipmas
  Submission Process"). Rules dan challenges guide tidak menyebut
  submission agent sama sekali; challenges guide hanya bilang proyek
  diregister di app.merryshipmas.com. Jangan tebak agent kota mana.
  Tanyakan persis ini ke Raven / #help-fetch di Alook / dashboard:

  > Hi! I'm an online participant (not at any IRL hub) in the Fetch.ai
  > challenge. The hackpack lists ASI:One submission agents for London,
  > Bengaluru, San Francisco and New York only. Which submission agent
  > should online participants use, and is submitting in
  > app.merryshipmas.com also required, or is the submission agent the
  > only submission? Also, where should the demo video be hosted/linked?
  > My agent is @bountygate
  > (agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5).
  > Deadline is Dec 20, 07:59 UTC, so I want to submit to the right
  > place. Thanks!

## 1. Hosted agent di Agentverse — SELESAI

- [x] Agent **@bountygate** dibuat dan **running**, alamat
      `agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5`,
      AgentChatProtocol v0.3.0.
- [ ] Jangan logout sesi apa pun (Agentverse/ASI:One/Gmail) setelahnya.
- [ ] Agent tetap **running** sampai judging selesai (23 Des).

## 2. Profile & discovery (syarat tampil di ASI:One)

- [ ] Tab Profile → **Edit README**: paste ulang isi
      `AGENTVERSE-README.md` versi audit 19 Des (klaim diluruskan sesuai
      kode: bukti hanya bila sinyal ditemukan, cap 512.000 byte, scope
      fallback, reward dolar saja, balasan Bahasa Indonesia, alamat
      agent + ACP v0.3.0 ditambahkan).
- [ ] Agent Description: "Paste a bug bounty program URL, get a GO /
      conditional / NO-GO gate-check on submission fee, safe harbor,
      scope, reward, and report channel — with quoted evidence, before
      you test."
- [ ] Avatar: upload gambar perisai hijau centang putih (saran di README);
      bila belum ada file, buat/generate dulu, jangan pakai foto orang.
- [ ] Keywords pastikan muncul alami di README (sudah ada): check bug
      bounty program fee, safe harbor checker, bug bounty gate check.

## 3. Tes interaksi (≥10) + direct link ASI:One

- [ ] **Chat with Agent** di dashboard Agentverse: kirim URL program nyata,
      pastikan balasan vonis + bukti muncul <20 detik.
- [ ] Lakukan **≥10 interaksi tes** (Testing & Interactions / chat):
      campuran URL program GO, NO-GO (berbayar/tanpa safe harbor),
      conditional, dan pesan tanpa URL (harus balas help text).
- [ ] Di ASI:One (asi1.ai, akun parcok03@gmail.com terverifikasi):
      aktifkan **Agents toggle**, mention `@bountygate`, kirim URL program,
      pastikan agent menjawab di dalam percakapan ASI:One.
- [ ] Uji **direct link** format resmi `https://asi1.ai/ai/bountygate`
      dari sesi bersih: terbuka dan bisa chat <20 detik. Catat hasil uji
      (link ini format dari challenges guide, belum terverifikasi live).
- [ ] Siapkan **1-line example prompt** untuk form/juri:
      `Check this program: https://example.com/security/bug-bounty`
      (ganti dengan URL program nyata saat demo).
- [ ] Bila agent belum muncul di discovery: cek ACP terpasang, README
      terisi, handle benar, agent running, ≥10 interaksi — lalu tunggu
      dan uji lagi. Discovery tidak instan, jangan mepet deadline.

## 4. Ship v1 di app Merry Shipmas

- [ ] app.merryshipmas.com login @jikala, koneksi ASI:One/Raven selesai,
      tantangan **Fetch.ai** dipilih sebagai Main Challenge.
- [ ] Isi proyek: nama BountyGate Agent, deskripsi masalah (hunter buang
      waktu di program berbayar/tanpa safe harbor), repo GitHub publik,
      alamat agent
      `agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5`,
      direct link ASI:One, 1-line example prompt.
- [ ] **Ship v1** sebelum peer feedback (2/2/1 butuh proyek ter-ship).

## 5. Peer feedback 2/2/1

- [ ] Beri **2 catatan feedback kualifikasi**: uji tiap proyek ≥45 detik
      **lewat tester link di app** (di bawah 45 detik tidak dihitung),
      feedback konkret apa yang jalan + apa yang harus berubah. Proyek
      tim sendiri tidak dihitung.
- [ ] Terima **2 catatan feedback** untuk BountyGate.
- [ ] **Ship 1 perubahan** langsung terkait feedback yang diterima,
      publish versi update, jelaskan perubahannya di app; commit ke repo
      bila kode/README berubah. Kandidat perubahan bila feedback
      menyentuhnya: balasan agent saat ini Bahasa Indonesia — pertimbangkan
      balasan Inggris agar juri/peer global langsung paham.
- [ ] Pastikan tombol **Submit** terbuka setelah 2/2/1 terpenuhi.

## 6. Video demo

- [ ] Rekam demo di ASI:One: tempel URL program → vonis GO/NO-GO + bukti
      + checklist muncul di chat. Tunjukkan 1 GO dan 1 NO-GO bila bisa.
      Narasi/teks jelaskan vonisnya (balasan agent Bahasa Indonesia).
- [ ] Upload video ke link publik yang bisa dibuka juri tanpa login;
      cek dari sesi bersih. (Host/format resmi tidak dirinci di sumber
      yang difetch — sudah ditanyakan di pertanyaan Raven di atas.)

## 7. Submit final

- [ ] **Tanya jalur online dulu** (pertanyaan persis di bagian
      Verifikasi) ke Raven/#help-fetch/dashboard; jangan asal kirim ke
      submission agent kota sebelum ada jawaban resmi. Bila tidak ada
      jawaban menjelang target internal 12:00 WIB, putuskan bersama
      user — bukan tebakan agent.
- [ ] Kirim ke submission agent ASI:One yang ditunjuk: agent terdaftar
      (@bountygate +
      agent1q2rahkkpdep406gehy9g4pa3semgadfz7uxh5k7rehe79m5azktd6wfuwn5),
      video demo, repo GitHub publik, penjelasan masalah nyata dan kenapa
      hunter memilih agent ini.
- [ ] Submit proyek di app.merryshipmas.com sebelum 20 Des 14:59 WIB
      (target internal 12:00 WIB).
- [ ] Screenshot/bukti submit tersimpan; agent dibiarkan running sampai
      judging 23 Des selesai; login Agentverse ≥1×/30 hari agar mailbox
      tidak dinonaktifkan.

## Catatan

- $0 keluar di semua langkah. Kode credits Agentverse dari hackpack
  (MERRYSHIPMAS / MERRYSHIPMASAV) hanya redeem bila UI memintanya untuk
  hosting gratis — catat bila diredeem.
- Jangan tampilkan/commit seed, API key, atau password apa pun.
