package com.necroimperium.alpha;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.util.Base64;
import android.view.PixelCopy;
import android.view.View;
import android.webkit.WebView;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;

/** Sends feedback / bug reports to the studio hub (https://api.z2six.dev/v1/reports). The key is never logged. */
final class Hub {
    private static final String URL_REPORTS = "https://api.z2six.dev/v1/reports";
    private final Activity act;
    private final WebView web;

    Hub(Activity act, WebView web) { this.act = act; this.web = web; }

    void send(final String payloadJson) {
        new Thread(() -> {
            String result; boolean ok = false;
            try {
                JSONObject p = new JSONObject(payloadJson);
                JSONObject body = new JSONObject();
                body.put("app", "necro-imperium");
                body.put("kind", p.optString("kind", "bug"));
                String msg = p.optString("message", "");
                body.put("message", msg.length() > 8000 ? msg.substring(0, 8000) : msg);
                body.put("app_version", BuildConfig.VERSION_NAME);
                body.put("version_code", BuildConfig.VERSION_CODE);
                body.put("device", Build.MANUFACTURER + " " + Build.MODEL);
                body.put("os_version", Build.VERSION.RELEASE);
                body.put("locale", Locale.getDefault().toLanguageTag());
                body.put("install_id", installId());
                String mail = p.optString("contact_email", "").trim();
                if (!mail.isEmpty()) body.put("contact_email", mail);
                JSONObject extra = p.optJSONObject("extra"); if (extra == null) extra = new JSONObject();
                extra.put("package", act.getPackageName());
                extra.put("build", BuildConfig.BUILD_TYPE + "/" + BuildConfig.FLAVOR);
                String uid = p.optString("firebase_uid", "");
                extra.put("firebase_uid", uid.isEmpty() ? JSONObject.NULL : uid);
                body.put("extra", extra);
                if (p.optBoolean("attach")) {
                    String b64 = screenshot();
                    if (b64 != null) body.put("attachment", new JSONObject().put("type", "image/jpeg").put("base64", b64));
                }
                HttpURLConnection c = (HttpURLConnection) new URL(URL_REPORTS).openConnection();
                c.setRequestMethod("POST"); c.setDoOutput(true);
                c.setConnectTimeout(15000); c.setReadTimeout(30000);
                c.setRequestProperty("Content-Type", "application/json");
                c.setRequestProperty("X-App-Key", BuildConfig.HUB_KEY);
                c.setRequestProperty("User-Agent", "NecroImperium/" + BuildConfig.VERSION_NAME + " (Android " + Build.VERSION.RELEASE + ")");
                byte[] out = body.toString().getBytes(StandardCharsets.UTF_8);
                try (OutputStream os = c.getOutputStream()) { os.write(out); }
                int code = c.getResponseCode();
                InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
                String txt = in == null ? "" : read(in);
                JSONObject j = null; try { j = new JSONObject(txt); } catch (Exception ignored) { }
                ok = code == 201;
                result = j != null ? j.optString(ok ? "id" : "error", "http_" + code) : "http_" + code;
                c.disconnect();
            } catch (Exception e) { result = "network"; }
            reply(ok, result);
        }, "hub-report").start();
    }

    /** Generic signed POST to the studio backend (purchase checks). Answer: window.__onHubPost(reqId, httpCode, bodyText). */
    void post(final String path, final String json, final String reqId) {
        new Thread(() -> {
            int code = 0; String txt = "";
            try {
                if (!path.startsWith("/v1/")) throw new IllegalArgumentException("path");
                HttpURLConnection c = (HttpURLConnection) new URL("https://api.z2six.dev" + path).openConnection();
                c.setRequestMethod("POST"); c.setDoOutput(true); c.setConnectTimeout(10000); c.setReadTimeout(15000);
                c.setRequestProperty("Content-Type", "application/json");
                c.setRequestProperty("X-App-Key", BuildConfig.HUB_KEY);
                c.setRequestProperty("User-Agent", "NecroImperium/" + BuildConfig.VERSION_NAME + " (Android " + Build.VERSION.RELEASE + ")");
                try (OutputStream os = c.getOutputStream()) { os.write(json.getBytes(StandardCharsets.UTF_8)); }
                code = c.getResponseCode();
                InputStream in = code >= 400 ? c.getErrorStream() : c.getInputStream();
                txt = in == null ? "" : read(in);
                c.disconnect();
            } catch (Exception e) { code = 0; txt = ""; }
            final int fc = code; final String ft = txt;
            act.runOnUiThread(() -> web.evaluateJavascript("window.__onHubPost && window.__onHubPost(" + JSONObject.quote(reqId) + "," + fc + "," + JSONObject.quote(ft) + ")", null));
        }, "hub-post").start();
    }

    private String installId() {
        SharedPreferences sp = act.getSharedPreferences("necro", Activity.MODE_PRIVATE);
        String id = sp.getString("install_id", null);
        if (id == null) { id = UUID.randomUUID().toString(); sp.edit().putString("install_id", id).apply(); }
        return id;
    }

    private static String read(InputStream in) throws java.io.IOException {
        ByteArrayOutputStream b = new ByteArrayOutputStream(); byte[] buf = new byte[4096]; int n;
        while ((n = in.read(buf)) > 0) b.write(buf, 0, n);
        return new String(b.toByteArray(), StandardCharsets.UTF_8);
    }

    /** Captures the window (PixelCopy includes the WebGL layer; View.draw would not). Half resolution JPEG, under 3 MB. */
    private String screenshot() {
        final Bitmap[] bmp = new Bitmap[1];
        final CountDownLatch latch = new CountDownLatch(1);
        act.runOnUiThread(() -> {
            try {
                View v = act.getWindow().getDecorView();
                int w = Math.max(1, v.getWidth() / 2), h = Math.max(1, v.getHeight() / 2);
                final Bitmap b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888);
                if (Build.VERSION.SDK_INT >= 26) {
                    PixelCopy.request(act.getWindow(), b, r -> { if (r == PixelCopy.SUCCESS) bmp[0] = b; latch.countDown(); }, new Handler(Looper.getMainLooper()));
                } else {
                    Canvas cv = new Canvas(b); cv.scale(0.5f, 0.5f); web.draw(cv); bmp[0] = b; latch.countDown();
                }
            } catch (Exception e) { latch.countDown(); }
        });
        try { latch.await(3, TimeUnit.SECONDS); } catch (InterruptedException ignored) { }
        if (bmp[0] == null) return null;
        for (int q = 80; q >= 40; q -= 20) {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            bmp[0].compress(Bitmap.CompressFormat.JPEG, q, o);
            if (o.size() <= 2_800_000) return Base64.encodeToString(o.toByteArray(), Base64.NO_WRAP);
        }
        return null;
    }

    private void reply(final boolean ok, final String v) {
        act.runOnUiThread(() -> web.evaluateJavascript("window.onHubReport && window.onHubReport(" + ok + "," + JSONObject.quote(v) + ")", null));
    }
}
