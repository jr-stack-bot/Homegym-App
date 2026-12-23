/* Homegym · Verbindungen (Auto-Backup, Schlaf/Puls vom Band, Live-Puls) · @ Joschy – reine Rechenlogik ohne Android-Klassen, mit „java“ testbar (tests/java/LinkLogicTest.java) */
package de.joschy.homegym;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.TimeZone;
import java.util.regex.Pattern;

final class LinkLogic {
    private LinkLogic() { }

    static final long MIN = 60000L, HOUR = 3600000L;

    /* ================= Auto-Backup: Dateinamen und Rotation ================= */
    static final Pattern NAME = Pattern.compile("^homegym-auto-\\d{4}-\\d{2}-\\d{2}_\\d{6}\\.json$");
    static final Pattern TMP = Pattern.compile("^homegym-auto-\\d{4}-\\d{2}-\\d{2}_\\d{6}\\.tmp$");

    static String stem(long t, TimeZone z) {
        java.util.Calendar k = java.util.Calendar.getInstance(z, Locale.ROOT);
        k.setTimeInMillis(t);
        return String.format(Locale.ROOT, "homegym-auto-%04d-%02d-%02d_%02d%02d%02d", k.get(java.util.Calendar.YEAR), k.get(java.util.Calendar.MONTH) + 1,
                k.get(java.util.Calendar.DAY_OF_MONTH), k.get(java.util.Calendar.HOUR_OF_DAY), k.get(java.util.Calendar.MINUTE), k.get(java.util.Calendar.SECOND));
    }

    /** Freier Name (ohne Endung): ist die Sekunde schon belegt, die nächste freie. */
    static String freeStem(long t, TimeZone z, Collection<String> names) {
        for (int i = 0; i < 600; i++) {
            String s = stem(t + i * 1000L, z);
            if (!names.contains(s + ".json") && !names.contains(s + ".tmp")) return s;
        }
        return stem(t, z);
    }

    static final int MONTHS = 12;

    /** Eigene alte Stände über „keep“ hinaus (älteste zuerst). „fresh“ (gerade geschrieben) wird nie gelöscht und zählt mit, auch wenn die Uhr zurückgestellt wurde.
     *  3.34: Dazu bleibt aus jedem der letzten 12 Monate mit Sicherungen der erste Stand, damit ein spät bemerkter Fehler nicht alle guten Stände verdrängt. */
    static List<String> toDelete(Collection<String> names, int keep, String fresh) {
        ArrayList<String> own = new ArrayList<String>();
        for (String n : names) if (n != null && NAME.matcher(n).matches() && !n.equals(fresh) && !own.contains(n)) own.add(n);
        Collections.sort(own);
        int drop = own.size() - Math.max(0, keep - (fresh == null ? 0 : 1));
        ArrayList<String> out = new ArrayList<String>();
        if (drop <= 0) return out;
        java.util.TreeMap<String, String> first = new java.util.TreeMap<String, String>(); // „JJJJ-MM“ → erster Stand
        for (String n : own) { String m = n.substring(13, 20); if (!first.containsKey(m)) first.put(m, n); }
        while (first.size() > MONTHS) first.remove(first.firstKey());
        for (String n : own.subList(0, drop)) if (!first.containsValue(n)) out.add(n);
        return out;
    }

    /** Fehler in einen kurzen Schlüssel übersetzen: perm (Freigabe weg), full (Speicher voll), dir (Ordner weg), io (sonst). */
    static String errorCode(Throwable t) {
        for (Throwable x = t; x != null; x = x.getCause()) {
            String m = String.valueOf(x.getMessage());
            if (m.contains("ENOSPC") || m.contains("EDQUOT") || m.toLowerCase(Locale.ROOT).contains("no space left")) return "full";
            if (x instanceof SecurityException) return "perm";
            if (x instanceof java.io.FileNotFoundException) return "dir";
            if (x.getCause() == x) break;
        }
        return "io";
    }

    /* ================= WebView-Prozess beendet ================= */
    private static final long[] gone = new long[2];
    /** 3.34: Darf die Seite nach einem Absturz des WebView-Prozesses neu geladen werden? Höchstens zweimal je Minute, sonst entstünde eine Endlosschleife. now = Zeit seit dem Einschalten. */
    static synchronized boolean reviveOk(long now) {
        if (gone[0] != 0 && now - gone[0] < MIN) return false;
        gone[0] = gone[1]; gone[1] = Math.max(1, now);
        return true;
    }

    /* ================= Herzfrequenz-Paket (Bluetooth-Merkmal 0x2A37) ================= */
    static final int HR_BAD = -1, HR_NOCONTACT = -2;

