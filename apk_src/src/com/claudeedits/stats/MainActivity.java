package com.claudeedits.stats;
import android.app.Activity; import android.os.Bundle; import android.webkit.*; import android.graphics.Color;
public class MainActivity extends Activity {
  WebView w; long last = 0;
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().setStatusBarColor(Color.parseColor("#0b0b10"));
    w = new WebView(this); w.setBackgroundColor(Color.parseColor("#0b0b10"));
    WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true);
    s.setCacheMode(WebSettings.LOAD_NO_CACHE); s.setAllowFileAccess(true);
    w.setWebViewClient(new WebViewClient());
    setContentView(w); w.loadUrl("file:///android_asset/index.html"); last = System.currentTimeMillis();
  }
  @Override protected void onResume() { super.onResume(); if (w != null && System.currentTimeMillis() - last > 60000) { w.reload(); last = System.currentTimeMillis(); } }
  @Override public void onBackPressed() { if (w.canGoBack()) w.goBack(); else super.onBackPressed(); }
}
