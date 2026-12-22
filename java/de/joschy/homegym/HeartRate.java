/* Homegym · Live-Puls über den Bluetooth-Standarddienst „Herzfrequenz“ (0x180D/0x2A37): Smartband mit Puls-Übertragung oder Brustgurt · @ Joschy */
package de.joschy.homegym;

import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattDescriptor;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.bluetooth.le.BluetoothLeScanner;
import android.bluetooth.le.ScanCallback;
import android.bluetooth.le.ScanFilter;
import android.bluetooth.le.ScanResult;
import android.bluetooth.le.ScanSettings;
import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.ParcelUuid;
import android.os.SystemClock;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.UUID;
import org.json.JSONArray;
import org.json.JSONObject;

/** Ein Empfänger für die ganze App, ohne Verweis auf die Activity (übersteht Drehung und Neustart der Activity). Alle Bluetooth-Schritte laufen auf einem eigenen Thread;
 *  Fehler, Abbrüche und „außer Reichweite“ führen zu einem neuen Versuch mit wachsendem Abstand, solange das Training läuft. Gemerkt wird das Gerät nur auf dem Handy
 *  (SharedPreferences), nie in der Backup-Datei. Die Aufzeichnung des laufenden Trainings liegt zusätzlich als Datei im App-Speicher (überlebt einen App-Neustart). */
final class HeartRate {
    private HeartRate() { }
    static final UUID SVC = UUID.fromString("0000180d-0000-1000-8000-00805f9b34fb"), CHR = UUID.fromString("00002a37-0000-1000-8000-00805f9b34fb"), CCC = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    static final String P_SCAN = "android.permission.BLUETOOTH_SCAN", P_CONN = "android.permission.BLUETOOTH_CONNECT";
    static final long T_CONNECT = 15000, T_FIND = 10000, T_UI = 25000, T_SILENT = 45000, T_IDLE = 3 * 3600000L;
    private static final int CAP = 30000;

    private static Handler hd;
    private static synchronized Handler h() {
        if (hd == null) { HandlerThread t = new HandlerThread("hg-puls"); t.start(); hd = new Handler(t.getLooper()); }
        return hd;
    }

    private static final Object LOCK = new Object();
    /* Aufzeichnung (unter LOCK) */
    private static long[] ts = new long[2048];
    private static int[] bs = new int[2048];
    private static int cnt;
    private static String key = "";
    /* Anzeige */
    private static volatile String state = "off"; // off | conn | on | wait | bt | perm
    private static volatile int bpm;
    private static volatile long bpmAt, polled;
    private static volatile boolean noContact, uiScan, want;
    private static volatile String uiErr = "";
    /* nur auf dem Puls-Thread */
    private static BluetoothGatt gatt;
    private static int tries;
    private static long packetAt, savedAt;
    private static ScanCallback scan;
    private static final class Found { BluetoothDevice dev; String name; int rssi; }
    private static final ArrayList<Found> found = new ArrayList<Found>(); // unter LOCK

    static boolean available(Context c) {
        return Build.VERSION.SDK_INT >= 31 && c.getPackageManager().hasSystemFeature(PackageManager.FEATURE_BLUETOOTH_LE); // vor Android 12 bräuchte die Suche den Standort
    }
    static boolean allowed(Context c) { return c.checkSelfPermission(P_SCAN) == 0 && c.checkSelfPermission(P_CONN) == 0; }
    private static BluetoothAdapter adapter(Context c) {
        BluetoothManager m = (BluetoothManager) c.getSystemService(Context.BLUETOOTH_SERVICE);
        return m == null ? null : m.getAdapter();
    }
    private static boolean btOn(Context c) { try { BluetoothAdapter a = adapter(c); return a != null && a.isEnabled(); } catch (Throwable t) { return false; } }
    private static SharedPreferences prefs(Context c) { return AutoBackup.prefs(c); }

    /** {"av","perm","bt","name","st","bpm","age","nc","scan","err","found":[{"i","n","r"}]} – ohne Geräteadressen. */
    static String status(Context c) {
        polled = SystemClock.elapsedRealtime();
        try {
            JSONObject o = new JSONObject();
            boolean av = available(c);
            o.put("av", av);
            if (!av) return o.toString();
            o.put("perm", allowed(c)).put("bt", btOn(c)).put("name", prefs(c).getString("hrName", "")).put("paired", prefs(c).contains("hrAddr")).put("st", state)
                    .put("bpm", bpm).put("age", bpmAt == 0 ? -1 : SystemClock.elapsedRealtime() - bpmAt).put("nc", noContact).put("scan", uiScan).put("err", uiErr);
            if (uiScan || scanHas()) {
                JSONArray a = new JSONArray();
                synchronized (LOCK) { for (int i = 0; i < found.size(); i++) a.put(new JSONObject().put("i", i).put("n", found.get(i).name).put("r", found.get(i).rssi)); }
                o.put("found", a);
            }
            return o.toString();
        } catch (Throwable t) { return "{\"av\":false}"; }
    }
    private static boolean scanHas() { synchronized (LOCK) { return !found.isEmpty(); } }

