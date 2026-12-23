/* Homegym 3.34 · @ Joschy – Spiegeldatei des Datenstands: reine Datei-Logik ohne Android-Klassen, mit „java“ testbar (tests/java/KeepFileTest.java) */
package de.joschy.homegym;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.zip.CRC32;

/** Die WebView schreibt localStorage verzögert auf die Platte, bei großen Ständen um viele Minuten. Wird die App hart beendet, fehlt dieser Teil. Deshalb liegt
 *  jeder Stand zusätzlich in „stand.txt“: erste Zeile „HG1 Nummer Länge Prüfsumme“, dahinter der JSON-Text.
 *  Ablauf: put() merkt sich nur den neuesten Stand (sofort zurück). Ein eigener Thread schreibt ihn spätestens nach WAIT ms, bei flush() sofort: erst „stand.neu“
 *  vollständig, dann umbenennen. Ein Abbruch mittendrin lässt den vorigen Stand heil. Jeder Fehler heißt: Datei bleibt, wie sie war, die App merkt nichts davon. */
class KeepFile {
    static final long WAIT = 1000;
    private static final String HEAD = "HG1 ";
    private final File file, tmp;
    /* unter „this“ */
    private String next;        // wartet auf das Schreiben
    private long nextNr;
    private long due;           // 0 = nichts geplant
    private boolean busy, now;
    private Thread th;
    int writes;                 // für die Tests

    KeepFile(File dir) { file = new File(dir, "stand.txt"); tmp = new File(dir, "stand.neu"); }

    /** Neuester Stand. Kostet nur einen Verweis, geschrieben wird später. */
    synchronized void put(String json, long nr) {
        if (json == null || json.length() == 0) return;
        next = json; nextNr = nr;
        if (due == 0) due = System.nanoTime() / 1000000L + WAIT;
        start();
        notifyAll();
    }

    /** Sofort schreiben; wait > 0: so lange höchstens darauf warten. true = nichts mehr offen. */
    synchronized boolean flush(long wait) {
        if (next == null && !busy) return true;
        now = true;
        notifyAll();
        long end = System.nanoTime() / 1000000L + wait, left;
        while ((next != null || busy) && (left = end - System.nanoTime() / 1000000L) > 0) {
            try { wait(left); } catch (InterruptedException e) { Thread.currentThread().interrupt(); break; }
        }
        return next == null && !busy;
    }

    private void start() {
        if (th != null) return;
        th = new Thread("hg-stand") { @Override public void run() { loop(); } };
        th.setDaemon(true);
        th.start();
    }

    private void loop() {
        while (true) {
            String t; long nr;
            synchronized (this) {
                try {
                    while (next == null) { now = false; wait(); }
                    long left;
                    while (next != null && !now && (left = due - System.nanoTime() / 1000000L) > 0) wait(left);
                } catch (InterruptedException e) { th = null; return; }
                if (next == null) continue; // inzwischen gelöscht
                t = next; nr = nextNr; next = null; due = 0; busy = true;
            }
            try { write(t, nr); } catch (Throwable e) { tmp.delete(); }
            synchronized (this) { busy = false; writes++; notifyAll(); }
        }
    }

    private void write(String t, long nr) throws IOException {
        byte[] b = t.getBytes("UTF-8");
        CRC32 c = new CRC32();
        c.update(b, 0, b.length);
        FileOutputStream os = new FileOutputStream(tmp);
        try {
            os.write((HEAD + nr + " " + b.length + " " + c.getValue() + "\n").getBytes("UTF-8"));
            os.write(b);
            os.flush();
            os.getFD().sync();
        } finally { os.close(); }
        if (!tmp.renameTo(file)) throw new IOException("umbenennen");
    }

    /** {Nummer, Länge, Prüfsumme} aus der ersten Zeile oder null. */
    private static long[] head(FileInputStream in) throws IOException {
        StringBuilder s = new StringBuilder();
        for (int x; (x = in.read()) != '\n'; ) { if (x < 0 || s.length() > 80) return null; s.append((char) x); }
        String[] p = s.toString().split(" ");
        if (p.length != 4 || !s.toString().startsWith(HEAD)) return null;
        try { return new long[]{Long.parseLong(p[1]), Long.parseLong(p[2]), Long.parseLong(p[3])}; } catch (NumberFormatException e) { return null; }
    }

    /** Nummer des gespeicherten Stands, -1 ohne brauchbare Datei. Liest nur die erste Zeile. */
    long nr() {
        flush(3000);
        if (!file.isFile()) return -1;
        try {
            FileInputStream in = new FileInputStream(file);
            try { long[] h = head(in); return h == null ? -1 : h[0]; } finally { in.close(); }
        } catch (Throwable t) { return -1; }
    }

    /** Gespeicherter Stand, "" wenn er fehlt, abgeschnitten oder verändert ist. */
    String text() {
        flush(3000);
        if (!file.isFile()) return "";
        try {
            FileInputStream in = new FileInputStream(file);
            try {
                long[] h = head(in);
                if (h == null || h[1] <= 0 || h[1] > 64L * 1024 * 1024 || h[1] > file.length()) return "";
                ByteArrayOutputStream bo = new ByteArrayOutputStream((int) h[1]);
                byte[] buf = new byte[65536];
                for (int n; (n = in.read(buf)) > 0; ) bo.write(buf, 0, n);
                byte[] b = bo.toByteArray();
                CRC32 c = new CRC32();
                c.update(b, 0, b.length);
                return b.length == h[1] && c.getValue() == h[2] ? new String(b, "UTF-8") : "";
            } finally { in.close(); }
        } catch (Throwable t) { return ""; }
    }

    /** „Alle Daten löschen“: auch ein noch wartender Stand verschwindet. true = nichts mehr da. */
    synchronized boolean drop() {
        next = null; due = 0;
        long end = System.nanoTime() / 1000000L + 3000, left;
        while (busy && (left = end - System.nanoTime() / 1000000L) > 0) {
            try { wait(left); } catch (InterruptedException e) { Thread.currentThread().interrupt(); break; }
        }
        tmp.delete();
        file.delete();
        return !file.exists() && !tmp.exists();
    }
}
