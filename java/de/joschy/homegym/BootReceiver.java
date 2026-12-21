/* Homegym 3.25 · 3.26 · 3.28 · @ Joschy – nach Neustart, App-Update, Zeit-/Zeitzonenwechsel die Erinnerungen „Handy weg“ und „Morgen-Check“ neu planen */
package de.joschy.homegym;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Exported only for system broadcasts (boot, package replaced, time/zone change, exact-alarm permission). Only re-plans, never shows anything.
 *  3.25 (C6): only the expected actions are accepted (whitelist), extras are never read. Empty prefs → defaults 21:45 (C7, see Reminder.ensureDefaults). */
public class BootReceiver extends BroadcastReceiver {
    static boolean allowed(String a) {
        if (a == null) return false;
        switch (a) {
            case "android.intent.action.BOOT_COMPLETED":
            case "android.intent.action.MY_PACKAGE_REPLACED":
            case "android.intent.action.TIME_SET":
            case "android.intent.action.TIMEZONE_CHANGED":
            case "android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED":
                return true;
            default:
                return false;
        }
    }

    @Override
    public void onReceive(Context c, Intent i) {
        if (c == null || i == null || !allowed(i.getAction())) return;
        Reminder.ensureDefaults(c);
        Reminder.schedule(c);
        WidgetProvider.refreshAll(c); // 3.28 (D1): Widget nach Neustart/Zeitwechsel neu zeichnen und Tageswechsel planen
        WidgetProvider.scheduleMidnight(c);
    }
}
