/* Homegym 3.28 · @ Joschy – Tipp „+1 Glas“ im Widget und Mitternachts-Neuzeichnen. Nicht exportiert: erreichbar nur über die
 * eigenen PendingIntents des Widgets bzw. des Alarms. Nur zwei Aktionen (Whitelist), Extras werden nie gelesen. */
package de.joschy.homegym;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

public class WidgetAction extends BroadcastReceiver {
    static boolean allowed(String a) {
        return WidgetProvider.ACT_ADD.equals(a) || WidgetProvider.ACT_MID.equals(a);
    }

    @Override
    public void onReceive(Context c, Intent i) {
        if (c == null || i == null || !allowed(i.getAction())) return;
        if (WidgetProvider.ACT_ADD.equals(i.getAction())) {
            WidgetProvider.addGlass(c);
            WidgetProvider.refreshAll(c);
            MainActivity m = MainActivity.inst;
            if (m != null) m.js("window.hgWidgetSync&&window.hgWidgetSync()"); // App offen: sofort übernehmen
        } else {
            WidgetProvider.refreshAll(c);
            WidgetProvider.scheduleMidnight(c);
            MainActivity m = MainActivity.inst;
            if (m != null) m.js("window.hgWidgetSync&&window.hgWidgetSync()"); // neuer Tag: App schickt den neuen Stand
        }
    }
}
