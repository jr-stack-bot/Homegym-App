/* Homegym 3.25 · @ Joschy – tägliche Erinnerung „Handy weg“ (AlarmManager, eigener Kanal, neustartfest über BootReceiver) */
package de.joschy.homegym;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import java.util.Calendar;
import org.json.JSONObject;

/** Fires the daily reminder (not exported: only our own PendingIntent reaches it) and plans the next day. */
public class Reminder extends BroadcastReceiver {
    static final String ACT = "de.joschy.homegym.REMIND";
    static final String CH = "handyweg";
    static final int NID = 4711, REQ = 47;

    @Override
    public void onReceive(Context c, Intent i) {
        try { if (i != null && ACT.equals(i.getAction())) show(c); } catch (Throwable t) { }
        schedule(c);
    }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences(MainActivity.PREFS, Context.MODE_PRIVATE); }

    /** Stores {on,h,m,title,text} from the web app. */
    static void save(Context c, String json) {
        try {
            JSONObject o = new JSONObject(json);
            int h = Math.max(0, Math.min(23, o.optInt("h", 21))), m = Math.max(0, Math.min(59, o.optInt("m", 45)));
            prefs(c).edit().putBoolean("remOn", o.optBoolean("on", true)).putInt("remH", h).putInt("remM", m)
                    .putString("remTitle", o.optString("title", "Handy weg")).putString("remText", o.optString("text", "")).remove("remDef").apply();
        } catch (Throwable t) { }
    }

    /** 3.25 (C7): no settings stored yet (update from an older version, or the web app never ran) → the app's defaults:
     *  on, 21:45, bedtime 22:15, alarm 05:45. As soon as the web app syncs (remSync), its values replace these. */
    static final String DEF_TEXT = "Um 22:15 Uhr ist Schlafenszeit \u2013 leg das Handy jetzt weg. Wecker 05:45 Uhr.";
    static void ensureDefaults(Context c) {
        try {
            SharedPreferences sp = prefs(c);
            if (sp.contains("remOn")) return;
            sp.edit().putBoolean("remOn", true).putInt("remH", 21).putInt("remM", 45).putString("remTitle", "Handy weg")
                    .putString("remText", DEF_TEXT).putBoolean("remDef", true).apply();
        } catch (Throwable t) { }
    }

    static PendingIntent pi(Context c) {
        Intent i = new Intent(c, Reminder.class).setAction(ACT);
        return PendingIntent.getBroadcast(c, REQ, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static boolean exactOk(AlarmManager am) {
        if (Build.VERSION.SDK_INT < 31) return true;
        try { return am.canScheduleExactAlarms(); } catch (Throwable t) { return false; }
    }

    /** Next occurrence of h:m strictly in the future (local time). */
    static long next(int h, int m, long now) {
        Calendar k = Calendar.getInstance();
        k.setTimeInMillis(now);
        k.set(Calendar.HOUR_OF_DAY, h); k.set(Calendar.MINUTE, m); k.set(Calendar.SECOND, 0); k.set(Calendar.MILLISECOND, 0);
        if (k.getTimeInMillis() <= now + 1000) k.add(Calendar.DAY_OF_YEAR, 1);
        return k.getTimeInMillis();
    }

    /** Cancels and, if switched on, plans the next reminder. Returns the trigger time or 0. */
    static long schedule(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return 0;
            PendingIntent p = pi(c);
            am.cancel(p);
            SharedPreferences sp = prefs(c);
            if (!sp.getBoolean("remOn", false)) { sp.edit().putLong("remNext", 0).apply(); return 0; }
            long t = next(sp.getInt("remH", 21), sp.getInt("remM", 45), System.currentTimeMillis());
            if (exactOk(am)) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            sp.edit().putLong("remNext", t).apply();
            return t;
        } catch (Throwable t) { return 0; }
    }

    static void channel(Context c) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        NotificationChannel ch = new NotificationChannel(CH, "Erinnerung Handy weg", NotificationManager.IMPORTANCE_DEFAULT);
        ch.setDescription("Abends: Handy weglegen vor der Schlafenszeit");
        nm.createNotificationChannel(ch);
    }

    static void show(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) return;
        channel(c);
        SharedPreferences sp = prefs(c);
        String title = sp.getString("remTitle", "Handy weg"), text = sp.getString("remText", "");
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent cp = PendingIntent.getActivity(c, 48, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CH) : new Notification.Builder(c);
        b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(title).setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text)).setAutoCancel(true).setContentIntent(cp)
                .setCategory(Notification.CATEGORY_REMINDER).setShowWhen(true);
        nm.notify(NID, b.build());
    }

    /** {"on","next","notif","exact","sdk"} for the settings screen. */
    static String status(Context c) {
        try {
            JSONObject o = new JSONObject();
            SharedPreferences sp = prefs(c);
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            boolean notif = nm == null || nm.areNotificationsEnabled();
            if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) notif = false;
            o.put("on", sp.getBoolean("remOn", false)).put("next", sp.getLong("remNext", 0)).put("notif", notif)
                    .put("exact", am == null || exactOk(am)).put("sdk", Build.VERSION.SDK_INT);
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }
}
