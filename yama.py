import glob
src='index.html'
s=open(src).read()
def rep(a,b):
    global s
    assert s.count(a)==1,'index.html beklenen dosya degil: '+a
    s=s.replace(a,b)
rep("</style>","""  body.acik { --bg:#eef2f8; --card:#ffffff; --border:#cbd5e1; --text:#0f172a; --muted:#475569;
    --gunduz:#b45309; --gece:#1d4ed8; --izin:#047857; --g1:#b45309; --g2:#6d28d9; --g3:#be123c; --g4:#0369a1; }
  body.acik input, body.acik select, body.acik select option { background:#f8fafc; }
  body.acik .vardiya-row.bugun, body.acik .vardiya-row-4.bugun, body.acik .arac-row.bugun-arac { border-color:#0f172a !important; }
  body.acik .bugun-tag, body.acik .benim-tag { background:#0f172a; color:#fff; }
  body { padding-top: calc(20px + env(safe-area-inset-top, 0px)); }
  .polis { display:block; width:100%; max-width:360px; margin:0 auto 8px; border-radius:14px; }
  .lamba-k { animation: yak 1.2s steps(1) infinite; } .lamba-m { animation: yak 1.2s steps(1) infinite -0.6s; }
  @keyframes yak { 50% { opacity:0.25; } }
  @media (prefers-reduced-motion: reduce) { .lamba-k, .lamba-m { animation:none; } }
  .ust-ayar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:14px; font-size:0.8rem; }
  .ust-ayar .mod-btn { flex:1; color:var(--text); }
  .ust-ayar input[type=time] { width:auto; padding:6px 10px; }
</style>""")
rep("<h1>🏭 Vardiya Takip</h1>","""<svg class="polis" viewBox="0 0 360 120" role="img" aria-label="Polis aracı">
  <rect width="360" height="120" fill="#0b2a5b"/><rect y="96" width="360" height="24" fill="#1f2937"/>
  <path d="M70 90V70l30-6 30-26h80l36 26 38 8q8 3 8 12v6z" fill="#f8fafc"/>
  <path d="M112 64l24-20h30v20zM174 44h34l26 20h-60z" fill="#38507a"/>
  <rect x="70" y="72" width="222" height="9" fill="#1d4ed8"/>
  <text x="182" y="92" text-anchor="middle" font-size="13" font-weight="800" font-family="sans-serif" fill="#0b2a5b">POLİS</text>
  <rect class="lamba-k" x="148" y="28" width="22" height="10" rx="3" fill="#ef4444"/><rect class="lamba-m" x="172" y="28" width="22" height="10" rx="3" fill="#3b82f6"/>
  <g fill="#111827" stroke="#94a3b8" stroke-width="4"><circle cx="112" cy="92" r="13"/><circle cx="252" cy="92" r="13"/></g>
  <path d="M34 18l20 7v17q-3 18-20 27-17-9-20-27V25z" fill="#d4a017"/><path d="M34 29l4 9 10 1-7 7 2 10-9-5-9 5 2-10-7-7 10-1z" fill="#0b2a5b"/>
</svg>
<h1>Vardiya Takip</h1>""")
rep("<!-- ANA SEKMELER -->","""<div class="ust-ayar">
  <button class="mod-btn" id="temaBtn" onclick="temaDegistir()"></button>
  <button class="mod-btn" id="bildirimBtn" onclick="bildirimAcKapat()"></button>
  <input type="time" id="bildirimSaat" aria-label="Bildirim saati" onchange="bildirimAyarKaydet()">
</div>

<!-- ANA SEKMELER -->""")
# araç hesabı: aynı mantık, istenirse ekrana çizmeden satırları döndürür
rep("function aracHesapla(scrollEt) {","function aracHesapla(scrollEt, sadeceGun) {")
rep("const listGun = parseInt(document.getElementById('aracListGun').value)||30;","const listGun = sadeceGun || parseInt(document.getElementById('aracListGun').value)||30;")
rep("  renderAracResult(rows, borcOzet, tasimaSayisi);","  if (sadeceGun) return rows;\n  renderAracResult(rows, borcOzet, tasimaSayisi);")
rep("  localStorage.setItem(LS_KEY, JSON.stringify(data));","  localStorage.setItem(LS_KEY, JSON.stringify(data));\n  if (window.bildirimKur) window.bildirimKur();")
rep("""  document.getElementById('ilkSiraSelect').value = ilkSira;
}
hesapla(false);""","""  document.getElementById('ilkSiraSelect').value = ilkSira;
  tumVerileriKaydet(); // seçilen ilk sıra, açılışta 1. kişiye dönmesin
}
hesapla(false);""")
rep("</script>","""
// ===================== TEMA =====================
function temaUygula(t) {
  document.body.classList.toggle('acik', t === 'acik');
  document.getElementById('temaBtn').textContent = t === 'acik' ? '🌙 Koyu tema' : '☀️ Açık tema';
}
function temaDegistir() {
  const t = document.body.classList.contains('acik') ? 'koyu' : 'acik';
  localStorage.setItem('tema', t); temaUygula(t);
}
temaUygula(localStorage.getItem('tema') || 'koyu');

// ===================== BİLDİRİM =====================
let bildirim = JSON.parse(localStorage.getItem('bildirim') || '{"acik":false,"saat":"20:00"}');
let bildirimZaman = null;
const LN = () => window.Capacitor?.Plugins?.LocalNotifications;
function bildirimEkran() {
  document.getElementById('bildirimBtn').textContent = bildirim.acik ? '🔔 Bildirim açık' : '🔕 Bildirim kapalı';
  document.getElementById('bildirimSaat').value = bildirim.saat;
}
function bildirimAyarKaydet() {
  bildirim.saat = document.getElementById('bildirimSaat').value || '20:00';
  localStorage.setItem('bildirim', JSON.stringify(bildirim));
  bildirimEkran(); window.bildirimKur();
}
async function bildirimAcKapat() {
  if (!bildirim.acik) {
    if (!LN()) return alert('Bildirim yalnızca APK uygulamasında çalışır.');
    const izin = await LN().requestPermissions();
    if (izin.display !== 'granted') return alert('Telefon ayarlarından bildirim izni verin.');
  }
  bildirim.acik = !bildirim.acik;
  bildirimAyarKaydet();
}
async function bildirimPlanla() {
  if (!LN()) return;
  const eski = await LN().getPending();
  if (eski.notifications.length) await LN().cancel({ notifications: eski.notifications });
  if (!bildirim.acik) return;
  const refDate = parseDate(document.getElementById('refDate').value);
  const refGunNo = parseInt(document.getElementById('refGunNo').value) || 1;
  const grup = document.getElementById('benimGrup').value;
  const arac = kisiler.length >= 2 ? aracHesapla(false, 1500) : [];
  const [sa, dk] = bildirim.saat.split(':').map(Number);
  const simdiki = new Date();
  const bugun = new Date(simdiki.getFullYear(), simdiki.getMonth(), simdiki.getDate());
  const liste = [];
  for (let i = 0; i <= 60; i++) {
    const gun = addDays(bugun, i + 1);
    const tip = getGrupDurum(getDPos(refDate, refGunNo, gun))[grup].tip;
    const zaman = addDays(bugun, i); zaman.setHours(sa, dk, 0, 0);
    if (tip === 'izin' || zaman <= simdiki) continue;
    const satir = arac.find(r => yerelKey(r.date) === yerelKey(gun));
    liste.push({
      id: i + 1,
      title: `Yarın ${TIP_LABEL[tip].toLocaleLowerCase('tr')} nöbeti ${TIP_ICON[tip]}`,
      body: satir ? `🚗 Araç sırası: ${satir.fiiliKisi >= 0 ? kisiAdi(satir.fiiliKisi) : 'seçilmedi'}` : formatDate(gun),
      schedule: { at: zaman, allowWhileIdle: true }
    });
  }
  if (liste.length) await LN().schedule({ notifications: liste });
}
window.bildirimKur = () => {
  clearTimeout(bildirimZaman);
  bildirimZaman = setTimeout(() => bildirimPlanla().catch(e => console.error(e)), 800);
};
bildirimEkran();
window.bildirimKur();
</script>""")
open('www/index.html','w').write(s)