    /** Schläge pro Minute; HR_NOCONTACT, wenn der Sensor Hautkontakt meldet und keiner da ist; HR_BAD bei kaputten/unsinnigen Paketen. */
    static int parseHr(byte[] v) {
        if (v == null || v.length < 2) return HR_BAD;
        int f = v[0] & 0xFF;
        boolean wide = (f & 1) != 0;
        if (wide && v.length < 3) return HR_BAD;
        if ((f & 4) != 0 && (f & 2) == 0) return HR_NOCONTACT;
        int b = wide ? (v[1] & 0xFF) | ((v[2] & 0xFF) << 8) : v[1] & 0xFF;
        return b >= 25 && b <= 250 ? b : HR_BAD;
    }

    /** Wartezeit vor dem n-ten Wiederverbinden (n ab 1): 2, 4, 8, 16, 32, dann 60 s. */
    static long backoff(int n) {
        return n <= 0 ? 0 : n > 5 ? 60000L : 1000L << n;
    }

    /** Gesicherte Aufzeichnung lesen: 1. Zeile Kennung, dann „Zeit Wert“. Abgeschnittene/kaputte Zeilen fallen weg. {Zeiten, Werte} oder null (andere Kennung, leer). */
    static long[][] readRec(java.io.BufferedReader r, String key, int cap) throws java.io.IOException {
        if (!key.equals(r.readLine())) return null;
        ArrayList<long[]> l = new ArrayList<long[]>();
        for (String x; l.size() < cap && (x = r.readLine()) != null; ) {
            int s = x.indexOf(' ');
            try { if (s > 0) { long b = Long.parseLong(x.substring(s + 1)); if (b >= 25 && b <= 250) l.add(new long[]{Long.parseLong(x.substring(0, s)), b}); } } catch (NumberFormatException e) { }
        }
        if (l.isEmpty()) return null;
        long[][] o = new long[2][l.size()];
        for (int i = 0; i < l.size(); i++) { o[0][i] = l.get(i)[0]; o[1][i] = l.get(i)[1]; }
        return o;
    }

    /* ================= Puls-Zusammenfassung ================= */
    static final int POINTS = 120;

    /** Zone 1–5 (ab 50/60/70/80/90 % vom Maximalpuls), 0 = darunter oder kein Maximalpuls. */
    static int zone(int bpm, int max) {
        if (max <= 0) return 0;
        int p = bpm * 100 / max;
        return p < 50 ? 0 : p >= 90 ? 5 : p / 10 - 4;
    }

    /** Ø (zeitgewichtet), Maximum, Sekunden je Zone und höchstens 120 Verlaufspunkte im Zeitraum. gapMs = so lange gilt ein Wert höchstens (Aussetzer zählen nicht).
     *  JSON {"a","m","n","s","x","z":[5],"p":[sek,bpm,…]} oder "" ohne brauchbare Werte. */
    static String pulse(long[] t, int[] b, int n, long from, long to, int max, long gapMs) {
        if (t == null || b == null || to <= from) return "";
        ArrayList<long[]> s = new ArrayList<long[]>();
        for (int i = 0; i < n; i++) if (t[i] >= from && t[i] <= to && b[i] >= 25 && b[i] <= 250) s.add(new long[]{t[i], b[i]});
        if (s.isEmpty()) return "";
        Collections.sort(s, FIRST);
        ArrayList<long[]> u = new ArrayList<long[]>();
        for (long[] x : s) if (u.isEmpty() || u.get(u.size() - 1)[0] != x[0]) u.add(x);
        long hold = 0, sum = 0; int mx = 0;
        long[] z = new long[6];
        long w = Math.max(1000L, (to - from + POINTS - 1) / POINTS);
        long[] bs = new long[POINTS + 1]; int[] bn = new int[POINTS + 1];
        for (int i = 0; i < u.size(); i++) {
            long[] x = u.get(i);
            long h = Math.min(gapMs, (i + 1 < u.size() ? u.get(i + 1)[0] : to) - x[0]);
            if (h <= 0) h = 1;
            hold += h; sum += h * x[1];
            if (x[1] > mx) mx = (int) x[1];
            z[zone((int) x[1], max)] += h;
            int k = (int) Math.min(POINTS - 1, (x[0] - from) / w);
            bs[k] += x[1]; bn[k]++;
        }
        StringBuilder o = new StringBuilder("{\"a\":").append(Math.round((double) sum / hold)).append(",\"m\":").append(mx).append(",\"n\":").append(u.size())
                .append(",\"s\":").append(Math.round(hold / 1000.0));
        if (max > 0) {
            o.append(",\"x\":").append(max).append(",\"z\":[");
            for (int i = 1; i <= 5; i++) o.append(i > 1 ? "," : "").append(Math.round(z[i] / 1000.0));
            o.append(']');
        }
        o.append(",\"p\":[");
        boolean first = true;
        for (int k = 0; k < POINTS; k++) if (bn[k] > 0) {
            if (!first) o.append(',');
            first = false;
            o.append((k * w + w / 2) / 1000).append(',').append(Math.round((double) bs[k] / bn[k]));
        }
        return o.append("]}").toString();
    }

