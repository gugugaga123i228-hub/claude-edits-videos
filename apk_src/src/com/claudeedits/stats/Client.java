package com.claudeedits.stats;
import android.webkit.*;
public class Client extends WebViewClient {
  private final MainActivity a;
  public Client(MainActivity a) { this.a = a; }
  @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
    String u = r.getUrl().toString();
    if (u.startsWith("file:") || u.startsWith("about:")) return false;
    return a.openExternal(u);
  }
}
