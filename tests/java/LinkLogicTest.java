/* Homegym · Tests der Rechenlogik von LinkLogic.java · @ Joschy
 * Aufruf (macht t54 selbst): javac -d /tmp/ll java/de/joschy/homegym/LinkLogic.java tests/java/LinkLogicTest.java && java -cp /tmp/ll de.joschy.homegym.LinkLogicTest */
package de.joschy.homegym;

import java.io.FileNotFoundException;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.TimeZone;

public class LinkLogicTest {
    static int bad = 0;
    static void eq(Object got, Object want, String m) {
        boolean ok = String.valueOf(got).equals(String.valueOf(want));
        if (!ok) bad++;
        System.out.println((ok ? "ok   " : "FAIL ") + m + (ok ? "" : ": " + got + " statt " + want));
    }
    static byte[] b(int... x) { byte[] o = new byte[x.length]; for (int i = 0; i < o.length; i++) o[i] = (byte) x[i]; return o; }

    static final long D0 = 1766358000000L; // 22.12.2025 00:00 Berlin
    static long at(double h) { return D0 + Math.round(h * 3600000); }
    static long[] st(double a, double b, int t) { return new long[]{at(a), at(b), t}; }
    static LinkLogic.Ses ses(String src, double a, double b, long[]... s) { return new LinkLogic.Ses(at(a), at(b), src, s); }
    static String sleep(LinkLogic.Ses... s) { return LinkLogic.sleep(Arrays.asList(s), D0); }
    static String num(String j, String k) { java.util.regex.Matcher m = java.util.regex.Pattern.compile("\"" + k + "\":(-?[0-9]+)").matcher(j); return m.find() ? m.group(1) : "-"; }

    static long[][] rec(String s, String k) throws IOException { return LinkLogic.readRec(new java.io.BufferedReader(new java.io.StringReader(s)), k, 30000); }

