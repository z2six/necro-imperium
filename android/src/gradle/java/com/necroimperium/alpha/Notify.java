package com.necroimperium.alpha;

import android.Manifest;
import android.app.Activity;
import android.app.AlarmManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;

import org.json.JSONArray;
import org.json.JSONObject;

/**
 * Local reminders (no server): the game schedules a few when it goes to the background and cancels them when it
 * comes back. Inexact alarms, so no exact-alarm permission is needed. Android 13+ asks for POST_NOTIFICATIONS first.
 */
public final class Notify extends BroadcastReceiver {
    static final String CH = "reminders";
    private static final String PREF = "necro_notify";
    private static final int MAX = 8;

    static void channel(Context c) {
        if (Build.VERSION.SDK_INT < 26) return;
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        if (nm != null && nm.getNotificationChannel(CH) == null)
            nm.createNotificationChannel(new NotificationChannel(CH, "Reminders", NotificationManager.IMPORTANCE_DEFAULT));
    }

    static boolean allowed(Context c) {
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false;
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        return nm == null || Build.VERSION.SDK_INT < 24 || nm.areNotificationsEnabled();
    }

    static void request(Activity a) {
        if (Build.VERSION.SDK_INT >= 33 && !allowed(a)) a.requestPermissions(new String[]{ Manifest.permission.POST_NOTIFICATIONS }, 71);
    }

    private static PendingIntent pi(Context c, int id, String title, String body) {
        Intent i = new Intent(c, Notify.class).putExtra("id", id).putExtra("title", title).putExtra("body", body);
        return PendingIntent.getBroadcast(c, 7000 + id, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    /** json: [{id, inSec, title, body}] — replaces everything scheduled before */
    static void schedule(Context c, String json) {
        cancelAll(c);
        try {
            JSONArray a = new JSONArray(json);
            AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
            int n = 0;
            for (int k = 0; k < a.length() && n < MAX; k++) {
                JSONObject o = a.getJSONObject(k);
                long in = o.optLong("inSec", 0); if (in < 60) continue;
                int id = o.optInt("id", k);
                long at = System.currentTimeMillis() + in * 1000L;
                if (Build.VERSION.SDK_INT >= 23) am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi(c, id, o.optString("title"), o.optString("body")));
                else am.set(AlarmManager.RTC_WAKEUP, at, pi(c, id, o.optString("title"), o.optString("body")));
                n++;
            }
        } catch (Exception ignored) { }
    }

    static void cancelAll(Context c) {
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        for (int id = 0; id < 16; id++) am.cancel(pi(c, id, "", ""));
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.cancelAll();
    }

    @Override public void onReceive(Context c, Intent i) {
        if (!allowed(c)) return;
        channel(c);
        Intent open = c.getPackageManager().getLaunchIntentForPackage(c.getPackageName());
        PendingIntent tap = PendingIntent.getActivity(c, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        android.app.Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new android.app.Notification.Builder(c, CH) : new android.app.Notification.Builder(c);
        b.setSmallIcon(R.mipmap.ic_launcher).setContentTitle(i.getStringExtra("title")).setContentText(i.getStringExtra("body"))
         .setAutoCancel(true).setContentIntent(tap);
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.notify(i.getIntExtra("id", 0), b.build());
    }
}