    /* ---------------- Suche in den Einstellungen ---------------- */
    static void uiScan(final Context c, final boolean on) {
        h().post(new Runnable() { public void run() {
            h().removeCallbacks(uiEnd);
            if (on || uiScan) { h().removeCallbacks(timeout); stopScan(c); }
            uiScan = false;
            if (!on) { synchronized (LOCK) { found.clear(); } return; }
            want = false; close(); state = "off";
            synchronized (LOCK) { found.clear(); }
            uiErr = "";
            if (!allowed(c)) { uiErr = "perm"; return; }
            if (!btOn(c)) { uiErr = "bt"; return; }
            app = c;
            uiScan = startScan(c, new ScanCallback() {
                @Override public void onScanResult(int type, ScanResult r) { add(r); }
                @Override public void onScanFailed(int code) {
                    final ScanCallback me = this;
                    h().post(new Runnable() { public void run() { if (scan == me) { scan = null; uiErr = "scan"; uiScan = false; h().removeCallbacks(uiEnd); } } }); // „scan“ freigeben, sonst käme keine Verbindung mehr zustande
                }
            });
            if (!uiScan) uiErr = "scan"; else h().postDelayed(uiEnd, T_UI);
        } });
    }
    private static final Runnable uiEnd = new Runnable() { public void run() { stopScan(app); uiScan = false; } };
    private static volatile Context app;

    private static String nameOf(ScanResult r) {
        String n = r.getScanRecord() == null ? null : r.getScanRecord().getDeviceName();
        try { if (n == null || n.length() == 0) n = r.getDevice().getName(); } catch (SecurityException e) { }
        return n == null || n.length() == 0 ? "Pulsmesser" : n;
    }
    private static void add(ScanResult r) {
        String n = nameOf(r);
        synchronized (LOCK) {
            for (Found f : found) if (f.dev.getAddress().equals(r.getDevice().getAddress())) { f.rssi = r.getRssi(); if (!"Pulsmesser".equals(n)) f.name = n; return; }
            if (found.size() >= 12) return;
            Found f = new Found(); f.dev = r.getDevice(); f.name = n; f.rssi = r.getRssi();
            found.add(f); // Reihenfolge bleibt fest, damit die Liste beim Antippen nicht springt
        }
    }
    static boolean pair(Context c, int i) {
        Found f;
        synchronized (LOCK) { if (i < 0 || i >= found.size()) return false; f = found.get(i); }
        prefs(c).edit().putString("hrAddr", f.dev.getAddress()).putString("hrName", f.name).commit();
        uiScan(c, false);
        return true;
    }
    static void forget(Context c) { prefs(c).edit().remove("hrAddr").remove("hrName").commit(); stop(c); }

    private static boolean startScan(Context c, ScanCallback cb) {
        try {
            BluetoothLeScanner s = adapter(c).getBluetoothLeScanner();
            if (s == null) return false;
            s.startScan(Collections.singletonList(new ScanFilter.Builder().setServiceUuid(new ParcelUuid(SVC)).build()), new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(), cb);
            scan = cb;
            return true;
        } catch (Throwable t) { return false; }
    }
    private static void stopScan(Context c) {
        ScanCallback cb = scan; scan = null;
        if (cb == null || c == null) return;
        try { BluetoothLeScanner s = adapter(c).getBluetoothLeScanner(); if (s != null) s.stopScan(cb); } catch (Throwable t) { }
    }

    /* ---------------- Verbindung ---------------- */
    /** key = Kennung des Trainings (Aufzeichnung), "" = nur anzeigen (Test in den Einstellungen). Mehrfach aufrufen ist unschädlich. */
    static void start(final Context c, final String k) {
        polled = SystemClock.elapsedRealtime();
        h().post(new Runnable() { public void run() {
            app = c;
            if (!available(c) || !prefs(c).contains("hrAddr")) return;
            boolean same;
            synchronized (LOCK) { same = key.equals(k); }
            if (!same) { flush(); load(k); }
            if (uiScan) { h().removeCallbacks(uiEnd); stopScan(c); uiScan = false; }
            if (want) return;
            want = true; tries = 0; bpm = 0; bpmAt = 0; noContact = false;
            h().removeCallbacks(watch); h().postDelayed(watch, 5000);
            connect();
        } });
    }
    static void stop(final Context c) {
        h().post(new Runnable() { public void run() {
            want = false;
            h().removeCallbacks(retry); h().removeCallbacks(watch); h().removeCallbacks(timeout);
            if (!uiScan) stopScan(c);
            close(); state = "off"; bpm = 0; bpmAt = 0;
            flush();
        } });
    }

