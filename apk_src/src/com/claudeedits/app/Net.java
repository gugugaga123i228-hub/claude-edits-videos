package com.claudeedits.app;
import android.content.Context;
import java.io.*; import java.net.*; import java.util.*;
/** Network + disk cache. Videos and covers never change, so they are kept; data files are re-read with the cache as a fallback. */
class Net {
  static final String RAW = "https://raw.githubusercontent.com/gugugaga123i228-hub/claude-edits-videos/main/";
  static File dir(Context c) { File d = new File(c.getCacheDir(), "m"); d.mkdirs(); return d; }
  static byte[] all(InputStream i) throws IOException { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); i.close(); return o.toByteArray(); }
  static void get(String u, File to) throws IOException {
    HttpURLConnection h = (HttpURLConnection) new URL(u).openConnection(); h.setConnectTimeout(9000); h.setReadTimeout(20000); h.setUseCaches(false);
    if (h.getResponseCode() != 200) { h.disconnect(); throw new IOException("http"); }
    File t = File.createTempFile("part", ".tmp", to.getParentFile());
    try (InputStream i = h.getInputStream(); OutputStream o = new FileOutputStream(t)) { byte[] b = new byte[32768]; int n; while ((n = i.read(b)) > 0) o.write(b, 0, n); }
    catch (IOException e) { t.delete(); throw e; }
    if (h.getContentLength() > 0 && t.length() != h.getContentLength()) { t.delete(); throw new IOException("short"); }
    if (!t.renameTo(to)) { to.delete(); t.renameTo(to); }
  }
  static final Map<String, Object> L = new HashMap<>();
  static File media(Context c, String path) throws IOException {
    File f = new File(dir(c), path.replace('/', '_')); Object l;
    synchronized (L) { l = L.get(path); if (l == null) L.put(path, l = new Object()); }
    synchronized (l) { if (!f.exists()) { get(RAW + "app/" + path, f); trim(c); } else f.setLastModified(System.currentTimeMillis()); }
    return f;
  }
  static File data(Context c, String name) throws IOException {
    File f = new File(c.getFilesDir(), name);
    try { get(RAW + (name.equals("stats.json") ? "" : "app/") + name + "?" + System.currentTimeMillis() / 60000, f); } catch (Exception e) { if (!f.exists()) return null; }
    return f;
  }
  /** Fresh from the network, else the last saved copy, else the copy packed into the APK. */
  static InputStream json(Context c, String name) throws IOException { File f = data(c, name); return f != null ? new FileInputStream(f) : c.getAssets().open(name); }
  static long size(Context c) { long s = 0; File[] a = dir(c).listFiles(); if (a != null) for (File f : a) s += f.length(); return s; }
  static synchronized void trim(Context c) {
    File[] a = dir(c).listFiles(); if (a == null) return; long s = size(c); if (s < 220L << 20) return;
    Arrays.sort(a, new Comparator<File>() { public int compare(File x, File y) { return Long.compare(x.lastModified(), y.lastModified()); } });
    for (File f : a) { if (s < 160L << 20) break; if (f.getName().startsWith("v_")) { s -= f.length(); f.delete(); } }
  }
}