    public static void main(String[] a) throws Exception {
        /* ---- Pulspaket ---- */
        eq(LinkLogic.parseHr(b(0, 72)), 72, "8 Bit");
        eq(LinkLogic.parseHr(b(0, 200)), 200, "8 Bit über 127 (ohne Vorzeichen)");
        eq(LinkLogic.parseHr(b(1, 0x90, 0)), 144, "16 Bit, kleines Ende zuerst");
        eq(LinkLogic.parseHr(b(1, 0, 1)), LinkLogic.HR_BAD, "16 Bit 256 = unsinnig");
        eq(LinkLogic.parseHr(b(6, 80)), 80, "Kontakt gemeldet und vorhanden");
        eq(LinkLogic.parseHr(b(4, 80)), LinkLogic.HR_NOCONTACT, "Kontakt gemeldet, keiner da");
        eq(LinkLogic.parseHr(b(2, 80)), 80, "Kontaktbit ohne Unterstützung wird ignoriert");
        eq(LinkLogic.parseHr(b(0x1E, 95, 10, 0, 0x20, 3)), 95, "mit Energie und RR-Abständen dahinter");
        eq(LinkLogic.parseHr(b(0, 0)), LinkLogic.HR_BAD, "0 = kein Wert");
        eq(LinkLogic.parseHr(b(1, 80)), LinkLogic.HR_BAD, "16 Bit abgeschnitten");
        eq(LinkLogic.parseHr(b(0)) + LinkLogic.parseHr(null) + LinkLogic.parseHr(b()), -3, "leer/null");
        /* ---- Wiederverbinden ---- */
        StringBuilder w = new StringBuilder();
        for (int i = 0; i < 9; i++) w.append(LinkLogic.backoff(i) / 1000).append(' ');
        eq(w.toString().trim(), "0 2 4 8 16 32 60 60 60", "Abstände wachsen bis 60 s");
        eq(LinkLogic.backoff(1000000), 60000, "auch nach sehr vielen Versuchen");
        /* ---- Zonen und Zusammenfassung ---- */
        eq("" + LinkLogic.zone(89, 180) + LinkLogic.zone(90, 180) + LinkLogic.zone(108, 180) + LinkLogic.zone(126, 180) + LinkLogic.zone(144, 180) + LinkLogic.zone(162, 180) + LinkLogic.zone(210, 180) + LinkLogic.zone(100, 0), "01234550", "Zonengrenzen 50/60/70/80/90 %");
        long[] t = new long[3600]; int[] h = new int[3600];
        for (int i = 0; i < 3600; i++) { t[i] = i * 1000L; h[i] = i < 1800 ? 100 : 160; }
        String p = LinkLogic.pulse(t, h, 3600, 0, 3600000, 180, 10000);
        eq(num(p, "a") + "/" + num(p, "m") + "/" + num(p, "n") + "/" + num(p, "s"), "130/160/3600/3600", "Ø/max/Anzahl/Sekunden");
        eq(p.contains("\"z\":[1800,0,0,1800,0]"), true, "Zeit je Zone");
        eq(p.substring(p.indexOf("\"p\":[") + 5).split(",").length, 240, "120 Verlaufspunkte (Paare)");
        eq(LinkLogic.pulse(new long[]{0, 1000, 600000}, new int[]{100, 100, 160}, 3, 0, 601000, 0, 10000), "{\"a\":105,\"m\":160,\"n\":3,\"s\":12,\"p\":[2,100,598,160]}", "Aussetzer: Werte gelten höchstens 10 s, ohne Maximalpuls keine Zonen");
        eq(LinkLogic.pulse(new long[]{3000, 1000, 1000}, new int[]{110, 90, 90}, 3, 0, 4000, 0, 10000).startsWith("{\"a\":97,\"m\":110,\"n\":2"), true, "unsortiert und doppelt");
        eq(LinkLogic.pulse(new long[]{5}, new int[]{0}, 1, 0, 10, 180, 1000) + LinkLogic.pulse(t, h, 0, 0, 10, 180, 1000) + LinkLogic.pulse(t, h, 9, 10, 10, 0, 1), "", "ohne brauchbare Werte leer");
        eq(num(LinkLogic.pulse(t, h, 3600, 1800000, 3599000, 180, 10000), "a"), "160", "nur der Trainingszeitraum");
        /* ---- gesicherte Aufzeichnung (App-Neustart) ---- */
        eq(Arrays.deepToString(rec("t5\n1000 90\n2000 95\n30", "t5")), "[[1000, 2000], [90, 95]]", "Aufzeichnung gelesen, abgeschnittene Zeile fällt weg");
        eq(Arrays.deepToString(rec("t5\n1000 90\nx y\n2000 999\n 7\n3000 91", "t5")), "[[1000, 3000], [90, 91]]", "kaputte Zeilen fallen weg");
        eq(rec("t4\n1000 90", "t5") == null && rec("", "t5") == null && rec("t5\n", "t5") == null, true, "anderes Training oder leer: nichts");
        /* ---- Schlaf ---- */
        eq(num(sleep(ses("band", -1.5, 6, st(-1.5, 2, 4), st(2, 2.5, 1), st(2.5, 6, 5))), "m"), "420", "Wachphase zählt nicht (7,5 h im Bett, 7 h Schlaf)");
        eq(num(sleep(ses("band", -1.5, 6)), "m"), "450", "ohne Phasen = Sitzungsdauer");
        eq(num(sleep(ses("band", -1.5, 6, st(1, 1.5, 7))), "m"), "420", "nur Wachphasen gemeldet: Dauer minus wach");
        eq(num(sleep(ses("band", -1.5, 6, st(-1.5, 6, 0))), "m"), "450", "nur „unbekannt“ = Sitzungsdauer");
        eq(num(sleep(ses("band", -1.5, 6, st(-1.5, 6, 2)), ses("band", -1.5, 6, st(-1.5, 6, 2))), "m"), "450", "gleiche Sitzung doppelt");
        eq(num(sleep(ses("band", -1.5, 6, st(-1.5, 5.5, 2), st(5.5, 6, 1)), ses("band", -1.5, 5)), "m"), "420", "alte Teilfassung derselben Nacht zählt nicht dazu");
        String two = sleep(ses("google", -2, 7), ses("band", -1.5, 6, st(-1.5, 2, 4), st(2, 2.5, 3), st(2.5, 6, 6)));
        eq(num(two, "m") + two.contains("\"q\":\"band\""), "420true", "zwei Quellen: die mit Phasen, nicht addiert");
        eq(num(sleep(ses("a", -1.5, 6), ses("b", 6.2, 7)), "m"), "450", "zweite Quelle hängt nichts an");
        eq(num(sleep(ses("kurz", 3, 5, st(3, 5, 2)), ses("lang", -1.5, 6)), "m"), "450", "lückenhafte Quelle mit Phasen verdrängt die ganze Nacht nicht");
        String brk = sleep(ses("band", -2, 1), ses("band", 3.5, 6));
        eq(num(brk, "m") + "/" + num(brk, "np"), "330/0", "unterbrochene Nacht zusammengezählt");
        String nap = sleep(ses("band", -1.5, 6), ses("band", 14, 14.75));
        eq(num(nap, "m") + "/" + num(nap, "np"), "450/45", "Nickerchen getrennt");
        String eve = sleep(ses("band", -5, -4.25), ses("band", -1.75, 6));
        eq(num(eve, "m") + "/" + num(eve, "np"), "465/0", "Nickerchen am Vorabend gehört nicht zur Nacht");
        String only = sleep(ses("band", 14, 16));
        eq(num(only, "m") + "/" + num(only, "np"), "-/120", "nur Mittagsschlaf: keine Nacht");
        eq(num(sleep(ses("band", 0.5, 1.5)), "m"), "-", "unter 90 min (noch nicht fertig übertragen): kein Vorschlag");
        eq(sleep(ses("band", 6, 5), ses("band", -30, 6)), "{\"np\":0}", "kaputte Sitzungen");
        eq(num(sleep(ses("band", -26, -18)), "m"), "-", "vorletzte Nacht zählt nicht");
        eq(num(sleep(ses("band", 3, 11)), "m"), "480", "spät ins Bett");
        eq(LinkLogic.reviveOk(5000) + "," + LinkLogic.reviveOk(6000) + "," + LinkLogic.reviveOk(7000) + "," + LinkLogic.reviveOk(70000) + "," + LinkLogic.reviveOk(71000) + "," + LinkLogic.reviveOk(72000), "true,true,false,true,true,false", "WebView-Absturz: höchstens zweimal je Minute neu laden");
        /* ---- Dateien ---- */
        TimeZone z = TimeZone.getTimeZone("Europe/Berlin");
        eq(LinkLogic.stem(D0, z), "homegym-auto-2025-12-22_000000", "Dateiname");
        eq(LinkLogic.NAME.matcher(LinkLogic.stem(D0, z) + ".json").matches(), true, "Name passt zum Muster");
        eq(LinkLogic.freeStem(D0, z, Arrays.asList("homegym-auto-2025-12-22_000000.json", "homegym-auto-2025-12-22_000001.tmp")), "homegym-auto-2025-12-22_000002", "belegte Sekunden");
        List<String> n = new ArrayList<String>();
        for (int i = 1; i <= 13; i++) n.add(String.format("homegym-auto-2025-12-%02d_183000.json", i));
        n.addAll(Arrays.asList("homegym-backup.json", "homegym-auto-2025-12-01_183000 (1).json", "homegym-auto-2025-12-01.json", "urlaub.jpg", "xhomegym-auto-2025-01-01_000000.json", "homegym-auto-2025-01-01_000000.json.bak", "homegym-auto-2025-01-01_000000.tmp"));
        eq(LinkLogic.toDelete(n, 10, "homegym-auto-2025-12-13_183000.json"), "[homegym-auto-2025-12-02_183000.json, homegym-auto-2025-12-03_183000.json]", "Rotation: 10 bleiben und der erste des Monats, fremde Dateien nie");
        { // 3.34: drei Jahre lang jeden Tag sichern und jedes Mal aufräumen
            List<String> k = new ArrayList<String>();
            java.util.Calendar c = java.util.Calendar.getInstance(z); c.setTimeInMillis(D0); c.set(java.util.Calendar.HOUR_OF_DAY, 7);
            boolean fine = true;
            for (int i = 0; i < 1096; i++) { String f = LinkLogic.stem(c.getTimeInMillis(), z) + ".json"; k.add(f); k.removeAll(LinkLogic.toDelete(k, 10, f)); fine &= k.contains(f) && k.size() <= 22; c.add(java.util.Calendar.DAY_OF_YEAR, 1); }
            java.util.Collections.sort(k); int firsts = 0; for (String x : k) if (x.contains("-01_")) firsts++;
            eq(fine + "/" + k.size() + "/" + firsts, "true/21/12", "Rotation über 3 Jahre: 10 neueste und 12 Monatserste, nie mehr als 22 (22.12.: der Monatserste 1.12. zählt extra)");
            eq(k.get(0).substring(13, 23), "2028-01-01", "Rotation: ältester Stand ist fast ein Jahr alt");
            List<String> bad = new ArrayList<String>(Arrays.asList("homegym-auto-2026-01-02_070000.json", "homegym-auto-2026-02-01_070000.json"));
            for (int i = 1; i <= 28; i++) { String f = String.format("homegym-auto-2026-03-%02d_070000.json", i); bad.add(f); bad.removeAll(LinkLogic.toDelete(bad, 10, f)); }
            eq(bad.contains("homegym-auto-2026-01-02_070000.json") && bad.contains("homegym-auto-2026-02-01_070000.json"), true, "vier Wochen lang schlechte Stände verdrängen die guten der Vormonate nicht");
        }
        eq(LinkLogic.toDelete(n, 10, "homegym-auto-2025-12-01_183000.json").contains("homegym-auto-2025-12-01_183000.json"), false, "gerade geschriebene Datei bleibt (Uhr zurückgestellt)");
        eq(LinkLogic.toDelete(n.subList(0, 9), 10, null) + "" + LinkLogic.toDelete(new ArrayList<String>(), 10, null), "[][]", "unter 10: nichts löschen");
        eq(LinkLogic.errorCode(new IOException("write failed", new IOException("ENOSPC (No space left on device)"))) + LinkLogic.errorCode(new SecurityException("x")) + LinkLogic.errorCode(new FileNotFoundException("x")) + LinkLogic.errorCode(new IOException("x")), "fullpermdirio", "Fehlerarten");
        System.out.println(bad == 0 ? "ALL OK" : "FAILS: " + bad);
        System.exit(bad == 0 ? 0 : 1);
    }
}