    private static final Runnable retry = new Runnable() { public void run() { connect(); } };
    private static final Runnable timeout = new Runnable() { public void run() { stopScan(app); fail(); } };
    private static final Runnable watch = new Runnable() { public void run() {
        if (!want) return;
        long now = SystemClock.elapsedRealtime();
        if (now - polled > T_IDLE) { stop(app); return; } // niemand schaut mehr zu: nie endlos verbunden bleiben
        if (gatt != null && "on".equals(state) && now - packetAt > T_SILENT) fail();
        h().postDelayed(this, 5000);
    } };

    private static void connect() {
        h().removeCallbacks(retry);
        if (!want || gatt != null || scan != null) return;
        final Context c = app;
        if (!allowed(c)) { state = "perm"; again(); return; }
        if (!btOn(c)) { state = "bt"; again(); return; }
        final String addr = prefs(c).getString("hrAddr", null), name = prefs(c).getString("hrName", "");
        if (addr == null) { stop(c); return; }
        state = "conn";
        h().removeCallbacks(timeout);
        if (tries % 2 == 0) { // direkt über die gemerkte Adresse
            try { open(adapter(c).getRemoteDevice(addr)); } catch (Throwable t) { fail(); }
            return;
        }
        // sonst suchen: manche Bänder wechseln ihre Adresse, der Name bleibt
        boolean ok = startScan(c, new ScanCallback() {
            @Override public void onScanResult(int type, final ScanResult r) {
                h().post(new Runnable() { public void run() {
                    if (scan == null || !want || gatt != null || uiScan) return;
                    String a = r.getDevice().getAddress();
                    if (!a.equals(addr) && ("Pulsmesser".equals(name) || !name.equals(nameOf(r)))) return;
                    stopScan(c); h().removeCallbacks(timeout);
                    if (!a.equals(addr)) prefs(c).edit().putString("hrAddr", a).apply();
                    open(r.getDevice());
                } });
            }
            @Override public void onScanFailed(int code) { h().post(new Runnable() { public void run() { if (scan != null && !uiScan) { scan = null; fail(); } } }); }
        });
        if (ok) h().postDelayed(timeout, T_FIND); else fail();
    }
    private static void open(BluetoothDevice d) {
        try { gatt = d.connectGatt(app, false, new Cb(), BluetoothDevice.TRANSPORT_LE); } catch (Throwable t) { gatt = null; }
        if (gatt == null) { fail(); return; }
        h().removeCallbacks(timeout);
        h().postDelayed(timeout, T_CONNECT);
    }
    private static void fail() {
        h().removeCallbacks(timeout);
        close();
        if (!want) return;
        state = "wait";
        again();
    }
    private static void again() { tries++; h().removeCallbacks(retry); h().postDelayed(retry, LinkLogic.backoff(tries)); }
    private static void close() {
        BluetoothGatt g = gatt; gatt = null;
        if (g != null) { try { g.disconnect(); } catch (Throwable t) { } try { g.close(); } catch (Throwable t) { } }
    }

