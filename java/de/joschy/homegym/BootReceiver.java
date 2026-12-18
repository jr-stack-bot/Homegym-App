/* Homegym 3.24 · @ Joschy – nach Neustart, App-Update, Zeit-/Zeitzonenwechsel die Erinnerung „Handy weg“ neu planen */
package de.joschy.homegym;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Exported only for system broadcasts (boot, package replaced, time/zone change, exact-alarm permission). Only re-plans, never shows anything. */
public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        Reminder.schedule(c);
    }
}