    private static final Comparator<long[]> FIRST = new Comparator<long[]>() {
        public int compare(long[] x, long[] y) { return x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : 0; }
    };

    /* ================= Schlaf-Zusammenfassung ================= */
    /** Eine Schlafsitzung; stages: {Beginn, Ende, Art} mit den Arten von Health Connect (1/3/7 wach, 2/4/5/6 Schlaf, 0 unbekannt). */
    static final class Ses {
        final long s, e; final String src; final long[][] st;
        Ses(long s, long e, String src, long[][] st) { this.s = s; this.e = e; this.src = src == null ? "" : src; this.st = st == null ? new long[0][] : st; }
    }
    private static final class Block { long s, e, sleep; }
    private static final class Night { String src; long s, e, sleep; boolean stages; final ArrayList<Block> naps = new ArrayList<Block>(); double score() { return sleep * (stages ? 1.6 : 1); } }

    static boolean asleep(long type) { return type == 2 || type == 4 || type == 5 || type == 6; }
    static boolean awake(long type) { return type == 1 || type == 3 || type == 7; }

    /** Vereinigung überlappender Abschnitte, sortiert. */
    static List<long[]> union(List<long[]> in) {
        ArrayList<long[]> a = new ArrayList<long[]>();
        for (long[] x : in) if (x[1] > x[0]) a.add(new long[]{x[0], x[1]});
        Collections.sort(a, FIRST);
        ArrayList<long[]> o = new ArrayList<long[]>();
        for (long[] x : a) {
            long[] l = o.isEmpty() ? null : o.get(o.size() - 1);
            if (l != null && x[0] <= l[1]) l[1] = Math.max(l[1], x[1]); else o.add(x);
        }
        return o;
    }
    static List<long[]> minus(List<long[]> a, List<long[]> b) {
        List<long[]> cur = union(a);
        for (long[] y : union(b)) {
            ArrayList<long[]> nx = new ArrayList<long[]>();
            for (long[] x : cur) {
                if (y[1] <= x[0] || y[0] >= x[1]) { nx.add(x); continue; }
                if (y[0] > x[0]) nx.add(new long[]{x[0], y[0]});
                if (y[1] < x[1]) nx.add(new long[]{y[1], x[1]});
            }
            cur = nx;
        }
        return cur;
    }
    static boolean hasSleepStages(Ses x) { for (long[] q : x.st) if (asleep(q[2]) && q[1] > q[0]) return true; return false; }

    /** Echte Schlafabschnitte einer Sitzung: Schlafphasen, sonst die ganze Sitzung ohne gemeldete Wachphasen. */
    static List<long[]> sleepOf(Ses x) {
        ArrayList<long[]> sl = new ArrayList<long[]>(), wk = new ArrayList<long[]>();
        for (long[] q : x.st) {
            long a = Math.max(x.s, q[0]), b = Math.min(x.e, q[1]);
            if (b <= a) continue;
            if (asleep(q[2])) sl.add(new long[]{a, b}); else if (awake(q[2])) wk.add(new long[]{a, b});
        }
        if (sl.isEmpty()) sl.add(new long[]{x.s, x.e});
        return minus(sl, wk);
    }

    static final long JOIN = 30 * MIN, NIGHT_GAP = 3 * HOUR, NIGHT_MIN = 90 * MIN;

