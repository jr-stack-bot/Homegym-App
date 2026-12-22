/* Homegym · Schlaf und Puls aus Health Connect (nur lesen, Android 14+) · @ Joschy */
package de.joschy.homegym;

import android.content.Context;
import android.content.Intent;
import android.health.connect.HealthConnectException;
import android.health.connect.HealthConnectManager;
import android.health.connect.ReadRecordsRequestUsingFilters;
import android.health.connect.ReadRecordsResponse;
import android.health.connect.TimeInstantRangeFilter;
import android.health.connect.datatypes.HeartRateRecord;
import android.health.connect.datatypes.Record;
import android.health.connect.datatypes.SleepSessionRecord;
import android.os.Build;
import android.os.OutcomeReceiver;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/** Plattform-API android.health.connect. Die Health-Connect-Klassen werden nur in Api benutzt; Api wird erst nach der Versionsprüfung geladen, ältere Geräte sehen sie nie. */
final class Health {
    private Health() { }
    static final String P_SLEEP = "android.permission.health.READ_SLEEP", P_HR = "android.permission.health.READ_HEART_RATE";

    static boolean available(Context c) {
        if (Build.VERSION.SDK_INT < 34) return false;
        try { return Api.manager(c) != null; } catch (Throwable t) { return false; }
    }
    static boolean has(Context c, String p) { return c.checkSelfPermission(p) == 0; }

    /** {"av","sleep","hr"} */
    static String status(Context c) {
        try {
            boolean av = available(c);
            return new JSONObject().put("av", av).put("sleep", av && has(c, P_SLEEP)).put("hr", av && has(c, P_HR)).toString();
        } catch (Throwable t) { return "{\"av\":false}"; }
    }

    /** Freigaben ansehen/ändern: Seite von Homegym in Health Connect, sonst die Startseite von Health Connect. */
    static Intent[] settings(Context c) {
        return new Intent[]{new Intent("android.health.connect.action.MANAGE_HEALTH_PERMISSIONS").putExtra(Intent.EXTRA_PACKAGE_NAME, c.getPackageName()),
                new Intent("android.health.connect.action.HEALTH_HOME_SETTINGS"),
                new Intent("android.settings.APPLICATION_DETAILS_SETTINGS", android.net.Uri.parse("package:" + c.getPackageName()))};
    }

    /** Mitternacht (lokal) des Tages „JJJJ-MM-TT“. */
    static long dayStart(String day) {
        String[] p = day.split("-");
        Calendar k = Calendar.getInstance();
        k.clear();
        k.set(Integer.parseInt(p[0]), Integer.parseInt(p[1]) - 1, Integer.parseInt(p[2]), 0, 0, 0);
        return k.getTimeInMillis();
    }

    static void sleep(Context c, String day) {
        try {
            if (!available(c) || !has(c, P_SLEEP)) { reply("sleep", "d", day, null, "perm"); return; }
            Api.sleep(c, day, dayStart(day));
        } catch (Throwable t) { reply("sleep", "d", day, null, "io"); }
    }
    static void pulse(Context c, String id, long from, long to, int max) {
        try {
            if (!available(c) || !has(c, P_HR)) { reply("pulse", "id", id, null, "perm"); return; }
            Api.pulse(c, id, from, to, max);
        } catch (Throwable t) { reply("pulse", "id", id, null, "io"); }
    }

    static void reply(String type, String key, String id, String json, String err) {
        try {
            JSONObject o = json == null || json.length() == 0 ? new JSONObject() : new JSONObject(json);
            o.put(key, id);
            if (err != null) o.put("err", err);
            LinkBridge.emit(type, o.toString());
        } catch (Throwable t) { }
    }

    private static final class Api {
        static final ExecutorService EX = Executors.newSingleThreadExecutor();
        static HealthConnectManager manager(Context c) { return c.getSystemService(HealthConnectManager.class); }

        interface Done<T extends Record> { void all(List<T> l, String err); }

