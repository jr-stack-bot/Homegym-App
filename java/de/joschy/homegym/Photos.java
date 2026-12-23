/* Homegym 3.28 · @ Joschy – Fortschrittsfotos privat: nur im App-Speicher (noBackupFilesDir/fotos, damit auch nicht in der
 * Android-Datensicherung), nie im Backup oder Export. Jedes Foto wird verkleinert (lange Seite höchstens 1600 px, JPEG 80 %),
 * nach EXIF gedreht und neu gespeichert – dabei fallen alle Metadaten (Ort, Gerät) weg. Höchstens MAX Fotos. */
package de.joschy.homegym;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import android.media.ExifInterface;
import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.util.Arrays;
import java.util.Calendar;
import org.json.JSONArray;
import org.json.JSONObject;

public class Photos {
    static final int LONG = 1600, Q = 80, MAX = 200;
    static final long MAX_IN = 40L * 1024 * 1024;

    interface Src { InputStream open() throws Exception; }

    static File dir(Context c) {
        File d = new File(c.getNoBackupFilesDir(), "fotos");
        if (!d.isDirectory()) d.mkdirs();
        return d;
    }

    static boolean validId(String id) { return id != null && id.matches("\\d{10,16}"); }

    static File fileOf(Context c, String id) { return validId(id) ? new File(dir(c), id + ".jpg") : null; }

    static File[] files(Context c) {
        File[] f = dir(c).listFiles();
        if (f == null) return new File[0];
        java.util.ArrayList<File> o = new java.util.ArrayList<File>();
        for (File x : f) if (x.isFile() && x.getName().matches("\\d{10,16}\\.jpg")) o.add(x);
        File[] a = o.toArray(new File[0]);
        Arrays.sort(a, new java.util.Comparator<File>() {
            public int compare(File p, File q) { return p.getName().compareTo(q.getName()); }
        });
        return a;
    }

    static String day(long t) {
        Calendar k = Calendar.getInstance();
        k.setTimeInMillis(t);
        return String.format(java.util.Locale.ROOT, "%04d-%02d-%02d", k.get(Calendar.YEAR), k.get(Calendar.MONTH) + 1, k.get(Calendar.DAY_OF_MONTH));
    }

    static JSONObject meta(File f) throws Exception {
        String id = f.getName().replace(".jpg", "");
        BitmapFactory.Options o = new BitmapFactory.Options();
        o.inJustDecodeBounds = true;
        BitmapFactory.decodeFile(f.getPath(), o);
        return new JSONObject().put("id", id).put("d", day(Long.parseLong(id))).put("w", o.outWidth).put("h", o.outHeight).put("size", f.length());
    }

    static String list(Context c) {
        JSONArray a = new JSONArray();
        for (File f : files(c)) try { a.put(meta(f)); } catch (Throwable t) { }
        return a.toString();
    }

