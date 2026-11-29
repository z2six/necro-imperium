package com.necroimperium.alpha;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Vibrator;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import androidx.credentials.CredentialManager;
import androidx.credentials.CredentialManagerCallback;
import androidx.credentials.CustomCredential;
import androidx.credentials.GetCredentialRequest;
import androidx.credentials.GetCredentialResponse;
import androidx.credentials.exceptions.GetCredentialException;
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption;
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential;
import com.google.android.gms.games.GamesSignInClient;
import com.google.android.gms.games.PlayGames;
import com.google.android.gms.games.PlayGamesSdk;
import org.json.JSONObject;
import java.util.concurrent.Executors;

import java.io.IOException;
import java.io.InputStream;

/**
 * Thin native shell: a fullscreen WebView that serves the game from the APK's assets over a virtual https origin
 * (so ES modules, fetch and localStorage behave exactly like on the web). The game itself is platform-independent,
 * which is what lets the same build run on PC later.
 */
public class MainActivity extends Activity {
    // Gradle build variant: adds Google sign-in. The container build (build-apk.sh) uses src/main/java instead.
    private static final String HOST = "https://appassets.necroimperium/";
    private WebView web;
    private Hub hub;
    private Billing billing;
    private Ads ads;
    private Telemetry tel;

    @SuppressLint({"SetJavaScriptEnabled", "AddJavascriptInterface"})
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Hub.installCrashNotes(this); // a fatal crash leaves a short note that goes to the studio inbox on the next start
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS);
        if (Build.VERSION.SDK_INT >= 28) {
            // draw under the camera cutout (API 28 field, set reflectively so this compiles against older SDKs)
            try { WindowManager.LayoutParams a = w.getAttributes(); WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode").setInt(a, 1); w.setAttributes(a); } catch (Exception ignored) { }
        }
        boolean debuggable = (getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0;
        if (debuggable) WebView.setWebContentsDebuggingEnabled(true);

        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(7, 8, 11));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                String url = req.getUrl().toString();
                if (!url.startsWith(HOST)) return null;
                String path = url.substring(HOST.length());
                int q = path.indexOf('?'); if (q >= 0) path = path.substring(0, q);
                int h = path.indexOf('#'); if (h >= 0) path = path.substring(0, h);
                if (path.isEmpty()) path = "index.html";
                try {
                    InputStream in = getAssets().open("www/" + path);
                    WebResourceResponse r = new WebResourceResponse(mime(path), mime(path).startsWith("text") || path.endsWith(".js") || path.endsWith(".json") ? "utf-8" : null, in);
                    java.util.Map<String, String> hd = new java.util.HashMap<String, String>();
                    hd.put("Access-Control-Allow-Origin", "*");
                    hd.put("Cache-Control", "no-cache");
                    r.setResponseHeaders(hd);
                    return r;
                } catch (IOException e) {
                    return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", null, null);
                }
            }
        });
        web.addJavascriptInterface(new Bridge(), "NecroNative");
        hub = new Hub(this, web);
        billing = new Billing(this, web);
        ads = new Ads(this, web);
        tel = new Telemetry(this);
        ads.onConsent = () -> tel.consentFromUmp(this);
        hub.flushQueued();
        Notify.channel(this);
        // Play Games v2 signs the player in automatically at start (store build only; DEV has no Play Games credential)
        if (BuildConfig.PLAY_GAMES) { try { PlayGamesSdk.initialize(this); } catch (Exception ignored) { } }
        setContentView(web);
        immersive();
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(android.window.OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::handleBack);
        }
        web.loadUrl(HOST + "index.html");
    }

    private static String mime(String p) {
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js")) return "application/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".json")) return "application/json";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".ttf")) return "font/ttf";
        if (p.endsWith(".svg")) return "image/svg+xml";
        return "application/octet-stream";
    }

    @SuppressWarnings("deprecation")
    private void immersive() {
        web.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
    }

    @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) immersive(); }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); immersive(); }
    @Override protected void onDestroy() { if (web != null) web.destroy(); super.onDestroy(); }
    @SuppressWarnings("deprecation")
    @Override public void onBackPressed() { handleBack(); } // Android 12 and older

    /** let the game close the drawer / modal first; only leave the app (to the background) when nothing is open */
    private void handleBack() {
        web.evaluateJavascript("(window.__back && window.__back()) ? 1 : 0", v -> { if (!"1".equals(v)) moveTaskToBack(true); });
    }

    private void deliver(final String token, final String err) {
        runOnUiThread(new Runnable() { @Override public void run() {
            String js = "window.__onGoogleToken && window.__onGoogleToken(" + JSONObject.quote(token == null ? "" : token) + "," + JSONObject.quote(err == null ? "" : err) + ")";
            web.evaluateJavascript(js, null);
        } });
    }

    private void deliverPg(final String code, final String err) {
        runOnUiThread(new Runnable() { @Override public void run() {
            web.evaluateJavascript("window.__onPlayGamesCode && window.__onPlayGamesCode(" + JSONObject.quote(code == null ? "" : code) + "," + JSONObject.quote(err == null ? "" : err) + ")", null);
        } });
    }

    final class Bridge {
        @JavascriptInterface public boolean hasPlayGames() { return BuildConfig.PLAY_GAMES; }
        /** Play Games sign-in (silent unless interactive), then a one-time server auth code for Firebase. */
        @JavascriptInterface public void playGamesCode(final String webClientId, final boolean interactive) {
            if (!BuildConfig.PLAY_GAMES) { deliverPg(null, "play games not available in this build"); return; }
            runOnUiThread(new Runnable() { @Override public void run() {
                final GamesSignInClient c = PlayGames.getGamesSignInClient(MainActivity.this);
                (interactive ? c.signIn() : c.isAuthenticated()).addOnCompleteListener(t -> {
                    boolean ok = t.isSuccessful() && t.getResult() != null && t.getResult().isAuthenticated();
                    if (!ok) { deliverPg(null, "not signed in to play games"); return; }
                    c.requestServerSideAccess(webClientId, false).addOnCompleteListener(t2 -> {
                        if (t2.isSuccessful() && t2.getResult() != null) deliverPg(t2.getResult(), null);
                        else deliverPg(null, t2.getException() != null ? String.valueOf(t2.getException().getMessage()) : "no server code");
                    });
                });
            } });
        }
        @JavascriptInterface public boolean hasBilling() { return BuildConfig.PLAY_GAMES; }
        @JavascriptInterface public void billingConnect(String skuCsv) { billing.connect(skuCsv); }
        @JavascriptInterface public void billingBuy(String sku) { billing.purchase(sku); }
        @JavascriptInterface public void billingRestore() { billing.restore(); }
        @JavascriptInterface public void billingAck(String token) { billing.ack(token); }
        @JavascriptInterface public String installId() { return hub.installId(); }
        @JavascriptInterface public void crashKeys(String json) { tel.keys(json); }
        @JavascriptInterface public boolean hasAds() { return true; }
        @JavascriptInterface public boolean adsTest() { return BuildConfig.ADMOB_TEST; }
        @JavascriptInterface public void adsInit() { ads.init(); }
        @JavascriptInterface public void adsShow(String placement) { ads.show(placement); }
        @JavascriptInterface public boolean adsPrivacyRequired() { return ads.privacyRequired(); }
        @JavascriptInterface public void adsPrivacy() { ads.privacyOptions(); }
        /** privacy policy / mail links: only https and mailto, opened outside the game */
        @JavascriptInterface public void openUrl(String url) {
            if (url == null || !(url.startsWith("https://") || url.startsWith("mailto:"))) return;
            runOnUiThread(() -> { try { startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse(url))); } catch (Exception ignored) { } });
        }
        // ---- analytics / crash reports / remote config (no-ops until google-services.json is in the build)
        @JavascriptInterface public boolean telemetry() { return tel.enabled(); }
        @JavascriptInterface public void track(String name, String paramsJson) { tel.event(name, paramsJson); }
        @JavascriptInterface public void jsError(String msg, String stack) { tel.error(msg, stack); }
        /** dev flavor only: a real native crash, to prove Crashlytics end to end (checklist M3) */
        @JavascriptInterface public void testCrash() {
            if (!getPackageName().endsWith(".dev")) return;
            runOnUiThread(() -> { throw new RuntimeException("Necro test crash (dev menu) " + BuildConfig.VERSION_NAME); });
        }
        @JavascriptInterface public void setUser(String uid) { tel.setUser(uid); }
        @JavascriptInterface public void fetchConfig() {
            tel.fetchConfig(() -> runOnUiThread(() -> web.evaluateJavascript("window.__onConfig && window.__onConfig(" + JSONObject.quote(tel.config()) + ")", null)));
        }
        @JavascriptInterface public int versionCode() { return BuildConfig.VERSION_CODE; }
        // ---- local reminders
        @JavascriptInterface public boolean notifyAllowed() { return Notify.allowed(MainActivity.this); }
        @JavascriptInterface public void notifyRequest() { runOnUiThread(() -> Notify.request(MainActivity.this)); }
        @JavascriptInterface public void notifySchedule(String json) { Notify.schedule(MainActivity.this, json); }
        @JavascriptInterface public void notifyCancel() { Notify.cancelAll(MainActivity.this); }
        // ---- studio backend (purchase checks)
        @JavascriptInterface public boolean verifyPurchases() { return BuildConfig.VERIFY_PURCHASES && !BuildConfig.HUB_KEY.isEmpty(); }
        @JavascriptInterface public void hubPost(String path, String json, String reqId) { hub.post(path, json, reqId); }
        @JavascriptInterface public void openStore() { openUrl("https://play.google.com/store/apps/details?id=" + getPackageName()); }
        @JavascriptInterface public boolean hasHub() { return !BuildConfig.HUB_KEY.isEmpty(); }
        /** studio feedback hub: native because the hub has no CORS */
        @JavascriptInterface public void hubSend(String json) { hub.send(json); }
        @SuppressWarnings("deprecation")
        @JavascriptInterface public void vibrate(int ms) {
            Vibrator v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
            if (v == null) return;
            v.vibrate(Math.max(1, ms));
        }
        @JavascriptInterface public String version() {
            try { PackageInfo p = getPackageManager().getPackageInfo(getPackageName(), 0); return p.versionName; } catch (Exception e) { return "?"; }
        }
        @JavascriptInterface public boolean hasGoogle() { return true; }
        /** Google sign-in through Android Credential Manager; the ID token is handed to the game, which exchanges it with Firebase. */
        @JavascriptInterface public void googleSignIn(final String webClientId) {
            runOnUiThread(new Runnable() { @Override public void run() {
                GetSignInWithGoogleOption opt = new GetSignInWithGoogleOption.Builder(webClientId).build();
                GetCredentialRequest req = new GetCredentialRequest.Builder().addCredentialOption(opt).build();
                CredentialManager cm = CredentialManager.create(MainActivity.this);
                cm.getCredentialAsync(MainActivity.this, req, null, Executors.newSingleThreadExecutor(),
                    new CredentialManagerCallback<GetCredentialResponse, GetCredentialException>() {
                        @Override public void onResult(GetCredentialResponse r) {
                            try {
                                if (r.getCredential() instanceof CustomCredential && GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL.equals(r.getCredential().getType())) {
                                    GoogleIdTokenCredential g = GoogleIdTokenCredential.createFrom(((CustomCredential) r.getCredential()).getData());
                                    deliver(g.getIdToken(), null);
                                } else deliver(null, "unexpected credential");
                            } catch (Exception e) { deliver(null, String.valueOf(e.getMessage())); }
                        }
                        @Override public void onError(GetCredentialException e) { deliver(null, e.getType() + ": " + e.getMessage()); }
                    });
            } });
        }
        @JavascriptInterface public String flavor() { return getPackageName().endsWith(".dev") ? "dev" : "prod"; }
        @JavascriptInterface public void keepAwake(final boolean on) {
            runOnUiThread(new Runnable() { @Override public void run() {
                if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            } });
        }
    }
}