        /** Alle Seiten lesen (höchstens 60). Health Connect filtert nach dem Beginn der Einträge, deshalb fragen die Aufrufer großzügig früher ab. */
        static <T extends Record> void read(final Context c, final Class<T> k, final long from, final long to, final long page, final int n, final List<T> acc, final Done<T> done) {
            ReadRecordsRequestUsingFilters.Builder<T> b = new ReadRecordsRequestUsingFilters.Builder<T>(k)
                    .setTimeRangeFilter(new TimeInstantRangeFilter.Builder().setStartTime(Instant.ofEpochMilli(from)).setEndTime(Instant.ofEpochMilli(to)).build()).setPageSize(1000);
            if (page >= 0) b.setPageToken(page);
            manager(c).readRecords(b.build(), EX, new OutcomeReceiver<ReadRecordsResponse<T>, HealthConnectException>() {
                @Override public void onResult(ReadRecordsResponse<T> r) {
                    try {
                        acc.addAll(r.getRecords());
                        long nx = r.getNextPageToken();
                        if (nx >= 0 && n < 60) read(c, k, from, to, nx, n + 1, acc, done); else done.all(acc, null);
                    } catch (Throwable t) { done.all(acc, "io"); }
                }
                @Override public void onError(HealthConnectException e) { done.all(acc, e.getErrorCode() == HealthConnectException.ERROR_SECURITY ? "perm" : "io"); }
            });
        }
        static String src(Record r) { try { return r.getMetadata().getDataOrigin().getPackageName(); } catch (Throwable t) { return ""; } }

        static void sleep(Context c, final String day, final long d0) {
            read(c, SleepSessionRecord.class, d0 - 12 * LinkLogic.HOUR, Math.max(d0 - LinkLogic.HOUR, Math.min(System.currentTimeMillis(), d0 + 23 * LinkLogic.HOUR)), -1, 0, new ArrayList<SleepSessionRecord>(), new Done<SleepSessionRecord>() {
                public void all(List<SleepSessionRecord> l, String err) {
                    if (err != null) { reply("sleep", "d", day, null, err); return; }
                    ArrayList<LinkLogic.Ses> s = new ArrayList<LinkLogic.Ses>();
                    for (SleepSessionRecord r : l) {
                        List<SleepSessionRecord.Stage> g = r.getStages();
                        long[][] st = new long[g == null ? 0 : g.size()][];
                        for (int i = 0; i < st.length; i++) st[i] = new long[]{g.get(i).getStartTime().toEpochMilli(), g.get(i).getEndTime().toEpochMilli(), g.get(i).getType()};
                        s.add(new LinkLogic.Ses(r.getStartTime().toEpochMilli(), r.getEndTime().toEpochMilli(), src(r), st));
                    }
                    reply("sleep", "d", day, LinkLogic.sleep(s, d0), null);
                }
            });
        }

        static void pulse(Context c, final String id, final long from, final long to, final int max) {
            read(c, HeartRateRecord.class, from - 12 * LinkLogic.HOUR, to, -1, 0, new ArrayList<HeartRateRecord>(), new Done<HeartRateRecord>() {
                public void all(List<HeartRateRecord> l, String err) {
                    if (err != null) { reply("pulse", "id", id, null, err); return; }
                    Map<String, List<long[]>> by = new LinkedHashMap<String, List<long[]>>(); // je Quelle getrennt, die mit den meisten Werten zählt
                    for (HeartRateRecord r : l) for (HeartRateRecord.HeartRateSample x : r.getSamples()) {
                        long t = x.getTime().toEpochMilli();
                        if (t < from || t > to) continue;
                        List<long[]> q = by.get(src(r));
                        if (q == null) by.put(src(r), q = new ArrayList<long[]>());
                        q.add(new long[]{t, x.getBeatsPerMinute()});
                    }
                    List<long[]> best = new ArrayList<long[]>();
                    for (List<long[]> q : by.values()) if (q.size() > best.size()) best = q;
                    long[] t = new long[best.size()]; int[] b = new int[best.size()];
                    for (int i = 0; i < t.length; i++) { t[i] = best.get(i)[0]; b[i] = (int) best.get(i)[1]; }
                    reply("pulse", "id", id, LinkLogic.pulse(t, b, t.length, from, to, max, 2 * LinkLogic.MIN), null);
                }
            });
        }
    }
}
