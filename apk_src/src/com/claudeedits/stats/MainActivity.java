package com.claudeedits.stats;
import android.app.Activity; import android.os.Bundle; import android.webkit.*; import android.graphics.Color;
import android.content.Intent; import android.net.Uri;
public class MainActivity extends Activity {
  WebView w; long last = 0;
  public boolean openExternal(String url) {
    try {
      Intent i;
      if (url.startsWith("intent:")) {
        i = Intent.parseUri(url, Intent.URI_INTENT_SCHEME);
        try { startActivity(i); return true; } catch (Exception e) {
          String fb = i.getStringExtra("browser_fallback_url");
          if (fb != null) { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(fb))); return true; }
          String pkg = i.getPackage();
          if (pkg != null) startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=" + pkg)));
          return true;
        }
      }
      i = new Intent(Intent.ACTION_VIEW, Uri.parse(url)); i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
      startActivity(i); return true;
    } catch (Exception e) { return true; }
  }
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().setStatusBarColor(Color.parseColor("#0b0b10"));
    w = new WebView(this); w.setBackgroundColor(Color.parseColor("#0b0b10"));
    WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true);
    s.setCacheMode(WebSettings.LOAD_NO_CACHE); s.setAllowFileAccess(true); s.setSupportMultipleWindows(false);
    w.setWebViewClient(new Client(this));
    setContentView(w); w.loadUrl("file:///android_asset/index.html"); last = System.currentTimeMillis();
  }
  @Override protected void onResume() { super.onResume(); if (w != null && System.currentTimeMillis() - last > 1500) { w.evaluateJavascript("typeof load==='function'&&load()", null); last = System.currentTimeMillis(); } }
  @Override public void onBackPressed() { if (w.canGoBack()) w.goBack(); else super.onBackPressed(); }
}