    /** Letzte Nacht einer Quelle: längster Block mit Mitte zwischen 20 und 10 Uhr, der am Tag d0 endet, dazu nahe Blöcke derselben Nacht (höchstens 3 h Abstand). */
    private static Night nightOf(String src, List<Ses> all, long d0) {
        ArrayList<Ses> L = new ArrayList<Ses>(all);
        Collections.sort(L, new Comparator<Ses>() { // die beste Fassung zuerst: mit Phasen, dann die längere
            public int compare(Ses a, Ses b) {
                boolean x = hasSleepStages(a), y = hasSleepStages(b);
                if (x != y) return x ? -1 : 1;
                return (b.e - b.s) < (a.e - a.s) ? -1 : (b.e - b.s) > (a.e - a.s) ? 1 : 0;
            }
        });
        ArrayList<long[]> ext = new ArrayList<long[]>(), sl = new ArrayList<long[]>();
        boolean stages = false;
        for (Ses x : L) { // doppelte Sitzungen: nur der Teil außerhalb der schon gezählten
            List<long[]> add = minus(sleepOf(x), ext);
            if (!add.isEmpty() && hasSleepStages(x)) stages = true;
            sl.addAll(add);
            ext.add(new long[]{x.s, x.e});
        }
        ArrayList<Block> bl = new ArrayList<Block>();
        for (long[] x : union(ext)) {
            Block l = bl.isEmpty() ? null : bl.get(bl.size() - 1);
            if (l != null && x[0] - l.e <= JOIN) l.e = Math.max(l.e, x[1]);
            else { l = new Block(); l.s = x[0]; l.e = x[1]; bl.add(l); }
        }
        for (long[] x : union(sl)) for (Block l : bl) if (x[0] >= l.s && x[1] <= l.e) { l.sleep += x[1] - x[0]; break; }
        Block main = null;
        for (Block x : bl) if (x.e > d0 && core(x, d0) && (main == null || x.sleep > main.sleep)) main = x;
        Night n = new Night(); n.src = src; n.stages = stages;
        ArrayList<Block> used = new ArrayList<Block>();
        if (main != null) {
            n.s = main.s; n.e = main.e; n.sleep = main.sleep; used.add(main);
            for (boolean again = true; again; ) {
                again = false;
                for (Block x : bl) if (!used.contains(x) && core(x, d0) && x.s - n.e <= NIGHT_GAP && n.s - x.e <= NIGHT_GAP) {
                    n.s = Math.min(n.s, x.s); n.e = Math.max(n.e, x.e); n.sleep += x.sleep; used.add(x); again = true;
                }
            }
            if (n.sleep < NIGHT_MIN) { n.sleep = 0; n.s = n.e = 0; used.clear(); }
        }
        for (Block x : bl) if (!used.contains(x) && x.e > d0 && x.sleep >= MIN) n.naps.add(x);
        return n;
    }
    private static boolean core(Block x, long d0) { long m = (x.s + x.e) / 2; return m >= d0 - 4 * HOUR && m <= d0 + 10 * HOUR; }

    /** Schlaf der Nacht auf den Tag, der um d0 (Mitternacht, lokal) beginnt. Mehrere Quellen werden nie addiert: es zählt die beste (Schlafphasen vor reiner Dauer).
     *  JSON {"m":Minuten,"s":Beginn,"e":Ende,"st":true|false,"q":Quelle,"np":Minuten Nickerchen} – "m" fehlt ohne Nacht. */
    static String sleep(List<Ses> in, long d0) {
        java.util.LinkedHashMap<String, List<Ses>> by = new java.util.LinkedHashMap<String, List<Ses>>();
        for (Ses x : in) {
            if (x == null || x.e <= x.s || x.e - x.s > 24 * HOUR) continue;
            List<Ses> l = by.get(x.src);
            if (l == null) by.put(x.src, l = new ArrayList<Ses>());
            l.add(x);
        }
        Night best = null;
        ArrayList<Night> all = new ArrayList<Night>();
        for (java.util.Map.Entry<String, List<Ses>> e : by.entrySet()) {
            Night n = nightOf(e.getKey(), e.getValue(), d0);
            all.add(n);
            if (n.sleep > 0 && (best == null || n.score() > best.score())) best = n;
        }
        ArrayList<Block> naps = new ArrayList<Block>();
        if (best != null) naps.addAll(best.naps);
        for (Night n : all) if (n != best) for (Block x : n.naps) {
            boolean dup = best != null && x.s < best.e + NIGHT_GAP && x.e > best.s - NIGHT_GAP;
            for (Block y : naps) if (x.s < y.e && y.s < x.e) dup = true;
            if (!dup) naps.add(x);
        }
        long np = 0;
        for (Block x : naps) np += x.sleep;
        StringBuilder o = new StringBuilder("{");
        if (best != null) o.append("\"m\":").append(Math.round(best.sleep / (double) MIN)).append(",\"s\":").append(best.s).append(",\"e\":").append(best.e)
                .append(",\"st\":").append(best.stages).append(",\"q\":\"").append(best.src.replaceAll("[^A-Za-z0-9._-]", "")).append("\",");
        return o.append("\"np\":").append(Math.round(np / (double) MIN)).append('}').toString();
    }
}
