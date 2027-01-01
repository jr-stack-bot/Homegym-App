/* Homegym · Automatisches Backup in einen selbst gewählten Ordner · @ Joschy */
package de.joschy.homegym;

import android.content.ContentResolver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.UriPermission;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.DocumentsContract;
import android.provider.DocumentsContract.Document;
import java.io.ByteArrayOutputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.TimeZone;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/** Ordner per ACTION_OPEN_DOCUMENT_TREE (dauerhafte Freigabe, keine Speicher-Berechtigung). Ablauf je Sicherung: vollständig in „….tmp“ schreiben, zurücklesen und
 *  vergleichen, in „….json“ umbenennen, nochmals prüfen, erst dann alte eigene Stände über 10 hinaus löschen. Alles auf einem eigenen Thread, eine Sicherung nach der anderen.
 *  Einstellung und Status gehören zum Gerät (SharedPreferences „homegym_link“), nicht in die Backup-Datei. */
final class AutoBackup {
    private AutoBackup() { }
    static final int KEEP = 10;
    static final String PREFS = "homegym_link";
    private static final ExecutorService EX = Executors.newSingleThreadExecutor();
    private static final int RW = Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_GRANT_WRITE_URI_PERMISSION;

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences(PREFS, Context.MODE_PRIVATE); }

    static Intent chooser() {
        return new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).addFlags(RW | Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
    }

    /** Ergebnis der Ordnerauswahl: Freigabe dauerhaft übernehmen, alte Freigabe zurückgeben. */
    static void chosen(final Context c, final Uri tree) {
        EX.execute(new Runnable() { public void run() {
            try {
                ContentResolver cr = c.getContentResolver();
                cr.takePersistableUriPermission(tree, RW);
                String old = prefs(c).getString("bkTree", null);
                if (old != null && !old.equals(tree.toString())) release(cr, old);
                Uri root = DocumentsContract.buildDocumentUriUsingTree(tree, DocumentsContract.getTreeDocumentId(tree));
                String name = null;
                try { name = field(cr, root, Document.COLUMN_DISPLAY_NAME); } catch (Throwable t) { }
                if (name == null || name.length() == 0) { String id = DocumentsContract.getTreeDocumentId(tree); name = id.substring(id.lastIndexOf(':') + 1); }
                prefs(c).edit().putString("bkTree", tree.toString()).putString("bkName", name).remove("bkErr").remove("bkErrT").remove("bkPick").commit();
                LinkBridge.emit("bkFolder", status(c));
            } catch (Throwable t) { // 3.38: eigener Fehler, ein schon gesetzter Ordner bleibt und sichert weiter
                prefs(c).edit().putString("bkPick", LinkLogic.errorCode(t)).commit();
                LinkBridge.emit("bkPick", status(c));
            }
        } });
    }

    /** Neue Wahl: der alte Hinweis ist erledigt. */
    static Intent choose(Context c) { prefs(c).edit().remove("bkPick").commit(); return chooser(); }

    static void forget(final Context c) {
        final String old = prefs(c).getString("bkTree", null);
        prefs(c).edit().remove("bkTree").remove("bkName").remove("bkErr").remove("bkErrT").remove("bkPick").commit();
        if (old != null) EX.execute(new Runnable() { public void run() { release(c.getContentResolver(), old); } });
    }
    private static void release(ContentResolver cr, String uri) { try { cr.releasePersistableUriPermission(Uri.parse(uri), RW); } catch (Throwable t) { } }

    private static boolean granted(Context c, String tree) {
        for (UriPermission p : c.getContentResolver().getPersistedUriPermissions())
            if (p.getUri().toString().equals(tree) && p.isWritePermission() && p.isReadPermission()) return true;
        return false;
    }

    /** {"set","name","last","check","err"} – err: perm | dir | full | io; "pick" = Fehler bei der Ordnerwahl (gleiche Codes) */
    static String status(Context c) {
        try {
            SharedPreferences sp = prefs(c);
            String tree = sp.getString("bkTree", null), err = sp.getString("bkErr", null);
            JSONObject o = new JSONObject().put("set", tree != null).put("name", sp.getString("bkName", "")).put("last", sp.getLong("bkLast", 0)).put("check", sp.getString("bkCheck", ""));
            if (tree != null && !granted(c, tree)) err = "perm";
            if (tree != null && err != null) o.put("err", err);
            String pick = sp.getString("bkPick", null);
            if (pick != null) o.put("pick", pick); // 3.38: die letzte Wahl eines Ordners scheiterte
            return o.toString();
        } catch (Throwable t) { return "{}"; }
    }

    static void write(final Context c, final String json, final String reason) {
        EX.execute(new Runnable() { public void run() {
            try {
                String tree = prefs(c).getString("bkTree", null);
                if (tree == null) return;
                if (json == null || !json.startsWith("{\"app\":\"homegym\"") || !json.endsWith("}")) throw new IOException("kein Backup");
                if (!granted(c, tree)) throw new SecurityException("Freigabe fehlt");
                save(c.getContentResolver(), Uri.parse(tree), json.getBytes("UTF-8"));
                SharedPreferences.Editor e = prefs(c).edit().putLong("bkLast", System.currentTimeMillis()).remove("bkErr").remove("bkErrT");
                if ("check".equals(reason)) e.putString("bkCheck", Reminder.today());
                e.commit();
                LinkBridge.emit("bk", status(c));
            } catch (Throwable t) { fail(c, t); }
        } });
    }
    private static void fail(Context c, Throwable t) {
        prefs(c).edit().putString("bkErr", LinkLogic.errorCode(t)).putLong("bkErrT", System.currentTimeMillis()).commit();
        LinkBridge.emit("bk", status(c));
    }

    private static void save(ContentResolver cr, Uri tree, byte[] data) throws Exception {
        String rootId = DocumentsContract.getTreeDocumentId(tree);
        Uri root = DocumentsContract.buildDocumentUriUsingTree(tree, rootId);
        if (field(cr, root, Document.COLUMN_DOCUMENT_ID) == null) throw new FileNotFoundException("Ordner fehlt");
        Map<String, Uri> have = list(cr, tree, rootId);
        String stem = LinkLogic.freeStem(System.currentTimeMillis(), TimeZone.getDefault(), have.keySet());
        Uri tmp = DocumentsContract.createDocument(cr, root, "application/octet-stream", stem + ".tmp");
        if (tmp == null) throw new IOException("Datei nicht angelegt");
        Uri done = null;
        boolean ok = false;
        try {
            put(cr, tmp, data);
            if (!same(cr, tmp, data)) throw new IOException("Prüfung fehlgeschlagen");
            String fin = stem + ".json";
            try { done = DocumentsContract.renameDocument(cr, tmp, fin); } catch (UnsupportedOperationException e) { done = null; } catch (IllegalArgumentException e) { done = null; }
            if (done == null) { // Anbieter kann nicht umbenennen: Zieldatei schreiben und ebenso prüfen
                done = DocumentsContract.createDocument(cr, root, "application/json", fin);
                if (done == null) throw new IOException("Datei nicht angelegt");
                put(cr, done, data);
                drop(cr, tmp);
            }
            if (!fin.equals(field(cr, done, Document.COLUMN_DISPLAY_NAME)) || !same(cr, done, data)) throw new IOException("Prüfung fehlgeschlagen");
            ok = true;
            Map<String, Uri> now = list(cr, tree, rootId);
            for (String n : LinkLogic.toDelete(now.keySet(), KEEP, fin)) drop(cr, now.get(n));
            for (Map.Entry<String, Uri> e : now.entrySet()) if (LinkLogic.TMP.matcher(e.getKey()).matches()) drop(cr, e.getValue()); // Reste abgebrochener Sicherungen
        } finally {
            if (!ok) { drop(cr, tmp); if (done != null && !done.equals(tmp)) drop(cr, done); }
        }
    }

    private static void put(ContentResolver cr, Uri u, byte[] data) throws IOException {
        ParcelFileDescriptor fd = cr.openFileDescriptor(u, "w");
        if (fd == null) throw new IOException("Datei nicht beschreibbar");
        FileOutputStream os = new ParcelFileDescriptor.AutoCloseOutputStream(fd);
        try { os.write(data); os.flush(); try { os.getFD().sync(); } catch (java.io.SyncFailedException e) { } } finally { os.close(); }
    }
    private static boolean same(ContentResolver cr, Uri u, byte[] data) throws IOException {
        InputStream in = cr.openInputStream(u);
        if (in == null) return false;
        try {
            ByteArrayOutputStream bo = new ByteArrayOutputStream(data.length + 16);
            byte[] b = new byte[16384]; int n;
            while ((n = in.read(b)) > 0 && bo.size() <= data.length) bo.write(b, 0, n);
            return Arrays.equals(bo.toByteArray(), data);
        } finally { in.close(); }
    }
    private static void drop(ContentResolver cr, Uri u) { try { if (u != null) DocumentsContract.deleteDocument(cr, u); } catch (Throwable t) { } }

    private static String field(ContentResolver cr, Uri u, String col) {
        Cursor c = cr.query(u, new String[]{col}, null, null, null);
        if (c == null) return null;
        try { return c.moveToFirst() ? c.getString(0) : null; } finally { c.close(); }
    }
    private static Map<String, Uri> list(ContentResolver cr, Uri tree, String id) throws IOException {
        Map<String, Uri> o = new LinkedHashMap<String, Uri>();
        Cursor c = cr.query(DocumentsContract.buildChildDocumentsUriUsingTree(tree, id), new String[]{Document.COLUMN_DOCUMENT_ID, Document.COLUMN_DISPLAY_NAME}, null, null, null);
        if (c == null) throw new FileNotFoundException("Ordner nicht lesbar");
        try { while (c.moveToNext()) if (c.getString(1) != null) o.put(c.getString(1), DocumentsContract.buildDocumentUriUsingTree(tree, c.getString(0))); } finally { c.close(); }
        return o;
    }
}
