/* Homegym 2.3 · 3.24 · 3.26 · 3.28 · 3.30 · @ Joschy */
package de.joschy.homegym;

import android.app.Activity;
import android.content.Context;
import android.os.Vibrator;
import android.speech.tts.TextToSpeech;
import android.webkit.JavascriptInterface;
import java.util.Locale;
import org.json.JSONObject;

public class Bridge {
    private final Activity a;
    private TextToSpeech tts;
    private boolean askedPermission;

    public Bridge(Activity a) {
        this.a = a;
        try { tts = new TextToSpeech(a, null); } catch (Throwable t) { tts = null; }
    }

    /** 3.30: Verbindung zur Sprachausgabe freigeben (MainActivity.onDestroy). Nicht aus der Web-App aufrufbar. */
    void close() {
        TextToSpeech t = tts;
        tts = null;
        if (t != null) try { t.shutdown(); } catch (Throwable e) { }
    }

    /** 3.37: Bildschirm anlassen, solange trainiert wird (FLAG_KEEP_SCREEN_ON), sonst gilt die Zeit aus den Handy-Einstellungen. */
    @JavascriptInterface
    public void keepOn(final boolean on) {
        a.runOnUiThread(new Runnable() {
            @Override public void run() {
                try {
                    if (on) a.getWindow().addFlags(0x80); else a.getWindow().clearFlags(0x80);
                } catch (Throwable t) { }
            }
        });
    }

    @JavascriptInterface
    public void exit() { a.finish(); }

    @JavascriptInterface
    public void vibrate(int ms) {
        try {
            Vibrator v = (Vibrator) a.getSystemService(Context.VIBRATOR_SERVICE);
            if (v == null) return;
            // 3.36: lange Vibration = Zeit abgelaufen. Als Wecker gekennzeichnet, sonst schaltet „Vibration bei Berührung aus“ sie mit ab
            if (ms >= 300) v.vibrate(new long[]{0, ms}, -1, new android.media.AudioAttributes.Builder().setUsage(android.media.AudioAttributes.USAGE_ALARM).build());
            else v.vibrate((long) ms);
        } catch (Throwable t) { }
    }

    @JavascriptInterface
    public void speak(String s) {
        TextToSpeech tts = this.tts; // Bridge-Thread: close() kann gleichzeitig laufen
        if (tts == null) return;
        try {
            tts.setLanguage(Locale.GERMAN);
            tts.speak(s, TextToSpeech.QUEUE_FLUSH, null, "hg");
        } catch (Throwable t) { }
    }

    /** Training state from the web app (JSON). active:false ends the timer service. */
    @JavascriptInterface
    public void trainingState(String json) {
        try {
            JSONObject o = new JSONObject(json);
            boolean active = o.optBoolean("active", false);
            MainActivity.pipWanted = active && o.optBoolean("pip", true);
            if (!active || !o.optBoolean("notif", true)) {
                TimerService.stop(a.getApplicationContext());
                return;
            }
            if (!askedPermission && a instanceof MainActivity) {
                askedPermission = true;
                ((MainActivity) a).askNotificationPermission();
            }
            TimerService.update(a.getApplicationContext(), json);
        } catch (Throwable t) { }
    }

    /** true while the app is on screen (also in picture-in-picture). */
    @JavascriptInterface
    public boolean isVisible() { return MainActivity.visible; }

    /** true if the service already announced the end of the rest that ends at endTime. */
    @JavascriptInterface
    public boolean wasPlayed(String endTime) {
        try {
            long e = Long.parseLong(endTime);
            return e > 0 && Math.abs(TimerService.playedFor - e) < 1500;
        } catch (Throwable t) { return false; }
    }

    /** current rest end as seen by the service (changes with the +15 s action), "0" if none. */
    @JavascriptInterface
    public String restEnd() { return String.valueOf(TimerService.endTime); }

    /** Design colours from the web app: "#rrggbb" for status and navigation bar, lightIcons = dark icons for a light design. */
    @JavascriptInterface
    public void setSystemBars(String statusHex, String navHex, boolean lightIcons) {
        try {
            int status = parseColor(statusHex);
            int nav = navHex == null || navHex.length() == 0 ? status : parseColor(navHex);
            if (a instanceof MainActivity) ((MainActivity) a).setSystemBars(status, nav, lightIcons);
        } catch (Throwable t) { }
    }

    /** "#rrggbb" -> opaque ARGB int; throws on anything else. */
    static int parseColor(String s) {
        String h = s == null ? "" : s.trim();
        if (h.startsWith("#")) h = h.substring(1);
        if (h.length() != 6) throw new IllegalArgumentException("colour " + s);
        return 0xFF000000 | Integer.parseInt(h, 16);
    }

    /** Backup: writes the JSON to Download/<name> (MediaStore on Android 10+, system "save as" dialog below). Result: window.hgBackupSaved(ok, where). */
    @JavascriptInterface
    public void saveBackup(String json, String name) {
        if (a instanceof MainActivity) ((MainActivity) a).saveBackup(json, name);
    }

    /** Backup import: opens the system file picker; the text comes back via window.hgBackupLoaded(text|null). */
    @JavascriptInterface
    public void openBackup() {
        if (a instanceof MainActivity) ((MainActivity) a).openBackup();
    }

