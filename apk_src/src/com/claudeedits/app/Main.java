package com.claudeedits.app;
import android.app.*; import android.app.job.*; import android.content.*; import android.content.pm.PackageManager; import android.graphics.Color; import android.net.Uri; import android.os.*; import android.view.*; import android.webkit.*; import android.widget.Toast;
import java.io.*; import java.util.*;
public class Main extends Activity {
  static final String HOST = "https://app.local/";
  WebView w; long last;
  SharedPreferences sp() { return getSharedPreferences("s", 0); }
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    w = new WebView(this); w.setBackgroundColor(Color.BLACK); w.setOverScrollMode(View.OVER_SCROLL_NEVER); w.setVerticalScrollBarEnabled(false);
    WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100); s.setCacheMode(WebSettings.LOAD_NO_CACHE);
    w.addJavascriptInterface(new Js(), "Android"); w.setWebViewClient(new C()); w.setWebChromeClient(new WebChromeClient() { @Override public android.graphics.Bitmap getDefaultVideoPoster() { return android.graphics.Bitmap.createBitmap(1, 1, android.graphics.Bitmap.Config.ARGB_8888); } });
    setContentView(w); w.loadUrl(HOST + "index.html"); last = SystemClock.elapsedRealtime();
    if (sp().getBoolean("n", false)) Watch.plan(this);
    // take a newer interface from the repo for the next start, no reinstall needed
    new Thread() { public void run() { try { File t = new File(getFilesDir(), "ui.new"); Net.get(Net.RAW + "app/index.html", t); String h = new String(Net.all(new FileInputStream(t)), "UTF-8"); if (ver(h) > 0 && h.trim().endsWith("</html>")) t.renameTo(new File(getFilesDir(), "ui.html")); } catch (Exception e) { } } }.start();
  }
  static int ver(String h) { int i = h.indexOf("<!--ui:"); if (i < 0) return 0; int j = h.indexOf("-->", i); try { return Integer.parseInt(h.substring(i + 7, j).trim()); } catch (Exception e) { return 0; } }
  byte[] ui() throws IOException {
    byte[] a = Net.all(getAssets().open("index.html")); File f = new File(getFilesDir(), "ui.html");
    if (f.exists()) { byte[] n = Net.all(new FileInputStream(f)); if (ver(new String(n, "UTF-8")) > ver(new String(a, "UTF-8"))) return n; }
    return a;
  }
  class C extends WebViewClient {
    @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { String u = r.getUrl().toString(); if (u.startsWith(HOST)) return false; ext(u); return true; }
    @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
      Uri u = r.getUrl(); if (!"app.local".equals(u.getHost())) return null; String p = u.getPath().substring(1); Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store");
      try {
        if (p.isEmpty() || p.equals("index.html")) return new WebResourceResponse("text/html", "utf-8", 200, "OK", h, new ByteArrayInputStream(ui()));
        if (p.equals("stats.json") || p.equals("app.json")) return new WebResourceResponse("application/json", "utf-8", 200, "OK", h, Net.json(Main.this, p));
        if (p.equals("ava.png")) return new WebResourceResponse("image/png", null, 200, "OK", h, getAssets().open("ava.png"));
        if (p.matches("c/\\w+\\.jpg")) try { return new WebResourceResponse("image/jpeg", null, 200, "OK", h, getAssets().open(p)); } catch (IOException e) { return new WebResourceResponse("image/jpeg", null, 200, "OK", h, new FileInputStream(Net.media(Main.this, p))); }
        if (p.matches("v/\\d+\\.mp4")) return video(Net.media(Main.this, p), r.getRequestHeaders(), h);
      } catch (Exception e) { android.util.Log.w("edits", p, e); }
      return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", h, new ByteArrayInputStream(new byte[0]));
    }
    @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { recreate(); return true; }
  }
  static WebResourceResponse video(File f, Map<String, String> q, Map<String, String> h) throws IOException {
    long n = f.length(), a = 0, b = n - 1; String g = null; for (Map.Entry<String, String> e : q.entrySet()) if (e.getKey().equalsIgnoreCase("range")) g = e.getValue();
    if (g != null && g.startsWith("bytes=")) { String[] x = g.substring(6).split(",")[0].split("-", 2); try { if (x[0].isEmpty()) a = Math.max(0, n - Long.parseLong(x[1])); else { a = Long.parseLong(x[0]); if (x.length > 1 && !x[1].isEmpty()) b = Math.min(b, Long.parseLong(x[1])); } } catch (NumberFormatException e) { } }
    if (a > b) a = 0; final RandomAccessFile r = new RandomAccessFile(f, "r"); r.seek(a); final long[] left = { b - a + 1 };
    InputStream i = new InputStream() {
      public int read() throws IOException { if (left[0] <= 0) return -1; left[0]--; return r.read(); }
      public int read(byte[] d, int o, int l) throws IOException { if (left[0] <= 0) return -1; int k = r.read(d, o, (int) Math.min(l, left[0])); if (k > 0) left[0] -= k; return k; }
      public int available() { return (int) Math.min(Integer.MAX_VALUE, left[0]); }
      public void close() throws IOException { r.close(); }
    };
    h.put("Accept-Ranges", "bytes"); h.put("Content-Length", String.valueOf(b - a + 1));
    if (g == null) return new WebResourceResponse("video/mp4", null, 200, "OK", h, i);
    h.put("Content-Range", "bytes " + a + "-" + b + "/" + n); return new WebResourceResponse("video/mp4", null, 206, "Partial Content", h, i);
  }
  void ext(String u) { if (!u.startsWith("https://")) return; try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(u)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Exception e) { Toast.makeText(this, "Не нашлось, чем открыть", Toast.LENGTH_SHORT).show(); } }
  class Js {
    @JavascriptInterface public void open(final String u) { runOnUiThread(new Runnable() { public void run() { ext(u); } }); }
    @JavascriptInterface public void share(String t) { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, t), null)); }
    @JavascriptInterface public void copy(String t) { ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("text", t)); }
    @JavascriptInterface public void tick() { runOnUiThread(new Runnable() { public void run() { w.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS); } }); }
    @JavascriptInterface public String ver() { return "2.2"; }
    @JavascriptInterface public int cache() { return (int) (Net.size(Main.this) >> 20); }
    @JavascriptInterface public void clear() { File[] a = Net.dir(Main.this).listFiles(); if (a != null) for (File f : a) f.delete(); }
    @JavascriptInterface public boolean notif() { return sp().getBoolean("n", false) && (Build.VERSION.SDK_INT < 33 || checkSelfPermission("android.permission.POST_NOTIFICATIONS") == PackageManager.PERMISSION_GRANTED); }
    @JavascriptInterface public void setNotif(final boolean on) { sp().edit().putBoolean("n", on).apply(); runOnUiThread(new Runnable() { public void run() { if (on) { if (Build.VERSION.SDK_INT >= 33) requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 1); Watch.plan(Main.this); } else ((JobScheduler) getSystemService(JOB_SCHEDULER_SERVICE)).cancel(1); } }); }
    @JavascriptInterface public void bars(final boolean dark) { runOnUiThread(new Runnable() { public void run() { Window x = getWindow(); int c = dark ? Color.BLACK : Color.WHITE; x.setStatusBarColor(c); int f = x.getDecorView().getSystemUiVisibility(), l = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR; if (Build.VERSION.SDK_INT >= 26) { l |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR; x.setNavigationBarColor(c); } x.getDecorView().setSystemUiVisibility(dark ? f & ~l : f | l); } }); }
    @JavascriptInterface public void download(String u, String n) {
      if (!u.startsWith(Net.RAW) || !n.matches("[\\w.-]+")) return;
      DownloadManager.Request q = new DownloadManager.Request(Uri.parse(u)).setTitle(n).setMimeType("video/mp4").setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED);
      try { if (Build.VERSION.SDK_INT >= 29) q.setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, n); else q.setDestinationInExternalFilesDir(Main.this, Environment.DIRECTORY_MOVIES, n); ((DownloadManager) getSystemService(DOWNLOAD_SERVICE)).enqueue(q); } catch (Exception e) { open(u); }
    }
  }
  @Override protected void onPause() { super.onPause(); w.evaluateJavascript("typeof stop==='function'&&stop()", null); w.onPause(); }
  @Override protected void onResume() { super.onResume(); w.onResume(); if (SystemClock.elapsedRealtime() - last > 60000) { last = SystemClock.elapsedRealtime(); w.evaluateJavascript("typeof load==='function'&&load()", null); } }
  @Override protected void onDestroy() { w.destroy(); super.onDestroy(); }
  @Override public void onBackPressed() { w.evaluateJavascript("typeof onBack==='function'&&onBack()", new ValueCallback<String>() { public void onReceiveValue(String r) { if (!"true".equals(r)) finish(); } }); }
}
