/* Homegym 3.28 · @ Joschy – Startbildschirm-Widget: Wasser-Gläser (+1 Glas), Ampel von heute, nächste Einheit.
 *
 * Datenfluss (dokumentiert in /home/claude/v328/STAND.md):
 *  - Die Web-App schickt nach jeder Änderung ihren Stand über Bridge.widgetPush(json): Datum, Gläser, Ziel, Ampel, nächste Einheit
 *    und ack = die letzte Widget-Tipp-Nummer, die sie schon in S.daily übernommen hat.
 *  - Ein Tipp auf „+1 Glas“ (WidgetAction, nicht exportiert) legt nur ein Ereignis {s: laufende Nummer, d: Tag, n: 1} in die
 *    Warteliste (SharedPreferences "homegym_widget", synchron geschrieben). Angezeigt wird Stand der App + offene Ereignisse von heute.
 *  - Beim nächsten Start/Zurückkehren holt die App die Warteliste (Bridge.widgetPull), übernimmt nur Ereignisse mit s > ihrer
 *    gespeicherten Nummer (S.plus.wg, zusammen mit S.daily in einem Speichervorgang), und bestätigt dann mit widgetPush(ack).
 *    Erst danach löscht das Widget die bestätigten Ereignisse. So zählt kein Tipp doppelt und keiner geht verloren, auch wenn die App
 *    zwischen Übernehmen und Bestätigen beendet wird. epoch = Zufallskennung der Warteliste (neu nach Datenlöschung) → kein falsches Überspringen.
 *  - Um Mitternacht (Alarm, nicht exportierter Empfänger) und nach Neustart/Zeitwechsel (BootReceiver) zeichnet es sich neu: neuer Tag = 0 Gläser, Ampel grau.
 * Exportiert ist nur dieser Empfänger, weil der Launcher ihn erreichen muss. Angenommen werden nur die APPWIDGET-Aktionen des Systems (Whitelist wie C6),
 * Extras werden nie gelesen (die Widget-IDs kommen vom AppWidgetManager). */
package de.joschy.homegym;

import android.app.AlarmManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Build;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.style.ForegroundColorSpan;
import android.widget.RemoteViews;
import java.security.SecureRandom;
import java.util.Calendar;
import org.json.JSONArray;
import org.json.JSONObject;

public class WidgetProvider extends AppWidgetProvider {
    static final String PREFS = "homegym_widget";
    static final String ACT_ADD = "de.joschy.homegym.WG_ADD";
    static final String ACT_MID = "de.joschy.homegym.WG_MIDNIGHT";
    static final Object LOCK = new Object();
    static final int MAX_EV = 200, MAX_WA = 30, GLASS_ML = 250;
    static final int C_FG = 0xFFE6F6FF, C_MUTED = 0xFF7EA3B8, C_FAINT = 0xFF466476, C_ACC = 0xFF3EE6FF;
    static final int C_G = 0xFF3EE6A0, C_Y = 0xFFF5B72E, C_R = 0xFFD9776B;

    static boolean allowed(String a) {
        if (a == null) return false;
        switch (a) {
            case AppWidgetManager.ACTION_APPWIDGET_UPDATE:
            case AppWidgetManager.ACTION_APPWIDGET_ENABLED:
            case AppWidgetManager.ACTION_APPWIDGET_DISABLED:
            case AppWidgetManager.ACTION_APPWIDGET_DELETED:
            case AppWidgetManager.ACTION_APPWIDGET_OPTIONS_CHANGED:
            case "android.appwidget.action.APPWIDGET_RESTORED":
                return true;
            default:
                return false;
        }
    }

