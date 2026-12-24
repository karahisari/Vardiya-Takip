import sys, os, math, wave, struct
if 'android' in sys.argv:
    R='android/app/src/main/res/'
    def yaz(p,t):
        os.makedirs(os.path.dirname(R+p),exist_ok=True); open(R+p,'w').write(t)
    def vek(boy,vp,yollar):
        return f'<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="{boy}dp" android:height="{boy}dp" android:viewportWidth="{vp}" android:viewportHeight="{vp}">{yollar}</vector>'
    def yol(d,renk,ek=''): return f'<path android:fillColor="{renk}" android:pathData="{d}" {ek}/>'
    def daire(r,x=54,y=54): return f'M{x-r},{y}a{r},{r} 0,1 0,{2*r},0a{r},{r} 0,1 0,{-2*r},0Z'
    yildiz='M'+'L'.join(f'{54+r*math.sin(i*math.pi/8):.1f},{54-r*math.cos(i*math.pi/8):.1f}' for i in range(16) for r in [32 if i%2==0 else 24])+'Z'
    yaz('drawable/ic_bg.xml',vek(108,108,yol('M0,0H108V108H0Z','#0B2A5B')+yol(daire(40),'#163D7A')))
    yaz('drawable/ic_fg.xml',vek(108,108,yol(yildiz,'#F2C14E')+yol(daire(19),'#0B2A5B')+yol('M52,41H56V53L65,58L63,62L52,56Z','#FFFFFF')+yol('M40,76H53V83H40Z','#EF4444')+yol('M55,76H68V83H55Z','#3B82F6')))
    yaz('drawable/ic_stat_vardiya.xml',vek(24,24,yol('M12,2L21,5V12C21,17 17,20 12,22C7,20 3,17 3,12V5ZM12,7L13.5,10.5L17,11L14.5,13.5L15,17L12,15L9,17L9.5,13.5L7,11L10.5,10.5Z','#FFFFFF','android:fillType="evenOdd"')))
    for ad in ('ic_launcher','ic_launcher_round'):
        yaz(f'mipmap-anydpi-v26/{ad}.xml','<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@drawable/ic_bg"/><foreground android:drawable="@drawable/ic_fg"/></adaptive-icon>')
    import shutil
    os.makedirs(R+'drawable-nodpi',exist_ok=True)
    shutil.copy('icon.png',R+'drawable-nodpi/ic_fg.png')
    os.remove(R+'drawable/ic_fg.xml')
    os.makedirs(R+'raw',exist_ok=True)
    w=wave.open(R+'raw/siren.wav','wb'); w.setparams((1,2,16000,0,'NONE',''))
    faz=0; veri=bytearray()
    for i in range(16000*25):
        faz+=2*math.pi*(950 if (i//8000)%2 else 700)/16000
        veri+=struct.pack('<h',int(26000*math.sin(faz)))
    w.writeframes(bytes(veri)); w.close()
    J='android/app/src/main/java/com/vardiya/takip/'
    H='package com.vardiya.takip;\nimport android.app.*;\nimport android.content.*;\nimport android.net.Uri;\nimport android.os.Build;\nimport android.media.*;\nimport org.json.*;\n'
    open(J+'MainActivity.java','w').write(H+"""import android.os.Bundle;
public class MainActivity extends com.getcapacitor.BridgeActivity {
  @Override public void onCreate(Bundle b) { registerPlugin(VardiyaAlarm.class); super.onCreate(b); }
}""")
    open(J+'VardiyaAlarm.java','w').write(H+"""import com.getcapacitor.*;
import com.getcapacitor.annotation.*;
import androidx.activity.result.ActivityResult;
@CapacitorPlugin(name="VardiyaAlarm")
public class VardiyaAlarm extends Plugin {
  @PluginMethod public void sesSec(PluginCall call) {
    Intent i = new Intent(RingtoneManager.ACTION_RINGTONE_PICKER);
    i.putExtra(RingtoneManager.EXTRA_RINGTONE_TYPE, RingtoneManager.TYPE_ALARM | RingtoneManager.TYPE_RINGTONE);
    startActivityForResult(call, i, "secildi");
  }
  @ActivityCallback private void secildi(PluginCall call, ActivityResult r) {
    JSObject o = new JSObject();
    Uri u = r.getData() == null ? null : (Uri) r.getData().getParcelableExtra(RingtoneManager.EXTRA_RINGTONE_PICKED_URI);
    if (u != null) {
      AlarmAlici.kayit(getContext()).edit().putString("ses", u.toString()).apply();
      o.put("ad", RingtoneManager.getRingtone(getContext(), u).getTitle(getContext()));
    }
    call.resolve(o);
  }
  @PluginMethod public void kur(PluginCall call) {
    AlarmAlici.kur(getContext(), call.getArray("liste").toString());
    call.resolve();
  }
}""")
    open(J+'AlarmAlici.java','w').write(H+"""public class AlarmAlici extends BroadcastReceiver {
  static SharedPreferences kayit(Context c) { return c.getSharedPreferences("alarm", 0); }
  static PendingIntent niyet(Context c, int id, JSONObject o) {
    Intent i = new Intent(c, AlarmAlici.class).setAction("cal").putExtra("id", id);
    if (o != null) i.putExtra("t", o.optString("title")).putExtra("b", o.optString("body"));
    return PendingIntent.getBroadcast(c, id, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
  }
  static void kur(Context c, String json) {
    AlarmManager am = c.getSystemService(AlarmManager.class);
    try {
      JSONArray eski = new JSONArray(kayit(c).getString("liste", "[]"));
      for (int k = 0; k < eski.length(); k++) am.cancel(niyet(c, eski.getJSONObject(k).getInt("id"), null));
      kayit(c).edit().putString("liste", json).apply();
      JSONArray yeni = new JSONArray(json);
      PendingIntent ac = PendingIntent.getActivity(c, 0, new Intent(c, MainActivity.class), PendingIntent.FLAG_IMMUTABLE);
      for (int k = 0; k < yeni.length(); k++) {
        JSONObject o = yeni.getJSONObject(k);
        if (o.getLong("at") > System.currentTimeMillis())
          am.setAlarmClock(new AlarmManager.AlarmClockInfo(o.getLong("at"), ac), niyet(c, o.getInt("id"), o));
      }
    } catch (Exception e) { android.util.Log.e("alarm", "kurulamadi", e); }
  }
  @Override public void onReceive(Context c, Intent i) {
    if (!"cal".equals(i.getAction()) && !"kapat".equals(i.getAction())) { kur(c, kayit(c).getString("liste", "[]")); return; }
    NotificationManager nm = c.getSystemService(NotificationManager.class);
    int id = i.getIntExtra("id", 1) + 100000;
    if ("kapat".equals(i.getAction())) { nm.cancel(id); return; }
    if (Build.VERSION.SDK_INT < 26) return;
    String s = kayit(c).getString("ses", null);
    Uri ses = s != null ? Uri.parse(s) : RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM);
    String kanal = "calar" + ses.toString().hashCode();
    NotificationChannel ch = new NotificationChannel(kanal, "Calar alarm", NotificationManager.IMPORTANCE_HIGH);
    ch.setSound(ses, new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).build());
    ch.enableVibration(true);
    nm.createNotificationChannel(ch);
    PendingIntent kapat = PendingIntent.getBroadcast(c, id, new Intent(c, AlarmAlici.class).setAction("kapat").putExtra("id", id - 100000), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    Notification n = new Notification.Builder(c, kanal)
      .setSmallIcon(c.getResources().getIdentifier("ic_stat_vardiya", "drawable", c.getPackageName()))
      .setContentTitle(i.getStringExtra("t")).setContentText(i.getStringExtra("b"))
      .setCategory(Notification.CATEGORY_ALARM).setDeleteIntent(kapat).setTimeoutAfter(300000)
      .addAction(new Notification.Action.Builder(null, "KAPAT", kapat).build()).build();
    n.flags |= Notification.FLAG_INSISTENT;
    nm.notify(id, n);
  }
}""")
    M='android/app/src/main/AndroidManifest.xml'
    m=open(M).read().replace('</application>','<receiver android:name=".AlarmAlici" android:exported="false"><intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/><action android:name="android.intent.action.MY_PACKAGE_REPLACED"/></intent-filter></receiver></application>')
    open(M,'w').write(m.replace('</manifest>','<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/></manifest>'))
    sys.exit()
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

// ===================== ALARM =====================
const VARSAYILAN = { gBas:'07:00', gBit:'19:00', nBas:'19:00', nBit:'07:00', vardiyaAcik:false, vardiyaDk:120, vardiyaSes:'v-alarm', aracAcik:false, aracDk:60, aracSes:'v-ses' };
let alarm = { ...VARSAYILAN, ...JSON.parse(localStorage.getItem('alarm') || '{}') };
const ALANLAR = ['gBas','gBit','nBas','nBit','vardiyaDk','vardiyaSes','aracDk','aracSes'];
let bildirimZaman = null;
const LN = () => window.Capacitor?.Plugins?.LocalNotifications;
const VA = () => window.Capacitor?.Plugins?.VardiyaAlarm;
async function alarmSesiSec() {
  if (!VA()) return alert('Yalnızca APK uygulamasında çalışır.');
  const r = await VA().sesSec();
  if (r.ad) { alert('Alarm sesi: ' + r.ad); window.bildirimKur(); }
}
function alarmEkran() {
  ALANLAR.forEach(k => document.getElementById(k).value = alarm[k]);
  ['vardiya','arac'].forEach(k => {
    const b = document.getElementById(k+'Acik');
    b.textContent = alarm[k+'Acik'] ? '🔔 Açık' : '🔕 Kapalı';
    b.classList.toggle('active', alarm[k+'Acik']);
  });
}
function alarmKaydet() {
  ALANLAR.forEach(k => { const v = document.getElementById(k).value; alarm[k] = v === '' ? VARSAYILAN[k] : v; });
  localStorage.setItem('alarm', JSON.stringify(alarm));
  alarmEkran(); window.bildirimKur();
}
async function alarmAcKapat(k) {
  if (!alarm[k+'Acik']) {
    if (!LN()) return alert('Alarm yalnızca APK uygulamasında çalışır.');
    if ((await LN().requestPermissions()).display !== 'granted') return alert('Telefon ayarlarından bildirim izni verin.');
  }
  alarm[k+'Acik'] = !alarm[k+'Acik'];
  alarmKaydet();
}
async function bildirimPlanla() {
  if (!LN()) return;
  await LN().createChannel({ id:'v-ses', name:'Bildirim sesi', importance:4, visibility:1, vibration:true });
  await LN().createChannel({ id:'v-alarm', name:'Alarm', importance:5, visibility:1, vibration:true, sound:'siren.wav' });
  await LN().createChannel({ id:'v-sessiz', name:'Sessiz', importance:2, visibility:1 });
  const eski = await LN().getPending();
  if (eski.notifications.length) await LN().cancel({ notifications: eski.notifications });
  if (!alarm.vardiyaAcik && !alarm.aracAcik) { await VA()?.kur({ liste: [] }); return; }
  const refDate = parseDate(document.getElementById('refDate').value);
  const refGunNo = parseInt(document.getElementById('refGunNo').value) || 1;
  const grup = document.getElementById('benimGrup').value;
  const arac = kisiler.length >= 2 ? aracHesapla(false, 1500) : [];
  const simdiki = new Date();
  const bugun = new Date(simdiki.getFullYear(), simdiki.getMonth(), simdiki.getDate());
  const liste = [], calar = [];
  const aralik = tip => tip === 'gunduz' ? `${alarm.gBas}–${alarm.gBit}` : `${alarm.nBas}–${alarm.nBit}`;
  const ekle = (id, k, gun, tip, title, body) => {
    const [sa, dk] = (tip === 'gunduz' ? alarm.gBas : alarm.nBas).split(':').map(Number);
    const at = new Date(gun); at.setHours(sa, dk, 0, 0);
    at.setTime(at.getTime() - Number(alarm[k+'Dk']) * 60000);
    if (at <= simdiki) return;
    if (alarm[k+'Ses'] === 'v-alarm') calar.push({ id, title, body, at: at.getTime() });
    else liste.push({ id, title, body, channelId: alarm[k+'Ses'], smallIcon:'ic_stat_vardiya', schedule:{ at, allowWhileIdle:true } });
  };
  for (let i = 0; i <= 60; i++) {
    const gun = addDays(bugun, i);
    const tip = getGrupDurum(getDPos(refDate, refGunNo, gun))[grup].tip;
    const satir = arac.find(r => yerelKey(r.date) === yerelKey(gun));
    const surucu = satir ? (satir.fiiliKisi >= 0 ? kisiAdi(satir.fiiliKisi) : 'seçilmedi') : null;
    if (alarm.vardiyaAcik && tip !== 'izin')
      ekle(i*2+1, 'vardiya', gun, tip, `${TIP_ICON[tip]} ${TIP_LABEL[tip]} nöbeti ${aralik(tip)}`, surucu ? `🚗 Araç sırası: ${surucu}` : formatDate(gun));
    if (alarm.aracAcik && satir)
      ekle(i*2+2, 'arac', gun, satir.tip, `🚗 Araç sırası: ${surucu}`, `${formatDate(gun)} · ${TIP_LABEL[satir.tip]} ${aralik(satir.tip)}`);
  }
  await VA()?.kur({ liste: calar });
  if (liste.length) await LN().schedule({ notifications: liste });
}
window.bildirimKur = () => {
  clearTimeout(bildirimZaman);
  bildirimZaman = setTimeout(() => bildirimPlanla().catch(e => console.error(e)), 800);
};
alarmEkran();
window.bildirimKur();
</script>""")
rep('<!-- YERINE GEÇ MODAL -->', '<div class="tab-panel" id="panelAlarm">\n  <div class="card"><div class="arac-section-title">🕒 Görev Saatleri</div>\n  <div class="input-row"><div><label>Gündüz başlangıç</label><input type="time" id="gBas" onchange="alarmKaydet()"></div><div><label>Gündüz bitiş</label><input type="time" id="gBit" onchange="alarmKaydet()"></div><div><label>Gece başlangıç</label><input type="time" id="nBas" onchange="alarmKaydet()"></div><div><label>Gece bitiş</label><input type="time" id="nBit" onchange="alarmKaydet()"></div></div></div>\n  <button class="btn secondary" style="margin:0 0 16px" onclick="alarmSesiSec()">🎵 Alarm sesini telefondan seç</button>\n  <div class="card"><div class="arac-section-title">📅 Vardiya Alarmı</div>\n    <button class="mod-btn" id="vardiyaAcik" style="width:100%;margin-bottom:12px" onclick="alarmAcKapat(\'vardiya\')"></button>\n    <div class="input-row"><div><label>Görevden kaç dakika önce</label><input type="number" id="vardiyaDk" min="0" max="1440" step="5" onchange="alarmKaydet()"></div>\n    <div><label>Bildirim tipi</label><select id="vardiyaSes" onchange="alarmKaydet()"><option value="v-ses">🔔 Sadece bildirim sesi</option><option value="v-alarm">⏰ Alarm saati gibi</option><option value="v-sessiz">🔇 Sessiz</option></select></div></div>\n  </div>\n  <div class="card"><div class="arac-section-title">🚗 Araç Sırası Alarmı</div>\n    <button class="mod-btn" id="aracAcik" style="width:100%;margin-bottom:12px" onclick="alarmAcKapat(\'arac\')"></button>\n    <div class="input-row"><div><label>Görevden kaç dakika önce</label><input type="number" id="aracDk" min="0" max="1440" step="5" onchange="alarmKaydet()"></div>\n    <div><label>Bildirim tipi</label><select id="aracSes" onchange="alarmKaydet()"><option value="v-ses">🔔 Sadece bildirim sesi</option><option value="v-alarm">⏰ Alarm saati gibi</option><option value="v-sessiz">🔇 Sessiz</option></select></div></div>\n  </div>\n</div>\n\n<!-- YERINE GEÇ MODAL -->')
rep('🚗 Araç Sırası</button>', """🚗 Araç Sırası</button>
  <button class="nav-tab" id="tabAlarm" onclick="switchTab('alarm')">⏰ Alarm</button>""")
rep("document.querySelector('.tab-panel.active').id === 'panelVardiya' ? 'vardiya' : 'arac'", "document.querySelector('.tab-panel.active').id.slice(5).toLowerCase()")
open('www/index.html','w').write(s)
