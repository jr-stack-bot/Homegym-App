/* Homegym 2.3 · 3.24 · 3.25 · 3.26 · 3.28 · 3.29 · 3.30 · 3.31 · @ Joschy */
package de.joschy.homegym;

import android.app.Activity;
import android.app.NotificationManager;
import android.app.PictureInPictureParams;
import android.content.ContentResolver;
import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Environment;
import android.provider.MediaStore;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import org.json.JSONObject;
import android.content.Context;
import android.content.res.Configuration;
import android.media.AudioManager;
import android.os.Build;
import android.os.Bundle;
import android.util.Rational;
import android.content.SharedPreferences;
import android.graphics.drawable.ColorDrawable;
import android.view.KeyEvent;
import android.view.View;
import android.webkit.ValueCallback;
import android.view.Window;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

public class MainActivity extends Activity {
    static volatile MainActivity inst;
    /** true while the activity is started (also true in picture-in-picture). */
    static volatile boolean visible;
    /** set by the web app: an active training is running and the mini window is enabled. */
    static volatile boolean pipWanted;
    /** 3.26 B9: set by the web app (Bridge.setVolKey) only while the set screen of a running training is shown. */
    static volatile boolean volKey;

    WebView web;
    private Bridge bridge;
    static final String PREFS = "homegym";
    static final int DEF_BAR = 0xFF03060B;
    static final int REQ_SAVE = 41, REQ_OPEN = 42, REQ_CAM = 43, REQ_GAL = 44;
    /** JSON waiting for the "save as" dialog (Android 7-9). */
    private String pendingBackup;
    /** true while the system file dialog is open: no picture-in-picture then. */
    private volatile boolean pickerOpen;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        inst = this;
        volKey = false;
        if (b == null) clearCapture(); // 3.29: Rest einer abgebrochenen Aufnahme; bei Wiederherstellung (b != null) kommt das Foto evtl. erst noch an
        try { Reminder.ensureDefaults(this); Reminder.schedule(this); } catch (Throwable t) { } // 3.25 C7: planen, bevor die Web-App läuft
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        Window w = getWindow();
        // 3.37: Bildschirm bleibt nur im Training an, die Web-App meldet das (Bridge.keepOn)
        // last design colours (saved by setSystemBars) -> no dark flash when the light design "Tag" is active
        SharedPreferences sp = getSharedPreferences(PREFS, MODE_PRIVATE);
        int status = sp.getInt("barStatus", DEF_BAR), nav = sp.getInt("barNav", DEF_BAR);
        boolean light = sp.getBoolean("barLight", false);
        w.setBackgroundDrawable(new ColorDrawable(status));
        web = new WebView(this);
        applyBars(status, nav, light);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        web.setWebViewClient(new WebViewClient() {
            /** 3.34: Android hat den Prozess der Webseite beendet (Speichermangel, Absturz). Ohne diese Methode stürzt die ganze App mit ab, samt Pausen-Timer. */
            @Override
            public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                if (v != web) { try { v.destroy(); } catch (Throwable t) { } return true; }
                if (!LinkLogic.reviveOk(android.os.SystemClock.elapsedRealtime())) return false;
                volKey = false;
                web = null;
                try { setContentView(new View(MainActivity.this)); v.destroy(); } catch (Throwable t) { }
                recreate(); // lädt die Seite neu; ein laufendes Training ist gespeichert und geht weiter
                return true;
            }
        });
        bridge = new Bridge(this);
        web.addJavascriptInterface(bridge, "Android");
        web.addJavascriptInterface(new LinkBridge(this), "AndroidLink"); // LINK 1/4: Auto-Backup, Health Connect, Live-Puls (LinkBridge.java, src/link.js)
        setContentView(web);
        web.loadUrl("file:///android_asset/index.html");
    }

    @Override
    protected void onStart() {
        super.onStart();
        visible = true;
        try {
            NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
            if (nm != null) nm.cancel(TimerService.AID);
        } catch (Throwable t) { }
        js("window.appResume&&window.appResume()");
    }

    private static KeepFile stand;
    /** 3.34: Spiegeldatei im noBackup-Ordner: nicht in der Android-Datensicherung, nicht in der Cloud. */
    static synchronized KeepFile stand(Context c) {
        if (stand == null) stand = new KeepFile(c.getApplicationContext().getNoBackupFilesDir());
        return stand;
    }

    @Override
    protected void onPause() {
        super.onPause();
        try { stand(this).flush(0); } catch (Throwable t) { } // 3.34: App verlassen -> sofort schreiben (eigener Thread)
    }

    @Override
    protected void onStop() {
        visible = false;
        try { stand(this).flush(0); } catch (Throwable t) { }
        super.onStop();
    }

    @Override
    protected void onDestroy() {
        if (isFinishing()) try { HeartRate.stop(getApplicationContext()); } catch (Throwable t) { } // LINK 2/4: App wirklich beendet -> Pulsmesser trennen (nicht bei Drehung/Neustart der Activity)
        if (inst == this) inst = null;
        // 3.30: WebView und Sprachausgabe wirklich beenden – sonst laufen die Timer der alten Seite nach "Beenden" weiter,
        // solange der Prozess lebt (Dienst), und beim nächsten Start gäbe es zwei Web-Apps auf demselben Speicher.
        final WebView old = web;
        web = null;
        if (old != null) {
            try { setContentView(new View(this)); old.removeJavascriptInterface("Android"); old.removeJavascriptInterface("AndroidLink"); old.destroy(); } catch (Throwable t) { }
        }
        if (bridge != null) { bridge.close(); bridge = null; }
        super.onDestroy();
    }

    /** 3.26 B9: volume-up = "Satz erledigt" (last set: "Passend") while volKey is set; one press = one action (key repeats are swallowed).
     *  If the web app does not use the press (not on the set screen any more), the volume is raised as usual. Volume-down is never touched. */
    @Override
    public boolean dispatchKeyEvent(KeyEvent e) {
        if (volKey && web != null && e.getKeyCode() == KeyEvent.KEYCODE_VOLUME_UP) {
            if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount() == 0) {
                try {
                    web.evaluateJavascript("(window.hgVolKey&&window.hgVolKey('up'))?'1':'0'", new ValueCallback<String>() {
                        public void onReceiveValue(String v) {
                            if (v == null || !v.contains("1")) volumeUp();
                        }
                    });
                } catch (Throwable t) { volumeUp(); }
            }
            return true;
        }
        return super.dispatchKeyEvent(e);
    }

    void volumeUp() {
        try {
            AudioManager am = (AudioManager) getSystemService(Context.AUDIO_SERVICE);
            if (am != null) am.adjustStreamVolume(AudioManager.STREAM_MUSIC, AudioManager.ADJUST_RAISE, AudioManager.FLAG_SHOW_UI);
        } catch (Throwable t) { }
    }

    @Override
    public void onBackPressed() {
        js("window.appBack&&window.appBack()");
    }

    @Override
    protected void onUserLeaveHint() {
        super.onUserLeaveHint();
        if (pipWanted && !pickerOpen && Build.VERSION.SDK_INT >= 26) {
            try {
                PictureInPictureParams p = new PictureInPictureParams.Builder()
                        .setAspectRatio(new Rational(3, 4)).build();
                enterPictureInPictureMode(p);
            } catch (Throwable t) { }
        }
    }

    @Override
    public void onPictureInPictureModeChanged(boolean inPip, Configuration cfg) {
        super.onPictureInPictureModeChanged(inPip, cfg);
        js("window.appPip&&window.appPip(" + (inPip ? "true" : "false") + ")");
    }

    void js(final String code) {
        final WebView w = web;
        if (w == null) return;
        w.post(new Runnable() {
            public void run() {
                try { w.evaluateJavascript(code, null); } catch (Throwable t) { }
            }
        });
    }

    /** Status bar, navigation bar and WebView background in the colours of the active design. UI thread only. */
    void applyBars(int status, int nav, boolean light) {
        Window w = getWindow();
        try {
            w.setStatusBarColor(status);
            w.setNavigationBarColor(nav);
            w.setBackgroundDrawable(new ColorDrawable(status));
        } catch (Throwable t) { }
        if (web != null) web.setBackgroundColor(status);
        if (Build.VERSION.SDK_INT >= 23) {
            try {
                View d = w.getDecorView();
                int f = d.getSystemUiVisibility();
                f = light ? (f | View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR) : (f & ~View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR);
                if (Build.VERSION.SDK_INT >= 26) {
                    f = light ? (f | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR) : (f & ~View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
                }
                d.setSystemUiVisibility(f);
            } catch (Throwable t) { }
        }
    }

    /** Called from the web app (Bridge.setSystemBars): apply on the UI thread and remember for the next start. */
    void setSystemBars(final int status, final int nav, final boolean light) {
        try {
            getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                    .putInt("barStatus", status).putInt("barNav", nav).putBoolean("barLight", light).apply();
        } catch (Throwable t) { }
        runOnUiThread(new Runnable() {
            public void run() { applyBars(status, nav, light); }
        });
    }

    void askNotificationPermission() {
        if (Build.VERSION.SDK_INT >= 33) {
            runOnUiThread(new Runnable() {
                public void run() {
                    try {
                        if (checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) {
                            pickerOpen = true; // 3.36: die Frage selbst darf nicht das Mini-Fenster öffnen
                            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 7);
                        }
                    } catch (Throwable t) { pickerOpen = false; }
                }
            });
        }
    }

    /** 3.24: Verlauf-Export über das Android-Teilen-Menü. Datei im Cache, Zugriff nur über ExportProvider mit befristeter Leseberechtigung. */
    boolean shareFile(String text, String rawName, String mime) {
        try { return shareBytes(text.getBytes("UTF-8"), rawName, mime); } catch (Throwable t) { return false; }
    }

    /** 3.28: gleicher Weg für Bilder (Monatsbericht PNG) und Kalender (ICS). */
    boolean shareBytes(byte[] data, String rawName, String mime) {
        try {
            String name = ExportProvider.safeName(rawName);
            java.io.File d = new java.io.File(getCacheDir(), "export");
            if (!d.isDirectory() && !d.mkdirs()) return false;
            java.io.File[] old = d.listFiles();
            if (old != null) for (java.io.File f : old) if (!f.getName().equals(name)) f.delete();
            java.io.FileOutputStream os = new java.io.FileOutputStream(new java.io.File(d, name));
            try { os.write(data); } finally { os.close(); }
            final Uri uri = Uri.parse("content://" + ExportProvider.AUTH + "/" + name);
            final Intent i = new Intent(Intent.ACTION_SEND);
            i.setType(mime == null || mime.length() == 0 ? "application/json" : mime);
            i.putExtra(Intent.EXTRA_STREAM, uri);
            i.putExtra(Intent.EXTRA_SUBJECT, (name.startsWith("homegym-verlauf") ? "Homegym-Verlauf " : "Homegym ") + name);
            i.setClipData(android.content.ClipData.newRawUri(name, uri));
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            runOnUiThread(new Runnable() {
                public void run() {
                    try { startActivity(Intent.createChooser(i, name.startsWith("homegym-verlauf") ? "Verlauf teilen" : "Teilen")); }
                    catch (Throwable t) { js("window.hgShareFailed&&window.hgShareFailed()"); }
                }
            });
            return true;
        } catch (Throwable t) { return false; }
    }

    /* ================= Backup (no storage permission needed on API 24-34) ================= */
    void saveBackup(final String json, final String rawName) { saveFile(json, rawName, "application/json"); }

    /** 3.24: same way as the backup, with a MIME type (Verlauf-Export als JSON oder CSV). */
    void saveFile(final String json, final String rawName, final String rawMime) {
        final String name = (rawName == null || rawName.length() == 0) ? "homegym-backup.json" : rawName;
        final String mime = (rawMime == null || rawMime.length() == 0) ? "application/json" : rawMime;
        if (Build.VERSION.SDK_INT >= 29) {
            new Thread(new Runnable() {
                public void run() {
                    try {
                        backupDone(true, writeDownloads(name, json, mime));
                    } catch (Throwable t) {
                        backupDone(false, "Datei konnte nicht geschrieben werden");
                    }
                }
            }).start();
            return;
        }
        // Android 7-9: public Downloads would need WRITE_EXTERNAL_STORAGE -> use the system "save as" dialog instead
        runOnUiThread(new Runnable() {
            public void run() {
                try {
                    pendingBackup = json;
                    Intent i = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    i.setType(mime);
                    i.putExtra(Intent.EXTRA_TITLE, name);
                    pickerOpen = true;
                    startActivityForResult(i, REQ_SAVE);
                } catch (Throwable t) {
                    pickerOpen = false;
                    pendingBackup = null;
                    backupDone(false, "Kein Dateidialog verfügbar");
                }
            }
        });
    }

    /** Android 10+: MediaStore Downloads, overwrites our own earlier backup with the same name. */
    private String writeDownloads(String name, String json, String mime) throws Exception {
        ContentResolver cr = getContentResolver();
        Uri coll = MediaStore.Downloads.EXTERNAL_CONTENT_URI;
        String dir = Environment.DIRECTORY_DOWNLOADS + "/";
        Uri uri = null;
        Cursor c = null;
        try {
            c = cr.query(coll, new String[]{MediaStore.MediaColumns._ID},
                    MediaStore.MediaColumns.DISPLAY_NAME + "=? AND " + MediaStore.MediaColumns.RELATIVE_PATH + "=?",
                    new String[]{name, dir}, null);
            if (c != null && c.moveToFirst()) uri = ContentUris.withAppendedId(coll, c.getLong(0));
        } catch (Throwable t) {
            uri = null;
        } finally {
            if (c != null) c.close();
        }
        boolean fresh = uri == null;
        if (fresh) {
            ContentValues v = new ContentValues();
            v.put(MediaStore.MediaColumns.DISPLAY_NAME, name);
            v.put(MediaStore.MediaColumns.MIME_TYPE, mime);
            v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
            v.put(MediaStore.MediaColumns.IS_PENDING, 1);
            uri = cr.insert(coll, v);
            if (uri == null) throw new Exception("insert failed");
        }
        try {
            writeUri(uri, json);
            if (fresh) {
                ContentValues v = new ContentValues();
                v.put(MediaStore.MediaColumns.IS_PENDING, 0);
                cr.update(uri, v, null, null);
            }
        } catch (Exception e) {
            if (fresh) try { cr.delete(uri, null, null); } catch (Throwable t) { } // 3.34: keine halbe Datei liegen lassen
            throw e;
        }
        return "Downloads/" + shownName(cr, uri, name);
    }

    /** 3.34: Android hängt „ (1)“ an, wenn es den Namen schon gibt (z. B. aus einer früheren Installation). Gemeldet wird der echte Name. */
    private static String shownName(ContentResolver cr, Uri uri, String name) {
        Cursor c = null;
        try {
            c = cr.query(uri, new String[]{MediaStore.MediaColumns.DISPLAY_NAME}, null, null, null);
            if (c != null && c.moveToFirst() && c.getString(0) != null) return c.getString(0);
        } catch (Throwable t) { } finally { if (c != null) c.close(); }
        return name;
    }

    private void writeUri(Uri uri, String text) throws Exception {
        OutputStream os = null;
        try {
            try { os = getContentResolver().openOutputStream(uri, "wt"); } catch (Throwable t) { os = null; }
            if (os == null) os = getContentResolver().openOutputStream(uri, "w");
            if (os == null) throw new Exception("no stream");
            os.write(text.getBytes("UTF-8"));
            os.flush();
        } finally {
            if (os != null) try { os.close(); } catch (Throwable t) { }
        }
    }

    void openBackup() {
        runOnUiThread(new Runnable() {
            public void run() {
                try {
                    Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    i.setType("*/*");
                    i.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/json", "text/plain", "application/octet-stream"});
                    pickerOpen = true;
                    startActivityForResult(i, REQ_OPEN);
                } catch (Throwable t) {
                    pickerOpen = false;
                    js("window.hgBackupLoaded&&window.hgBackupLoaded(null)");
                }
            }
        });
    }

    /** 3.28 (D5): Foto aufnehmen (Kamera-App, ohne CAMERA-Berechtigung, Ausgabe in eine befristet beschreibbare Cache-Datei)
     *  oder aus der Galerie wählen (ohne Speicher-Berechtigung). Ergebnis: window.hgPhotoAdded(meta|null, fehler|null). */
    void photoTake(final String src) {
        runOnUiThread(new Runnable() {
            public void run() {
                boolean cam = "camera".equals(src);
                try {
                    Intent i;
                    if (cam) {
                        java.io.File d = new java.io.File(getCacheDir(), "capture");
                        if (!d.isDirectory()) d.mkdirs();
                        new java.io.File(d, ExportProvider.CAP_NAME).delete();
                        Uri u = Uri.parse("content://" + ExportProvider.AUTH + "/capture/" + ExportProvider.CAP_NAME);
                        i = new Intent(MediaStore.ACTION_IMAGE_CAPTURE);
                        i.putExtra(MediaStore.EXTRA_OUTPUT, u);
                        i.setClipData(android.content.ClipData.newRawUri("capture", u));
                        i.addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION | Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    } else {
                        i = new Intent(Intent.ACTION_GET_CONTENT);
                        i.addCategory(Intent.CATEGORY_OPENABLE);
                        i.setType("image/*");
                    }
                    pickerOpen = true;
                    startActivityForResult(i, cam ? REQ_CAM : REQ_GAL);
                } catch (Throwable t) {
                    pickerOpen = false;
                    js("window.hgPhotoAdded&&window.hgPhotoAdded(null," + jsString(cam ? "Keine Kamera-App gefunden" : "Keine Galerie gefunden") + ")");
                }
            }
        });
    }

    /** 3.29: Zwischendatei der Kamera-App löschen (Abbruch, App-Start). */
    private void clearCapture() {
        try { new java.io.File(new java.io.File(getCacheDir(), "capture"), ExportProvider.CAP_NAME).delete(); } catch (Throwable t) { }
    }

    private void photoResult(final int req, final int res, final Uri uri) {
        if (res != RESULT_OK) {
            if (req == REQ_CAM) clearCapture(); // 3.29: auch beim Abbruch keine (halbe) Aufnahme im Cache lassen
            js("window.hgPhotoAdded&&window.hgPhotoAdded(null,null)");
            return;
        }
        new Thread(new Runnable() {
            public void run() {
                String arg = "null", err = "null";
                try {
                    String m = req == REQ_CAM ? Photos.importFile(MainActivity.this, new java.io.File(new java.io.File(getCacheDir(), "capture"), ExportProvider.CAP_NAME))
                            : Photos.importUri(MainActivity.this, uri);
                    arg = jsString(m);
                } catch (Throwable t) {
                    String msg = t.getMessage();
                    err = jsString(msg != null && msg.length() < 120 && !msg.contains("/") ? msg : "Das Foto konnte nicht gespeichert werden.");
                }
                js("window.hgPhotoAdded&&window.hgPhotoAdded(" + arg + "," + err + ")");
            }
        }).start();
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        pickerOpen = false;
        if (LinkBridge.onResult(this, req, res, data)) return; // LINK 3/4
        final Uri uri = (res == RESULT_OK && data != null) ? data.getData() : null;
        if (req == REQ_CAM || req == REQ_GAL) { if (req == REQ_GAL && uri == null) res = RESULT_CANCELED; photoResult(req, res, uri); return; }
        if (req == REQ_SAVE) {
            final String json = pendingBackup;
            pendingBackup = null;
            if (uri == null || json == null) { backupDone(false, "abgebrochen"); return; }
            new Thread(new Runnable() {
                public void run() {
                    try {
                        writeUri(uri, json);
                        String n = uri.getLastPathSegment();
                        backupDone(true, n != null && n.length() < 80 ? n : "homegym-backup.json");
                    } catch (Throwable t) {
                        backupDone(false, "Datei konnte nicht geschrieben werden");
                    }
                }
            }).start();
        } else if (req == REQ_OPEN) {
            if (uri == null) { js("window.hgBackupLoaded&&window.hgBackupLoaded(null)"); return; }
            new Thread(new Runnable() {
                public void run() {
                    String arg = "null";
                    String err = "null";
                    InputStream in = null;
                    try {
                        in = getContentResolver().openInputStream(uri);
                        if (in == null) throw new Exception("no stream");
                        ByteArrayOutputStream bo = new ByteArrayOutputStream();
                        byte[] buf = new byte[16384];
                        int n, total = 0;
                        while (in != null && (n = in.read(buf)) > 0) {
                            total += n;
                            if (total > 30 * 1024 * 1024) throw new Exception("too big");
                            bo.write(buf, 0, n);
                        }
                        arg = jsString(new String(bo.toByteArray(), "UTF-8"));
                    } catch (Throwable t) {
                        arg = "null";
                        err = jsString("Datei konnte nicht gelesen werden");
                    } finally {
                        if (in != null) try { in.close(); } catch (Throwable t) { }
                    }
                    js("window.hgBackupLoaded&&window.hgBackupLoaded(" + arg + "," + err + ")");
                }
            }).start();
        }
    }

    /* LINK 4/4 (@ Joschy): Systemseiten und Berechtigungs-Fragen für LinkBridge; währenddessen kein Mini-Fenster (pickerOpen). */
    /** Öffnet die erste Seite, die es gibt. req 0 = ohne Ergebnis. */
    void linkStart(final int req, final Intent... pages) {
        runOnUiThread(new Runnable() {
            public void run() {
                for (Intent i : pages) {
                    try {
                        pickerOpen = req != 0;
                        if (req != 0) startActivityForResult(i, req); else startActivity(i);
                        return;
                    } catch (Throwable t) { pickerOpen = false; }
                }
                LinkBridge.emit("noPage", "{}");
            }
        });
    }
    void linkAsk(final int req, final String[] perms) {
        runOnUiThread(new Runnable() {
            public void run() {
                try { pickerOpen = true; requestPermissions(perms, req); } catch (Throwable t) { pickerOpen = false; LinkBridge.onAsked(MainActivity.this, req); }
            }
        });
    }
    @Override
    public void onRequestPermissionsResult(int req, String[] perms, int[] res) {
        super.onRequestPermissionsResult(req, perms, res);
        if (req == 7) pickerOpen = false;
        if (req == LinkBridge.ASK_HC || req == LinkBridge.ASK_BLE) { pickerOpen = false; LinkBridge.onAsked(this, req); }
    }

    private void backupDone(boolean ok, String where) {
        js("window.hgBackupSaved&&window.hgBackupSaved(" + (ok ? "true" : "false") + "," + jsString(where) + ")");
    }

    /** JSON string literal that is also a safe JS literal (line separators escaped for older WebViews). */
    static String jsString(String s) {
        return JSONObject.quote(s == null ? "" : s).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029");
    }
}
