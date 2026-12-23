/* Homegym 3.25 · 3.26 · 3.33 · @ Joschy – tägliche Erinnerungen „Handy weg“, (3.26 B8) „Morgen-Check (20 s)“ und (3.33) „Häkchen für heute“ (Vorgabe aus): AlarmManager, je eigener Kanal, eigene ID, neustartfest über BootReceiver */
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

/** Fires the daily reminders (not exported: only our own PendingIntents reach it) and plans the next day.
 *  3.26 B8: second alarm "Morgen-Check" with its own action, request code, notification id and channel – both are always cancelled before
 *  they are set again (same PendingIntent = replaced), so there are never two alarms of the same kind. Only the two actions are accepted. */
public class Reminder extends BroadcastReceiver {
    static final String ACT = "de.joschy.homegym.REMIND", ACT_M = "de.joschy.homegym.REMIND_M", ACT_H = "de.joschy.homegym.REMIND_H";
    static final String CH = "handyweg", CH_M = "morgencheck", CH_H = "haekchen";
    static final int NID = 4711, REQ = 47, NID_M = 4712, REQ_M = 49, NID_H = 4713, REQ_H = 51;

    @Override
    public void onReceive(Context c, Intent i) {
        try {
            String a = i == null ? null : i.getAction();
            if (ACT.equals(a)) show(c, false);
            else if (ACT_M.equals(a)) show(c, true);
            else if (ACT_H.equals(a)) showH(c);
            else return; // whitelist: nothing else is handled (and nothing re-planned)
        } catch (Throwable t) { }
        schedule(c);
    }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences(MainActivity.PREFS, Context.MODE_PRIVATE); }

    /** Stores {on,h,m,title,text, mrem:{on,h,m,title,text}, checkDay} from the web app. Without "mrem" (older web app) the morning values stay. */
    static void save(Context c, String json) {
        try {
            JSONObject o = new JSONObject(json);
            int h = Math.max(0, Math.min(23, o.optInt("h", 21))), m = Math.max(0, Math.min(59, o.optInt("m", 45)));
            SharedPreferences.Editor e = prefs(c).edit().putBoolean("remOn", o.optBoolean("on", true)).putInt("remH", h).putInt("remM", m)
                    .putString("remTitle", o.optString("title", "Handy weg")).putString("remText", o.optString("text", "")).remove("remDef");
            JSONObject q = o.optJSONObject("mrem");
            if (q != null) {
                int mh = Math.max(0, Math.min(23, q.optInt("h", 6))), mm = Math.max(0, Math.min(59, q.optInt("m", 0)));
                e.putBoolean("mremOn", q.optBoolean("on", true)).putInt("mremH", mh).putInt("mremM", mm)
                        .putString("mremTitle", q.optString("title", M_TITLE)).putString("mremText", q.optString("text", M_TEXT)).remove("mremDef");
            }
            JSONObject x = o.optJSONObject("hrem"); // 3.33: without "hrem" (older web app) nothing changes
            if (x != null) {
                int hh = Math.max(0, Math.min(23, x.optInt("h", 20))), hm = Math.max(0, Math.min(59, x.optInt("m", 0)));
                e.putBoolean("hremOn", x.optBoolean("on", false)).putInt("hremH", hh).putInt("hremM", hm).putString("hremTitle", x.optString("title", H_TITLE))
                        .putString("hremText", x.optString("text", H_TEXT)).putString("hremQuiet", x.optString("quiet", ""));
            }
            if (o.has("checkDay")) e.putString("mremDone", o.optString("checkDay", ""));
            e.apply();
        } catch (Throwable t) { }
    }

    /** 3.25 (C7): no settings stored yet (update from an older version, or the web app never ran) → the app's defaults:
     *  on, 21:45, bedtime 22:15, alarm 05:45. As soon as the web app syncs (remSync), its values replace these. */
    static final String DEF_TEXT = "Um 22:15 Uhr ist Schlafenszeit \u2013 leg das Handy jetzt weg. Wecker 05:45 Uhr.";
    static final String M_TITLE = "Morgen-Check (20 s)";
    static final String H_TITLE = "H\u00e4kchen f\u00fcr heute", H_TEXT = "In deiner t\u00e4glichen Liste ist noch etwas offen.";
    static final String M_TEXT = "Schlaf, Energie, Muskelkater und Wasser kurz eintragen \u2013 dann wei\u00df die Ampel Bescheid.";
    /** 3.26 B8: same for the morning reminder (on, 06:00) – also after an update from 3.25, where only the evening values exist. */
    static void ensureDefaults(Context c) {
        try {
            SharedPreferences sp = prefs(c);
            SharedPreferences.Editor e = sp.edit();
            boolean ch = false;
            if (!sp.contains("remOn")) {
                e.putBoolean("remOn", true).putInt("remH", 21).putInt("remM", 45).putString("remTitle", "Handy weg")
                        .putString("remText", DEF_TEXT).putBoolean("remDef", true);
                ch = true;
            }
            if (!sp.contains("mremOn")) {
                e.putBoolean("mremOn", true).putInt("mremH", 6).putInt("mremM", 0).putString("mremTitle", M_TITLE)
                        .putString("mremText", M_TEXT).putBoolean("mremDef", true);
                ch = true;
            }
            if (ch) e.apply();
        } catch (Throwable t) { }
    }

    static PendingIntent pi(Context c) { return pi(c, false); }
    static PendingIntent pi(Context c, boolean morning) {
        Intent i = new Intent(c, Reminder.class).setAction(morning ? ACT_M : ACT);
        return PendingIntent.getBroadcast(c, morning ? REQ_M : REQ, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /** "JJJJ-MM-TT" of today (local), like todayKey() in the web app. */
    static String today() {
        Calendar k = Calendar.getInstance();
        return String.format(java.util.Locale.ROOT, "%04d-%02d-%02d", k.get(Calendar.YEAR), k.get(Calendar.MONTH) + 1, k.get(Calendar.DAY_OF_MONTH));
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

    /** Cancels and, if switched on, plans both reminders. Returns the trigger time of "Handy weg" or 0. */
    static long schedule(Context c) {
        long t = schedule(c, false);
        schedule(c, true);
        scheduleH(c);
        return t;
    }

    /** 3.33 "Häkchen": own action, request code, id and channel; off unless switched on in the app. */
    static PendingIntent piH(Context c) {
        return PendingIntent.getBroadcast(c, REQ_H, new Intent(c, Reminder.class).setAction(ACT_H), PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    static void scheduleH(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            PendingIntent p = piH(c);
            am.cancel(p);
            SharedPreferences sp = prefs(c);
            if (!sp.getBoolean("hremOn", false)) return;
            long t = next(sp.getInt("hremH", 20), sp.getInt("hremM", 0), System.currentTimeMillis());
            if (exactOk(am)) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
        } catch (Throwable t) { }
    }

    /** Nothing open up to and including day "quiet" (JJJJ-MM-TT, written by the web app with every tick) → no notification. */
    static boolean openToday(String today, String quiet) { return quiet == null || quiet.length() != 10 || today.compareTo(quiet) > 0; }

    static void showH(Context c) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) return;
        SharedPreferences sp = prefs(c);
        if (!sp.getBoolean("hremOn", false) || !openToday(today(), sp.getString("hremQuiet", ""))) return;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel ch = new NotificationChannel(CH_H, "Erinnerung H\u00e4kchen", NotificationManager.IMPORTANCE_DEFAULT);
            ch.setDescription("Wenn in der t\u00e4glichen Liste noch etwas offen ist");
            nm.createNotificationChannel(ch);
        }
        String text = sp.getString("hremText", H_TEXT);
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent cp = PendingIntent.getActivity(c, 52, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, CH_H) : new Notification.Builder(c);
        b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(sp.getString("hremTitle", H_TITLE)).setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text)).setAutoCancel(true).setContentIntent(cp)
                .setCategory(Notification.CATEGORY_REMINDER).setShowWhen(true);
        nm.notify(NID_H, b.build());
    }

    /** One reminder: cancel its PendingIntent, then set it again if on (prefs prefix "rem" or "mrem"). */
    static long schedule(Context c, boolean morning) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return 0;
            PendingIntent p = pi(c, morning);
            am.cancel(p);
            SharedPreferences sp = prefs(c);
            String k = morning ? "mrem" : "rem";
            if (!sp.getBoolean(k + "On", false)) { sp.edit().putLong(k + "Next", 0).apply(); return 0; }
            long t = next(sp.getInt(k + "H", morning ? 6 : 21), sp.getInt(k + "M", morning ? 0 : 45), System.currentTimeMillis());
            if (exactOk(am)) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            sp.edit().putLong(k + "Next", t).apply();
            return t;
        } catch (Throwable t) { return 0; }
    }

    static void channel(Context c) { channel(c, false); }
    static void channel(Context c, boolean morning) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        NotificationChannel ch = morning
                ? new NotificationChannel(CH_M, "Erinnerung Morgen-Check", NotificationManager.IMPORTANCE_DEFAULT)
                : new NotificationChannel(CH, "Erinnerung Handy weg", NotificationManager.IMPORTANCE_DEFAULT);
        ch.setDescription(morning ? "Morgens nach dem Wecker: Morgen-Check in 20 Sekunden" : "Abends: Handy weglegen vor der Schlafenszeit");
        nm.createNotificationChannel(ch);
    }

    static void show(Context c) { show(c, false); }
    static void show(Context c, boolean morning) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm == null) return;
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) return;
        SharedPreferences sp = prefs(c);
        if (morning && today().equals(sp.getString("mremDone", ""))) return; // Check heute schon eingetragen
        channel(c, morning);
        String title = morning ? sp.getString("mremTitle", M_TITLE) : sp.getString("remTitle", "Handy weg");
        String text = morning ? sp.getString("mremText", M_TEXT) : sp.getString("remText", "");
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent cp = PendingIntent.getActivity(c, morning ? 50 : 48, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, morning ? CH_M : CH) : new Notification.Builder(c);
        b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(title).setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text)).setAutoCancel(true).setContentIntent(cp)
                .setCategory(Notification.CATEGORY_REMINDER).setShowWhen(true);
        nm.notify(morning ? NID_M : NID, b.build());
    }

    /** {"on","next","mOn","mNext","notif","exact","sdk"} for the settings screen. */
    static String status(Context c) {
        try {
            JSONObject o = new JSONObject();
            SharedPreferences sp = prefs(c);
            NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            boolean notif = nm == null || nm.areNotificationsEnabled();
            if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission("android.permission.POST_NOTIFICATIONS") != 0) notif = false;
            o.put("on", sp.getBoolean("remOn", false)).put("next", sp.getLong("remNext", 0)).put("notif", notif)
                    .put("mOn", sp.getBoolean("mremOn", false)).put("mNext", sp.getLong("mremNext", 0))
                    .put("exact", am == null || exactOk(am)).put("sdk", Build.VERSION.SDK_INT);
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }
}