    /** 3.24: daily reminder "Handy weg". json = {on,h,m,title,text,ask}; returns Reminder.status(). ask=true asks once for the notification permission. */
    @JavascriptInterface
    public String setReminder(String json) {
        Context c = a.getApplicationContext();
        Reminder.save(c, json);
        Reminder.schedule(c);
        try {
            JSONObject o = new JSONObject(json);
            android.content.SharedPreferences sp = Reminder.prefs(c);
            JSONObject q = o.optJSONObject("mrem");
            JSONObject x = o.optJSONObject("hrem");
            boolean any = o.optBoolean("on", false) || (q != null && q.optBoolean("on", false)) || (x != null && x.optBoolean("on", false));
            if (any && o.optBoolean("ask", false) && !sp.getBoolean("remAsked", false) && a instanceof MainActivity) {
                sp.edit().putBoolean("remAsked", true).apply();
                ((MainActivity) a).askNotificationPermission();
            }
        } catch (Throwable t) { }
        return Reminder.status(c);
    }

    /** 3.26 B9: true = the web app is on the set screen of a running training and wants the volume-up key ("Satz erledigt"). */
    @JavascriptInterface
    public void setVolKey(boolean on) { MainActivity.volKey = on; }

    @JavascriptInterface
    public String reminderStatus() { return Reminder.status(a.getApplicationContext()); }

    /** Opens the system page for this app's notifications (fallback: app details). */
    @JavascriptInterface
    public void openNotificationSettings() {
        try {
            android.content.Intent i;
            if (android.os.Build.VERSION.SDK_INT >= 26) i = new android.content.Intent("android.settings.APP_NOTIFICATION_SETTINGS").putExtra("android.provider.extra.APP_PACKAGE", a.getPackageName());
            else i = new android.content.Intent("android.settings.APPLICATION_DETAILS_SETTINGS", android.net.Uri.parse("package:" + a.getPackageName()));
            a.startActivity(i);
        } catch (Throwable t) { }
    }

    /** Android 12+: page "Alarme & Erinnerungen" for exact alarms. */
    @JavascriptInterface
    public void openExactAlarmSettings() {
        try {
            if (android.os.Build.VERSION.SDK_INT >= 31)
                a.startActivity(new android.content.Intent("android.settings.REQUEST_SCHEDULE_EXACT_ALARM", android.net.Uri.parse("package:" + a.getPackageName())));
        } catch (Throwable t) { }
    }

    /** 3.24: Verlauf-Export teilen (WhatsApp, E-Mail, Claude …). false = nicht möglich, dann speichert die App in Downloads. */
    @JavascriptInterface
    public boolean shareFile(String text, String name, String mime) {
        return a instanceof MainActivity && ((MainActivity) a).shareFile(text, name, mime);
    }

    /** 3.24: Datei in Downloads speichern (Weg wie beim Backup), Ergebnis über window.hgBackupSaved. */
    @JavascriptInterface
    public void saveFile(String text, String name, String mime) {
        if (a instanceof MainActivity) ((MainActivity) a).saveFile(text, name, mime);
    }
    /** 3.28 (D4/D7): Datei als Base64 teilen (Monatsbericht PNG), gleicher Weg wie der Export. */
    @JavascriptInterface
    public boolean shareFileB64(String b64, String name, String mime) {
        try {
            byte[] d = android.util.Base64.decode(b64 == null ? "" : b64, android.util.Base64.DEFAULT);
            return d.length > 0 && d.length < 20 * 1024 * 1024 && a instanceof MainActivity && ((MainActivity) a).shareBytes(d, name, mime);
        } catch (Throwable t) { return false; }
    }

    /* ---- 3.34: Spiegeldatei des Datenstands (KeepFile), Nummern als Text ---- */
    @JavascriptInterface
    public void keep(String json, String nr) { try { MainActivity.stand(a).put(json, Long.parseLong(nr)); } catch (Throwable t) { } }
    @JavascriptInterface
    public String keepNr() { try { return String.valueOf(MainActivity.stand(a).nr()); } catch (Throwable t) { return "-1"; } }
    @JavascriptInterface
    public String keepText() { try { return MainActivity.stand(a).text(); } catch (Throwable t) { return ""; } }
    @JavascriptInterface
    public boolean keepFlush() { try { return MainActivity.stand(a).flush(2000); } catch (Throwable t) { return false; } }
    @JavascriptInterface
    public boolean keepDrop() { try { return MainActivity.stand(a).drop(); } catch (Throwable t) { return false; } }

    /** 3.28 (D1): Widget – offene „+1 Glas“-Tipps lesen (löscht nichts). */
    @JavascriptInterface
    public String widgetPull() { return WidgetProvider.pull(a.getApplicationContext()); }

    /** 3.28 (D1): Widget – Stand der App übernehmen, bestätigte Tipps (ack) löschen, Widget neu zeichnen. */
    @JavascriptInterface
    public void widgetPush(String json) { WidgetProvider.push(a.getApplicationContext(), json); }

    /** 3.28 (D5): Foto aufnehmen ("camera") oder aus der Galerie ("gallery"); Ergebnis über window.hgPhotoAdded. */
    @JavascriptInterface
    public void photoTake(String src) { if (a instanceof MainActivity) ((MainActivity) a).photoTake(src); }

    @JavascriptInterface
    public String photoList() { return Photos.list(a.getApplicationContext()); }

    @JavascriptInterface
    public String photoGet(String id, int max) { return Photos.get(a.getApplicationContext(), id, max); }

    @JavascriptInterface
    public boolean photoDelete(String id) { return Photos.delete(a.getApplicationContext(), id); }
}