    static int rotation(Src s) {
        InputStream in = null;
        try {
            in = s.open();
            int o = new ExifInterface(in).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL);
            return o == ExifInterface.ORIENTATION_ROTATE_90 ? 90 : o == ExifInterface.ORIENTATION_ROTATE_180 ? 180 : o == ExifInterface.ORIENTATION_ROTATE_270 ? 270 : 0;
        } catch (Throwable t) { return 0; }
        finally { if (in != null) try { in.close(); } catch (Throwable t) { } }
    }

    /** Liest das Bild, verkleinert, dreht und speichert es als neues JPEG. Ergebnis: Metadaten als JSON. */
    static String importFrom(Context c, Src s) throws Exception {
        if (files(c).length >= MAX) throw new Exception("Höchstens " + MAX + " Fotos – bitte erst alte löschen.");
        BitmapFactory.Options b = new BitmapFactory.Options();
        b.inJustDecodeBounds = true;
        InputStream in = s.open();
        try { BitmapFactory.decodeStream(in, null, b); } finally { in.close(); }
        if (b.outWidth <= 0 || b.outHeight <= 0) throw new Exception("Das ist kein Bild.");
        int lg = Math.max(b.outWidth, b.outHeight), sample = 1;
        while (lg / (sample * 2) >= LONG) sample *= 2;
        BitmapFactory.Options d = new BitmapFactory.Options();
        d.inSampleSize = sample;
        in = s.open();
        Bitmap bm;
        try { bm = BitmapFactory.decodeStream(in, null, d); } finally { in.close(); }
        if (bm == null) throw new Exception("Das Bild konnte nicht gelesen werden.");
        int w = bm.getWidth(), h = bm.getHeight(), l = Math.max(w, h);
        Matrix m = new Matrix();
        if (l > LONG) { float f = LONG / (float) l; m.postScale(f, f); }
        int rot = rotation(s);
        if (rot != 0) m.postRotate(rot);
        Bitmap out = m.isIdentity() ? bm : Bitmap.createBitmap(bm, 0, 0, w, h, m, true);
        long id = System.currentTimeMillis();
        File f = new File(dir(c), id + ".jpg");
        while (f.exists()) { id++; f = new File(dir(c), id + ".jpg"); }
        // 3.34: erst fertig schreiben, dann umbenennen – bei vollem Speicher bleibt kein halbes Bild, das als gespeichert gilt
        File n = new File(f.getPath() + ".neu");
        boolean ok = false;
        try {
            FileOutputStream os = new FileOutputStream(n);
            try { ok = out.compress(Bitmap.CompressFormat.JPEG, Q, os); os.flush(); os.getFD().sync(); } finally { os.close(); }
            ok = ok && n.length() > 0 && n.renameTo(f);
        } catch (java.io.IOException e) { ok = false; }
        if (!ok) { n.delete(); throw new Exception("Das Foto passt nicht mehr in den Speicher."); }
        if (out != bm) out.recycle();
        bm.recycle();
        return meta(f).toString();
    }

    static String importFile(Context c, final File src) throws Exception {
        if (!src.isFile() || src.length() == 0) throw new Exception("Kein Foto aufgenommen.");
        if (src.length() > MAX_IN) throw new Exception("Das Bild ist zu groß.");
        try {
            return importFrom(c, new Src() { public InputStream open() throws Exception { return new FileInputStream(src); } });
        } finally { src.delete(); }
    }

    static String importUri(final Context c, final android.net.Uri u) throws Exception {
        return importFrom(c, new Src() {
            public InputStream open() throws Exception {
                InputStream in = c.getContentResolver().openInputStream(u);
                if (in == null) throw new Exception("Das Bild konnte nicht geöffnet werden.");
                return in;
            }
        });
    }

    /** Foto als data:-URL; max > 0 = verkleinert (z. B. Vorschaubild), sonst die gespeicherte Datei. "" wenn nicht vorhanden. */
    static String get(Context c, String id, int max) {
        File f = fileOf(c, id);
        if (f == null || !f.isFile()) return "";
        try {
            byte[] data;
            if (max <= 0 || max >= LONG) {
                FileInputStream in = new FileInputStream(f);
                try {
                    ByteArrayOutputStream bo = new ByteArrayOutputStream();
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
                    data = bo.toByteArray();
                } finally { in.close(); }
            } else {
                BitmapFactory.Options b = new BitmapFactory.Options();
                b.inJustDecodeBounds = true;
                BitmapFactory.decodeFile(f.getPath(), b);
                int lg = Math.max(b.outWidth, b.outHeight), sample = 1;
                while (lg / (sample * 2) >= max) sample *= 2;
                BitmapFactory.Options d = new BitmapFactory.Options();
                d.inSampleSize = sample;
                Bitmap bm = BitmapFactory.decodeFile(f.getPath(), d);
                if (bm == null) return "";
                int l = Math.max(bm.getWidth(), bm.getHeight());
                Bitmap sc = l > max ? Bitmap.createScaledBitmap(bm, Math.max(1, bm.getWidth() * max / l), Math.max(1, bm.getHeight() * max / l), true) : bm;
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                sc.compress(Bitmap.CompressFormat.JPEG, 75, bo);
                if (sc != bm) sc.recycle();
                bm.recycle();
                data = bo.toByteArray();
            }
            return "data:image/jpeg;base64," + Base64.encodeToString(data, Base64.NO_WRAP);
        } catch (Throwable t) { return ""; }
    }

    static boolean delete(Context c, String id) {
        File f = fileOf(c, id);
        return f != null && f.isFile() && f.delete();
    }
}
