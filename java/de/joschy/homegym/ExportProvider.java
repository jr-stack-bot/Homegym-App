/* Homegym 3.24 · 3.28 · @ Joschy – liefert die Export-Datei (Verlauf, Monatsbericht, Kalender) aus dem Cache an die App, mit der Joschy teilt. Nicht exportiert, nur befristete Leserechte.
 * 3.28 (D5): zusätzlich genau eine Datei capture/capture.jpg, in die die Kamera-App das Foto schreibt (befristete Schreibrechte nur über das Kamera-Intent). */
package de.joschy.homegym;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.FileNotFoundException;

public class ExportProvider extends ContentProvider {
    static final String AUTH = "de.joschy.homegym.export";
    static final String CAP_NAME = "capture.jpg";

    /** only [A-Za-z0-9._-], no path parts */
    static String safeName(String n) {
        String s = n == null ? "" : n.replaceAll("[^A-Za-z0-9._-]", "_");
        while (s.startsWith(".")) s = s.substring(1);
        if (s.length() == 0) s = "homegym-verlauf.json";
        return s.length() > 80 ? s.substring(s.length() - 80) : s;
    }

    private boolean isCapture(Uri uri) {
        java.util.List<String> p = uri.getPathSegments();
        return p != null && p.size() == 2 && "capture".equals(p.get(0)) && CAP_NAME.equals(p.get(1));
    }

    private File capFile() {
        File d = new File(getContext().getCacheDir(), "capture");
        if (!d.isDirectory()) d.mkdirs();
        return new File(d, CAP_NAME);
    }

    private File fileOf(Uri uri) throws FileNotFoundException {
        if (isCapture(uri)) { File f = capFile(); if (!f.isFile()) throw new FileNotFoundException(CAP_NAME); return f; }
        String seg = uri.getLastPathSegment();
        if (seg == null || !seg.equals(safeName(seg))) throw new FileNotFoundException("name");
        File f = new File(new File(getContext().getCacheDir(), "export"), seg);
        if (!f.isFile()) throw new FileNotFoundException(seg);
        return f;
    }

    @Override public boolean onCreate() { return true; }

    @Override
    public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (isCapture(uri) && mode != null && mode.contains("w"))
            return ParcelFileDescriptor.open(capFile(), ParcelFileDescriptor.MODE_READ_WRITE | ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_TRUNCATE);
        if (mode != null && mode.contains("w")) throw new FileNotFoundException("read only");
        return ParcelFileDescriptor.open(fileOf(uri), ParcelFileDescriptor.MODE_READ_ONLY);
    }

    @Override
    public Cursor query(Uri uri, String[] proj, String sel, String[] args, String sort) {
        try {
            File f = fileOf(uri);
            String[] cols = proj != null ? proj : new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE};
            MatrixCursor c = new MatrixCursor(cols, 1);
            Object[] row = new Object[cols.length];
            for (int i = 0; i < cols.length; i++) {
                if (OpenableColumns.DISPLAY_NAME.equals(cols[i])) row[i] = f.getName();
                else if (OpenableColumns.SIZE.equals(cols[i])) row[i] = f.length();
            }
            c.addRow(row);
            return c;
        } catch (Throwable t) { return null; }
    }

    @Override
    public String getType(Uri uri) {
        String s = uri.getLastPathSegment();
        if (s == null) return "application/octet-stream";
        if (s.endsWith(".csv")) return "text/csv";
        if (s.endsWith(".png")) return "image/png";
        if (s.endsWith(".jpg")) return "image/jpeg";
        if (s.endsWith(".pdf")) return "application/pdf";
        if (s.endsWith(".ics")) return "text/calendar";
        return "application/json";
    }

    @Override public Uri insert(Uri uri, ContentValues v) { return null; }
    @Override public int delete(Uri uri, String sel, String[] args) { return 0; }
    @Override public int update(Uri uri, ContentValues v, String sel, String[] args) { return 0; }
}
