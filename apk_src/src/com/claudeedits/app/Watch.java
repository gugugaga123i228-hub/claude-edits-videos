package com.claudeedits.app;
import android.app.*; import android.app.job.*; import android.content.*; import android.os.Build;
import java.io.*; import org.json.*;
/** Every ~3 h compares fresh stats.json with the last seen one. */
public class Watch extends JobService {
  static void plan(Context c) {
    JobScheduler j = (JobScheduler) c.getSystemService(JOB_SCHEDULER_SERVICE); if (j.getPendingJob(1) != null) return;
    j.schedule(new JobInfo.Builder(1, new ComponentName(c, Watch.class)).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPeriodic(3 * 3600000L).setPersisted(true).build());
  }
  @Override public boolean onStartJob(final JobParameters p) { new Thread() { public void run() { try { check(); } catch (Exception e) { } jobFinished(p, false); } }.start(); return true; }
  @Override public boolean onStopJob(JobParameters p) { return true; }
  void check() throws Exception {
    SharedPreferences s = getSharedPreferences("s", 0); JSONObject o = new JSONObject(new String(Net.all(new FileInputStream(Net.data(this, "stats.json"))), "UTF-8")); String up = o.optString("updated"); if (up.equals(s.getString("up", ""))) return;
    JSONObject old = new JSONObject(s.getString("v", "{}")), nw = new JSONObject(); JSONArray a = o.getJSONArray("videos"); boolean first = old.length() == 0; int id = 10;
    int f = o.getJSONObject("account").optInt("followers"), pf = s.getInt("f", f);
    for (int i = 0; i < a.length(); i++) {
      JSONObject v = a.getJSONObject(i); String k = v.optString("url"), t = v.optString("title"); int n = v.optInt("views"); nw.put(k, n); if (first) continue;
      if (!old.has(k)) note(id++, "Вышло новое видео", t);
      else for (int m : new int[]{100000, 50000, 10000, 5000, 1000}) if (n >= m && old.getInt(k) < m) { note(id++, String.format(new java.util.Locale("ru"), "%,d просмотров", m), t); break; }
    }
    if (!first && f / 50 > pf / 50) note(5, "Уже " + f + " подписчиков", "За это время пришло " + (f - pf));
    s.edit().putString("v", nw.toString()).putInt("f", first || f / 50 > pf / 50 || f < pf ? f : pf).putString("up", up).apply();
  }
  void note(int id, String t, String x) {
    NotificationManager m = (NotificationManager) getSystemService(NOTIFICATION_SERVICE); Notification.Builder b;
    if (Build.VERSION.SDK_INT >= 26) { m.createNotificationChannel(new NotificationChannel("n", "Новости аккаунта", NotificationManager.IMPORTANCE_DEFAULT)); b = new Notification.Builder(this, "n"); } else b = new Notification.Builder(this);
    m.notify(id, b.setSmallIcon(R.drawable.n).setColor(0xfff0324b).setContentTitle(t).setContentText(x).setAutoCancel(true).setContentIntent(PendingIntent.getActivity(this, 0, new Intent(this, Main.class), PendingIntent.FLAG_IMMUTABLE)).build());
  }
}