    @Override
    public void onReceive(Context c, Intent i) {
        // bewusst ohne Aufruf der Oberklasse: keine Extras auswerten
        if (c == null || i == null || !allowed(i.getAction())) return;
        refreshAll(c);
        scheduleMidnight(c);
    }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }

    static String today() { return Reminder.today(); }

    /** Zufallskennung der Warteliste; neu, wenn die Einstellungen fehlen (z. B. nach „Daten löschen“). Nur unter LOCK aufrufen. */
    static String epoch(SharedPreferences sp) {
        String e = sp.getString("epoch", "");
        if (e.length() == 0) {
            byte[] b = new byte[6];
            new SecureRandom().nextBytes(b);
            StringBuilder s = new StringBuilder();
            for (byte x : b) s.append(String.format(java.util.Locale.ROOT, "%02x", x & 0xff));
            e = s.toString();
            sp.edit().putString("epoch", e).commit();
        }
        return e;
    }

    static JSONArray events(SharedPreferences sp) {
        try { return new JSONArray(sp.getString("ev", "[]")); } catch (Throwable t) { return new JSONArray(); }
    }

    static JSONObject state(SharedPreferences sp) {
        try { return new JSONObject(sp.getString("st", "{}")); } catch (Throwable t) { return new JSONObject(); }
    }

    /** Gläser, wie das Widget sie zeigt: Stand der App (nur wenn er von heute ist) + noch nicht bestätigte Tipps von heute. */
    static int shownWater(JSONObject st, JSONArray ev, String day) {
        int base = day.equals(st.optString("d", "")) ? st.optInt("wa", 0) : 0;
        long ack = st.optLong("ack", 0);
        int n = 0;
        for (int k = 0; k < ev.length(); k++) {
            JSONObject e = ev.optJSONObject(k);
            if (e != null && e.optLong("s", 0) > ack && day.equals(e.optString("d", ""))) n += e.optInt("n", 0);
        }
        return Math.max(0, Math.min(MAX_WA, base + n));
    }

    /** +1 Glas aus dem Widget. false = nicht gezählt (Tagesmaximum oder Warteliste voll). */
    static boolean addGlass(Context c) {
        synchronized (LOCK) {
            try {
                SharedPreferences sp = prefs(c);
                epoch(sp);
                JSONArray ev = events(sp);
                String day = today();
                if (ev.length() >= MAX_EV || shownWater(state(sp), ev, day) >= MAX_WA) return false;
                long s = sp.getLong("seq", 0) + 1;
                ev.put(new JSONObject().put("s", s).put("d", day).put("n", 1));
                return sp.edit().putLong("seq", s).putString("ev", ev.toString()).commit();
            } catch (Throwable t) { return false; }
        }
    }

    /** Für Bridge.widgetPull: {"e": epoch, "ev": [{s,d,n}, …]} – liest nur, löscht nichts. */
    static String pull(Context c) {
        synchronized (LOCK) {
            try {
                SharedPreferences sp = prefs(c);
                return new JSONObject().put("e", epoch(sp)).put("ev", events(sp)).put("seq", sp.getLong("seq", 0)).toString();
            } catch (Throwable t) { return "{\"e\":\"\",\"ev\":[]}"; }
        }
    }

    static String clip(String s, int n) {
        if (s == null) return "";
        s = s.replaceAll("[\\u0000-\\u001f]", " ").trim();
        return s.length() > n ? s.substring(0, n) : s;
    }

    /** Für Bridge.widgetPush: Stand der App übernehmen, bestätigte Ereignisse (s ≤ ack, gleiche epoch) löschen, neu zeichnen. */
    static void push(Context c, String json) {
        synchronized (LOCK) {
            try {
                SharedPreferences sp = prefs(c);
                JSONObject in = new JSONObject(json);
                String ep = epoch(sp);
                long ack = in.optLong("ack", 0);
                if (!ep.equals(in.optString("e", ""))) ack = 0; // andere Warteliste: nichts löschen
                JSONObject st = new JSONObject();
                String d = in.optString("d", "");
                st.put("d", d.matches("\\d{4}-\\d{2}-\\d{2}") ? d : "");
                st.put("wa", Math.max(0, Math.min(MAX_WA, in.optInt("wa", 0))));
                st.put("goal", Math.max(1, Math.min(24, in.optInt("goal", 10))));
                st.put("goal0", Math.max(1, Math.min(24, in.optInt("goal0", 10))));
                String amp = in.optString("amp", "n");
                st.put("amp", amp.matches("[gyrn]") ? amp : "n");
                st.put("next", clip(in.optString("next", ""), 60));
                st.put("sub", clip(in.optString("sub", ""), 60));
                st.put("ack", ack);
                JSONArray ev = events(sp), keep = new JSONArray();
                for (int k = 0; k < ev.length(); k++) {
                    JSONObject e = ev.optJSONObject(k);
                    if (e != null && e.optLong("s", 0) > ack) keep.put(e);
                }
                sp.edit().putString("st", st.toString()).putString("ev", keep.toString()).commit();
            } catch (Throwable t) { }
        }
        refreshAll(c);
        scheduleMidnight(c);
    }

    static int id(Context c, String name, String type) { return c.getResources().getIdentifier(name, type, c.getPackageName()); }

    static String liters(int wa) {
        int ml = wa * GLASS_ML;
        String s = String.format(java.util.Locale.GERMANY, "%.2f", ml / 1000.0);
        while (s.endsWith("0")) s = s.substring(0, s.length() - 1);
        if (s.endsWith(",")) s = s.substring(0, s.length() - 1);
        return s + " l";
    }

    static RemoteViews build(Context c) {
        SharedPreferences sp = prefs(c);
        JSONObject st;
        JSONArray ev;
        synchronized (LOCK) { st = state(sp); ev = events(sp); }
        String day = today();
        boolean fresh = day.equals(st.optString("d", ""));
        int wa = shownWater(st, ev, day);
        int goal = fresh ? st.optInt("goal", 10) : st.optInt("goal0", 10);
        if (goal < 1) goal = 10;
        String amp = fresh ? st.optString("amp", "n") : "n";
        RemoteViews rv = new RemoteViews(c.getPackageName(), id(c, "widget", "layout"));
        int col = "g".equals(amp) ? C_G : "y".equals(amp) ? C_Y : "r".equals(amp) ? C_R : C_FAINT;
        rv.setTextColor(id(c, "wg_dot", "id"), col);
        rv.setTextViewText(id(c, "wg_amp", "id"), "g".equals(amp) ? "Ampel Grün" : "y".equals(amp) ? "Ampel Gelb" : "r".equals(amp) ? "Ampel Rot" : "kein Check");
        String next = st.optString("next", "");
        rv.setTextViewText(id(c, "wg_next", "id"), next.length() > 0 ? next : "Homegym öffnen");
        rv.setTextViewText(id(c, "wg_sub", "id"), st.optString("sub", ""));
        // Gläser als Punkte: gefüllt = getrunken, leer = offen, darüber hinaus „+n“
        SpannableStringBuilder g = new SpannableStringBuilder();
        int shown = Math.min(goal, 16);
        for (int k = 0; k < shown; k++) {
            int a = g.length();
            g.append(k < wa ? "●" : "○");
            g.setSpan(new ForegroundColorSpan(k < wa ? C_ACC : C_FAINT), a, g.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            if (k < shown - 1) g.append(" ");
        }
        if (wa > shown) {
            int a = g.length();
            g.append("  +" + (wa - shown));
            g.setSpan(new ForegroundColorSpan(C_ACC), a, g.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        }
        rv.setTextViewText(id(c, "wg_glasses", "id"), g);
        rv.setTextViewText(id(c, "wg_water", "id"), wa + " / " + goal + " Gläser · " + liters(wa));
        rv.setProgressBar(id(c, "wg_prog", "id"), goal, Math.min(wa, goal), false);
        PendingIntent add = PendingIntent.getBroadcast(c, 61, new Intent(c, WidgetAction.class).setAction(ACT_ADD),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        rv.setOnClickPendingIntent(id(c, "wg_add", "id"), add);
        rv.setOnClickPendingIntent(id(c, "wg_glasses", "id"), add);
        Intent open = new Intent(c, MainActivity.class).setAction(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent op = PendingIntent.getActivity(c, 62, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        rv.setOnClickPendingIntent(id(c, "wg_root", "id"), op);
        return rv;
    }

    static int[] ids(Context c) {
        try { return AppWidgetManager.getInstance(c).getAppWidgetIds(new ComponentName(c, WidgetProvider.class)); }
        catch (Throwable t) { return new int[0]; }
    }

    static void refreshAll(Context c) {
        try {
            int[] w = ids(c);
            if (w == null || w.length == 0) return;
            AppWidgetManager m = AppWidgetManager.getInstance(c);
            RemoteViews rv = build(c);
            for (int x : w) m.updateAppWidget(x, rv);
        } catch (Throwable t) { }
    }

    static PendingIntent midPi(Context c) {
        return PendingIntent.getBroadcast(c, 63, new Intent(c, WidgetAction.class).setAction(ACT_MID),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /** Tageswechsel: nächste lokale Mitternacht + 20 s; nur solange ein Widget auf dem Startbildschirm liegt. */
    static void scheduleMidnight(Context c) {
        try {
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            if (am == null) return;
            PendingIntent p = midPi(c);
            am.cancel(p);
            int[] w = ids(c);
            if (w == null || w.length == 0) return;
            Calendar k = Calendar.getInstance();
            k.add(Calendar.DAY_OF_YEAR, 1);
            k.set(Calendar.HOUR_OF_DAY, 0); k.set(Calendar.MINUTE, 0); k.set(Calendar.SECOND, 20); k.set(Calendar.MILLISECOND, 0);
            long t = k.getTimeInMillis();
            if (Reminder.exactOk(am)) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, t, p);
            else am.setAndAllowWhileIdle(AlarmManager.RTC, t, p);
        } catch (Throwable t) { }
    }
}
