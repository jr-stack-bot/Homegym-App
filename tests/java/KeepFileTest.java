/* Homegym · Tests der Spiegeldatei KeepFile.java · @ Joschy
 * Aufruf (macht t62 selbst): javac -d /tmp/kf java/de/joschy/homegym/KeepFile.java tests/java/KeepFileTest.java && java -cp /tmp/kf de.joschy.homegym.KeepFileTest */
package de.joschy.homegym;

import java.io.File;
import java.io.FileOutputStream;
import java.io.RandomAccessFile;
import java.nio.file.Files;

public class KeepFileTest {
    static int bad = 0;
    static void ok(boolean c, String m) { if (!c) bad++; System.out.println((c ? "ok   " : "FAIL ") + m); }
    static String big(int n, char c) { char[] x = new char[n]; java.util.Arrays.fill(x, c); return "{\"p\":\"" + new String(x) + "\"}"; }

    public static void main(String[] a) throws Exception {
        if (a.length > 1) { child(new File(a[1])); return; }
        File d = Files.createTempDirectory("hg-keep").toFile(), f = new File(d, "stand.txt"), t = new File(d, "stand.neu");
        KeepFile k = new KeepFile(d);
        ok(k.nr() == -1 && k.text().equals(""), "leer: keine Nummer, kein Text");
        String s = "{\"n\":\"Übung – „ä“ \uD83D\uDCAA\"}";
        k.put(s, 7);
        ok(k.nr() == 7 && k.text().equals(s) && !t.exists(), "schreiben und lesen, auch mit Umlauten");
        ok(new KeepFile(d).nr() == 7 && new KeepFile(d).text().equals(s), "neuer Prozess liest denselben Stand");
        int w = k.writes; long t0 = System.nanoTime();
        for (int i = 0; i < 200; i++) k.put(big(2400000, 'a'), 100 + i);
        long ms = (System.nanoTime() - t0) / 1000000L;
        k.flush(5000);
        ok(k.nr() == 299 && k.writes - w <= 4, "200 Stände zu 2,4 MB: zusammengefasst auf " + (k.writes - w) + " Schreibvorgänge, der letzte zählt (" + ms + " ms mit Erzeugen)");
        w = k.writes; k.put("{\"x\":1}", 300);
        long s0 = System.currentTimeMillis(); while (k.writes == w && System.currentTimeMillis() - s0 < 5000) Thread.sleep(20);
        long dt = System.currentTimeMillis() - s0;
        ok(k.writes == w + 1 && dt >= 700 && dt < 2500, "ohne flush von selbst nach rund 1 s (" + dt + " ms)");
        k.put("{\"x\":2}", 301); t0 = System.currentTimeMillis(); boolean fl = k.flush(2000);
        ok(fl && System.currentTimeMillis() - t0 < 700, "Hintergrund: flush schreibt sofort");
        /* Abbruch mitten im Schreiben */
        FileOutputStream o = new FileOutputStream(t); o.write("HG1 999 50 1\n{\"halb".getBytes("UTF-8")); o.close();
        ok(new KeepFile(d).nr() == 301 && new KeepFile(d).text().equals("{\"x\":2}"), "halbe Zwischendatei: der vorige Stand gilt");
        k.put("{\"x\":3}", 302); ok(k.nr() == 302 && !t.exists(), "danach geht es normal weiter");
        /* kaputte Datei */
        RandomAccessFile r = new RandomAccessFile(f, "rw"); r.setLength(f.length() - 2); r.close();
        ok(new KeepFile(d).text().equals(""), "abgeschnitten: wird nicht gelesen");
        k.put("{\"x\":44}", 303); k.flush(2000); r = new RandomAccessFile(f, "rw"); r.seek(f.length() - 3); r.write('9'); r.close();
        ok(new KeepFile(d).text().equals(""), "verändert (Prüfsumme): wird nicht gelesen");
        o = new FileOutputStream(f); o.write("quatsch".getBytes()); o.close();
        ok(new KeepFile(d).nr() == -1 && new KeepFile(d).text().equals(""), "fremder Inhalt: wird nicht gelesen");
        k.put("{\"x\":5}", 304); ok(k.nr() == 304, "kaputte Datei wird vom nächsten Stand ersetzt");
        /* löschen */
        k.put("{\"x\":6}", 305); ok(k.drop() && !f.exists(), "löschen, auch den wartenden Stand");
        Thread.sleep(1300); ok(!f.exists() && k.nr() == -1, "nach dem Löschen taucht nichts wieder auf");
        k.put("{\"x\":7}", 306); ok(k.nr() == 306, "nach dem Löschen wieder normal");
        /* nicht beschreibbar */
        KeepFile no = new KeepFile(new File(d, "gibtsnicht")); no.put("{\"x\":1}", 1);
        ok(no.flush(2000) && no.nr() == -1 && no.text().equals(""), "Ordner nicht beschreibbar: kein Fehler nach außen");
        /* echter Abschuss: Kindprozess schreibt pausenlos, wird hart beendet; danach muss immer ein ganzer Stand da sein */
        File c = new File(d, "kind"); c.mkdirs(); int good = 0; long last = 0; boolean up = true;
        for (int i = 0; i < 12; i++) {
            Process p = new ProcessBuilder(System.getProperty("java.home") + "/bin/java", "-cp", System.getProperty("java.class.path"), "de.joschy.homegym.KeepFileTest", "kind", c.getPath()).start();
            Thread.sleep(450 + i * 37); p.destroyForcibly().waitFor();
            KeepFile x = new KeepFile(c); long nr = x.nr(); String tx = x.text();
            if (nr >= 0 && tx.startsWith("{\"nr\":" + nr + ",") && tx.endsWith("}")) good++; if (nr < last) up = false; last = nr;
        }
        ok(good == 12 && up, "12-mal mitten im Schreiben hart beendet: immer ein ganzer Stand (" + good + "/12, zuletzt Nummer " + last + ")");
        System.out.println(bad == 0 ? "ALL OK" : "FAILS: " + bad);
        System.exit(bad == 0 ? 0 : 1);
    }

    static void child(File d) {
        KeepFile k = new KeepFile(d); long n = Math.max(0, k.nr()); String p = big(3000000, 'b');
        while (true) { n++; k.put("{\"nr\":" + n + ",\"q\":" + p + "}", n); k.flush(5000); }
    }
}
