/* Homegym · zweite Brücke „AndroidLink“ für Auto-Backup, Health Connect und Live-Puls · @ Joschy */
package de.joschy.homegym;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.webkit.JavascriptInterface;
import java.util.ArrayList;

/** Gegenstück zu src/link.js. Aufrufe kommen auf dem WebView-Brücken-Thread an, nie auf dem UI-Thread; Ergebnisse über window.hgLink(art, objekt).
 *  Geht ein Ergebnis verloren (Activity gerade neu gestartet), fragt die Web-App beim Start und beim Zurückkehren den Status ab. */
public class LinkBridge {
    static final int REQ_TREE = 61, REQ_BT = 62, ASK_HC = 71, ASK_BLE = 72;
    private final MainActivity a;
    private final Context c;

    LinkBridge(MainActivity a) { this.a = a; this.c = a.getApplicationContext(); }

    static void emit(String type, String json) {
        MainActivity m = MainActivity.inst;
        if (m != null) m.js("window.hgLink&&window.hgLink(" + MainActivity.jsString(type) + "," + json.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029") + ")");
    }

    /** aus MainActivity.onActivityResult; true = gehört hierher */
    static boolean onResult(MainActivity m, int req, int res, Intent data) {
        if (req == REQ_TREE) {
            Uri u = res == Activity.RESULT_OK && data != null ? data.getData() : null;
            if (u != null) AutoBackup.chosen(m.getApplicationContext(), u); else emit("bkCancel", "{}");
            return true;
        }
        if (req == REQ_BT) { emit("bt", HeartRate.status(m.getApplicationContext())); return true; }
        return false;
    }
    /** aus MainActivity.onRequestPermissionsResult */
    static boolean onAsked(MainActivity m, int req) {
        if (req == ASK_HC) { emit("hc", Health.status(m.getApplicationContext())); return true; }
        if (req == ASK_BLE) { emit("ble", HeartRate.status(m.getApplicationContext())); return true; }
        return false;
    }

    /* ---- Auto-Backup ---- */
    @JavascriptInterface public String bkStatus() { return AutoBackup.status(c); }
    @JavascriptInterface public void bkChoose() { a.linkStart(REQ_TREE, AutoBackup.chooser()); }
    @JavascriptInterface public void bkForget() { AutoBackup.forget(c); }
    @JavascriptInterface public void bkWrite(String json, String reason) { AutoBackup.write(c, json, reason); }

    /* ---- Health Connect ---- */
    @JavascriptInterface public String hcStatus() { return Health.status(c); }
    @JavascriptInterface public void hcAsk() {
        ArrayList<String> p = new ArrayList<String>();
        if (!Health.available(c)) return;
        if (!Health.has(c, Health.P_SLEEP)) p.add(Health.P_SLEEP);
        if (!Health.has(c, Health.P_HR)) p.add(Health.P_HR);
        if (p.isEmpty()) emit("hc", Health.status(c)); else a.linkAsk(ASK_HC, p.toArray(new String[0]));
    }
    @JavascriptInterface public void hcOpen() { a.linkStart(0, Health.settings(c)); }
    @JavascriptInterface public void hcSleep(String day) { if (day != null && day.matches("\\d{4}-\\d{2}-\\d{2}")) Health.sleep(c, day); }
    @JavascriptInterface public void hcPulse(String id, double from, double to, int max) { Health.pulse(c, id, (long) from, (long) to, max); }

    /* ---- Live-Puls ---- */
    @JavascriptInterface public String hrStatus() { return HeartRate.status(c); }
    @JavascriptInterface public void hrAsk() {
        if (!HeartRate.available(c)) return;
        if (HeartRate.allowed(c)) emit("ble", HeartRate.status(c)); else a.linkAsk(ASK_BLE, new String[]{HeartRate.P_SCAN, HeartRate.P_CONN});
    }
    @JavascriptInterface public void hrEnable() { a.linkStart(REQ_BT, new Intent("android.bluetooth.adapter.action.REQUEST_ENABLE")); }
    @JavascriptInterface public void hrScan(boolean on) { if (HeartRate.available(c)) HeartRate.uiScan(c, on); }
    @JavascriptInterface public boolean hrPair(int i) { return HeartRate.pair(c, i); }
    @JavascriptInterface public void hrForget() { HeartRate.forget(c); }
    @JavascriptInterface public void hrStart(String key) { HeartRate.start(c, key == null ? "" : key); }
    @JavascriptInterface public void hrStop() { HeartRate.stop(c); }
    @JavascriptInterface public String hrFinish(String key, double from, double to, int max) { return HeartRate.finish(c, key, (long) from, (long) to, max); }
    @JavascriptInterface public void hrClear() { HeartRate.clear(c); }
}