    private static final class Cb extends BluetoothGattCallback {
        @Override public void onConnectionStateChange(final BluetoothGatt g, final int status, final int st) {
            h().post(new Runnable() { public void run() {
                if (g != gatt) { try { g.close(); } catch (Throwable t) { } return; }
                if (st == BluetoothProfile.STATE_CONNECTED && status == BluetoothGatt.GATT_SUCCESS) { try { if (!g.discoverServices()) fail(); } catch (Throwable t) { fail(); } }
                else if (st == BluetoothProfile.STATE_DISCONNECTED || status != BluetoothGatt.GATT_SUCCESS) fail();
            } });
        }
        @Override public void onServicesDiscovered(final BluetoothGatt g, final int status) {
            h().post(new Runnable() { public void run() {
                if (g != gatt) return;
                try {
                    BluetoothGattService s = g.getService(SVC);
                    BluetoothGattCharacteristic x = s == null ? null : s.getCharacteristic(CHR);
                    BluetoothGattDescriptor d = x == null ? null : x.getDescriptor(CCC);
                    if (d == null || !g.setCharacteristicNotification(x, true)) { fail(); return; }
                    boolean ok;
                    if (Build.VERSION.SDK_INT >= 33) ok = g.writeDescriptor(d, BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE) == 0;
                    else { d.setValue(BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE); ok = g.writeDescriptor(d); }
                    if (!ok) fail();
                } catch (Throwable t) { fail(); }
            } });
        }
        @Override public void onDescriptorWrite(final BluetoothGatt g, BluetoothGattDescriptor d, final int status) {
            h().post(new Runnable() { public void run() {
                if (g != gatt) return;
                if (status != BluetoothGatt.GATT_SUCCESS) { fail(); return; }
                h().removeCallbacks(timeout);
                state = "on"; packetAt = SystemClock.elapsedRealtime();
            } });
        }
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic x) { packet(g, x.getValue()); } // bis Android 12
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic x, byte[] v) { packet(g, v); }
        private void packet(final BluetoothGatt g, byte[] v) {
            final int b = LinkLogic.parseHr(v);
            final long t = System.currentTimeMillis();
            h().post(new Runnable() { public void run() {
                if (g != gatt || !want) return;
                packetAt = SystemClock.elapsedRealtime(); tries = 0;
                noContact = b == LinkLogic.HR_NOCONTACT;
                if (b <= 0) return;
                bpm = b; bpmAt = packetAt;
                record(t, b);
            } });
        }
    }

    /* ---------------- Aufzeichnung ---------------- */
    private static void record(long t, int b) {
        synchronized (LOCK) {
            if (key.length() == 0 || cnt >= CAP || (cnt > 0 && t - ts[cnt - 1] < 900 && t >= ts[cnt - 1])) return; // höchstens ein Wert pro Sekunde
            if (cnt == ts.length) { ts = java.util.Arrays.copyOf(ts, cnt * 2); bs = java.util.Arrays.copyOf(bs, cnt * 2); }
            ts[cnt] = t; bs[cnt++] = b;
        }
        if (SystemClock.elapsedRealtime() - savedAt > 30000) flush();
    }
    /** Kraft („t…“) und Kampf („k…“) getrennt: ein unterbrochenes Training behält seine Werte, auch wenn dazwischen gekämpft wird. */
    private static File file(String k) { return new File(app.getNoBackupFilesDir(), "puls_" + (k.startsWith("k") ? "k" : "t") + ".txt"); }
    private static void flush() {
        savedAt = SystemClock.elapsedRealtime();
        StringBuilder o; String k;
        synchronized (LOCK) {
            if (app == null || key.length() == 0 || cnt == 0) return;
            k = key;
            o = new StringBuilder(cnt * 18).append(key).append('\n');
            for (int i = 0; i < cnt; i++) o.append(ts[i]).append(' ').append(bs[i]).append('\n');
        }
        try {
            File f = file(k), n = new File(f.getPath() + ".neu");
            FileOutputStream os = new FileOutputStream(n);
            try { os.write(o.toString().getBytes("UTF-8")); } finally { os.close(); }
            if (!n.renameTo(f)) n.delete();
        } catch (Throwable t) { }
    }
    private static void load(String k) {
        long[][] r = read(k);
        synchronized (LOCK) {
            key = k; cnt = 0;
            if (r != null) { cnt = r[0].length; ts = java.util.Arrays.copyOf(r[0], Math.max(2048, cnt)); bs = new int[ts.length]; for (int i = 0; i < cnt; i++) bs[i] = (int) r[1][i]; }
        }
    }
    /** gesicherte Aufzeichnung dieses Trainings: {Zeiten, Werte} oder null */
    private static long[][] read(String k) {
        if (k == null || k.length() == 0) return null;
        try {
            File f = file(k);
            if (!f.isFile()) return null;
            BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(f), "UTF-8"));
            try { return LinkLogic.readRec(r, k, CAP); } finally { r.close(); }
        } catch (Throwable t) { return null; }
    }
    /** Zusammenfassung des Trainings, "" ohne Werte. Wurde die App auf dem Abschluss-Bildschirm neu gestartet, zählt die gesicherte Datei. */
    static String finish(Context c, String k, long from, long to, int max) {
        long[] t = null; int[] b = null;
        if (k == null || k.length() == 0) return "";
        synchronized (LOCK) {
            if (app == null) app = c;
            if (k.equals(key) && cnt > 0) { t = java.util.Arrays.copyOf(ts, cnt); b = java.util.Arrays.copyOf(bs, cnt); }
        }
        if (t == null) {
            long[][] r = read(k);
            if (r == null) return "";
            t = r[0]; b = new int[t.length];
            for (int i = 0; i < b.length; i++) b[i] = (int) r[1][i];
        }
        return LinkLogic.pulse(t, b, t.length, from, to, max, 10000);
    }
    /** Aufzeichnung löschen (gespeichert oder verworfen). */
    static void clear(final Context c) {
        h().post(new Runnable() { public void run() {
            app = c;
            String k;
            synchronized (LOCK) { k = key; key = ""; cnt = 0; }
            if (k.length() > 0) try { file(k).delete(); } catch (Throwable t) { }
        } });
    }
}
