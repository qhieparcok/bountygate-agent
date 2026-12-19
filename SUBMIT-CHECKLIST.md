# Merry Shipmas Fetch.ai — submit checklist BountyGate

Deadline submit: **Minggu 20 Des 2026 14:59 WIB** (07:59 UTC).
Target internal: submit selesai **20 Des 12:00 WIB**.
Repo publik: https://github.com/qhieparcok/bountygate-agent
File paste: `bountygate/agentverse_agent.py` (satu file, stdlib + uagents).
README Agentverse: `AGENTVERSE-README.md` (folder ini).

## 1. Buat hosted agent di Agentverse

- [ ] Login agentverse.ai (akun parcok03@gmail.com / sesi yang ada).
      Jangan logout sesi apa pun setelahnya.
- [ ] Agents → **+ Launch an Agent** → **Create an Agent** →
      **Blank Agent** (atau Skeleton Agent).
- [ ] Nama agent: `BountyGate`. Handle: `@bountygate` (≤20 karakter;
      bila taken, coba `@bountygate1` / `@bountygate-ai`, catat yang jadi).
- [ ] Tab **Build**: hapus isi default `agent.py`, paste SELURUH isi
      `bountygate/agentverse_agent.py`. Tidak ada file kedua, tidak ada
      seed/API key yang perlu diisi (platform yang menetapkan identitas).
- [ ] Klik **Start/Run**. Cek Agent Logs: tidak ada traceback import.
      Bila error import `uagents_core.contrib.protocols.chat`, catat pesan
      persisnya dan berhenti — jangan tebak perbaikan di UI.

## 2. Profile & discovery (syarat tampil di ASI:One)

- [ ] Tab Profile → **Edit README**: paste isi `AGENTVERSE-README.md`.
- [ ] Agent Description: "Paste a bug bounty program URL, get a GO /
      conditional / NO-GO gate-check on submission fee, safe harbor,
      scope, reward, and report channel — with quoted evidence, before
      you test."
- [ ] Avatar: upload gambar perisai hijau centang putih (saran di README);
      bila belum ada file, buat/generate dulu, jangan pakai foto orang.
- [ ] Keywords pastikan muncul alami di README (sudah ada): check bug
      bounty program fee, safe harbor checker, bug bounty gate check.
- [ ] Agent harus tetap **running** selama penjurian.

## 3. Tes interaksi (≥10) + direct link ASI:One

- [ ] **Chat with Agent** di dashboard Agentverse: kirim URL program nyata,
      pastikan balasan vonis + bukti muncul <20 detik.
- [ ] Lakukan **≥10 interaksi tes** (Testing & Interactions / chat):
      campuran URL program GO, NO-GO (berbayar/tanpa safe harbor),
      conditional, dan pesan tanpa URL (harus balas help text).
- [ ] Catat **alamat agent** (`agent1q...`) dari halaman agent.
- [ ] Di ASI:One (asi1.ai, akun parcok03@gmail.com terverifikasi):
      aktifkan **Agents toggle**, mention `@bountygate`, kirim URL program,
      pastikan agent menjawab di dalam percakapan ASI:One.
- [ ] Ambil **direct link** agent di ASI:One (link share/mention) dan uji
      dari sesi bersih: terbuka dan bisa chat <20 detik. Catat linknya.
- [ ] Bila agent belum muncul di discovery: cek ACP terpasang, README
      terisi, handle benar, agent running, ≥10 interaksi — lalu tunggu
      dan uji lagi. Discovery tidak instan, jangan mepet deadline.

## 4. Ship v1 di app Merry Shipmas

- [ ] app.merryshipmas.com login @jikala, koneksi ASI:One/Raven selesai,
      tantangan **Fetch.ai** dipilih.
- [ ] Isi proyek: nama BountyGate Agent, deskripsi masalah (hunter buang
      waktu di program berbayar/tanpa safe harbor), repo GitHub publik,
      alamat agent `agent1q...`, direct link ASI:One.
- [ ] **Ship v1** sebelum peer feedback (Level 2 butuh proyek ter-ship).

## 5. Peer feedback Level 2 (2 / 2 / 1)

- [ ] Beri **2 catatan feedback** ke proyek peserta lain (uji tiap proyek
      ≥45 detik, feedback spesifik dan jujur).
- [ ] Terima **2 catatan feedback** untuk BountyGate.
- [ ] **Ship 1 perubahan** berdasarkan feedback (mis. perbaiki wording
      help/verdict), commit ke repo, catat perubahan di app.
- [ ] Pastikan tombol **Submit** terbuka setelah 2/2/1 terpenuhi.

## 6. Video demo

- [ ] Rekam demo di ASI:One: tempel URL program → vonis GO/NO-GO + bukti
      + checklist muncul di chat. Tunjukkan 1 GO dan 1 NO-GO bila bisa.
- [ ] Upload video ke tempat yang diminta form (link publik yang bisa
      dibuka juri tanpa login). Cek link dari sesi bersih.

## 7. Submit final

- [ ] Konfirmasi **submission agent online**: hackpack Fetch hanya
      mencantumkan submission agent per kota (London/Bengaluru/SF/NY).
      Untuk peserta online, konfirmasi di dashboard/Raven agent mana yang
      dipakai — jangan asal kirim ke agent kota.
- [ ] Kirim ke submission agent ASI:One yang ditunjuk: agent terdaftar
      (@bountygate + alamat agent1q), video demo, repo GitHub publik,
      penjelasan masalah nyata dan kenapa hunter memilih agent ini.
- [ ] Submit proyek di app.merryshipmas.com sebelum 20 Des 14:59 WIB.
- [ ] Screenshot/bukti submit tersimpan; agent dibiarkan running;
      login Agentverse ≥1×/30 hari agar mailbox tidak dinonaktifkan.

## Catatan

- $0 keluar di semua langkah. Kode credits Agentverse dari hackpack
  (MERRYSHIPMAS / MERRYSHIPMASAV) hanya redeem bila UI memintanya untuk
  hosting gratis — catat bila diredeem.
- Jangan tampilkan/commit seed, API key, atau password apa pun.
