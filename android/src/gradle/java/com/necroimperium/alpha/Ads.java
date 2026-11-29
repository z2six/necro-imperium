package com.necroimperium.alpha;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.webkit.WebView;

import androidx.annotation.NonNull;

import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.RequestConfiguration;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;
import com.google.android.ump.ConsentInformation;
import com.google.android.ump.ConsentRequestParameters;
import com.google.android.ump.UserMessagingPlatform;

import org.json.JSONObject;

import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Optional rewarded videos (AdMob) behind Google's consent form (UMP). No banners, no interstitials.
 * Events to the game as window.__onAds(json):
 *   {t:'ready', p, ok}         a video for placement p is loaded (ok) or gone
 *   {t:'done', p, earned}      the video closed; earned = the player watched long enough for the reward
 *   {t:'privacy', required}    whether a "privacy settings" entry must be offered (GDPR)
 * Unit IDs come from BuildConfig (Google's test units unless real ones are set in local.properties).
 */
final class Ads {
    static final String[] PLACEMENTS = { "offline2x", "surge", "hasten", "chest" };
    private final Activity act;
    private final WebView web;
    private final Map<String, RewardedAd> loaded = new HashMap<>();
    private final Map<String, Integer> fails = new HashMap<>();
    private final AtomicBoolean started = new AtomicBoolean(false);
    private ConsentInformation consent;
    private final Handler main = new Handler(Looper.getMainLooper());

    /** analytics consent (Consent Mode v2) follows the same consent form; MainActivity points this at Telemetry */
    Runnable onConsent;
    Ads(Activity act, WebView web) { this.act = act; this.web = web; }

    static String unit(String p) {
        switch (p) {
            case "offline2x": return BuildConfig.ADMOB_OFFLINE2X;
            case "surge": return BuildConfig.ADMOB_SURGE;
            case "hasten": return BuildConfig.ADMOB_HASTEN;
            default: return BuildConfig.ADMOB_CHEST;
        }
    }

    /** Consent first (shows the form only where the law requires it), then the SDK, then preload every placement. */
    void init() {
        act.runOnUiThread(() -> {
            consent = UserMessagingPlatform.getConsentInformation(act);
            ConsentRequestParameters params = new ConsentRequestParameters.Builder().setTagForUnderAgeOfConsent(false).build();
            consent.requestConsentInfoUpdate(act, params,
                () -> UserMessagingPlatform.loadAndShowConsentFormIfRequired(act, err -> {
                    emitPrivacy();
                    if (consent.canRequestAds()) start();
                }),
                err -> { if (onConsent != null) onConsent.run(); if (consent.canRequestAds()) start(); });
            if (consent.canRequestAds()) { if (onConsent != null) onConsent.run(); start(); } // consent from an earlier session
        });
    }

    /** Audience 13+ (not child-directed). Age is unknown per player and teens 13-15 are included, so "under the age of
     *  consent" stays UNSPECIFIED (not FALSE): Google and the consent form then apply the regional defaults. Test device only in DEV. */
    static final String[] TEST_DEVICES = { "ef1ed75f-fdaa-4dff-8ee8-ef5ae72ffe70" };
    private void start() {
        if (!started.compareAndSet(false, true)) return;
        RequestConfiguration.Builder rc = new RequestConfiguration.Builder()
            .setTagForChildDirectedTreatment(RequestConfiguration.TAG_FOR_CHILD_DIRECTED_TREATMENT_FALSE)
            .setTagForUnderAgeOfConsent(RequestConfiguration.TAG_FOR_UNDER_AGE_OF_CONSENT_UNSPECIFIED)
            .setMaxAdContentRating(RequestConfiguration.MAX_AD_CONTENT_RATING_T); // teens 13-15 are in the audience: no mature (MA) ads
        if (BuildConfig.ADMOB_TEST) rc.setTestDeviceIds(java.util.Arrays.asList(TEST_DEVICES));
        MobileAds.setRequestConfiguration(rc.build());
        new Thread(() -> MobileAds.initialize(act, status -> act.runOnUiThread(() -> { for (String p : PLACEMENTS) load(p); })), "ads-init").start();
    }

    private void load(final String p) {
        if (loaded.containsKey(p)) return;
        RewardedAd.load(act, unit(p), new AdRequest.Builder().build(), new RewardedAdLoadCallback() {
            @Override public void onAdLoaded(@NonNull RewardedAd ad) { loaded.put(p, ad); fails.put(p, 0); emit("ready", p, true); }
            @Override public void onAdFailedToLoad(@NonNull LoadAdError e) {
                int n = fails.containsKey(p) ? fails.get(p) + 1 : 1; fails.put(p, n);
                emit("ready", p, false);
                // back off: 30s, 60s, 2m ... capped at 10 minutes
                main.postDelayed(() -> load(p), Math.min(600_000L, 30_000L << Math.min(5, n - 1)));
            }
        });
    }

    void show(final String p) {
        act.runOnUiThread(() -> {
            final RewardedAd ad = loaded.remove(p);
            if (ad == null) { done(p, false); load(p); return; }
            emit("ready", p, false);
            final boolean[] earned = { false };
            ad.setFullScreenContentCallback(new FullScreenContentCallback() {
                @Override public void onAdDismissedFullScreenContent() { done(p, earned[0]); load(p); }
                @Override public void onAdFailedToShowFullScreenContent(@NonNull AdError e) { done(p, false); load(p); }
            });
            ad.show(act, reward -> earned[0] = true);
        });
    }

    boolean privacyRequired() {
        return consent != null && consent.getPrivacyOptionsRequirementStatus() == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED;
    }

    void privacyOptions() {
        act.runOnUiThread(() -> UserMessagingPlatform.showPrivacyOptionsForm(act, err -> { emitPrivacy(); if (consent.canRequestAds()) start(); }));
    }

    private void emitPrivacy() { if (onConsent != null) onConsent.run(); send("{\"t\":\"privacy\",\"required\":" + privacyRequired() + "}"); }
    private void emit(String t, String p, boolean ok) { send("{\"t\":\"" + t + "\",\"p\":" + JSONObject.quote(p) + ",\"ok\":" + ok + "}"); }
    private void done(String p, boolean earned) { send("{\"t\":\"done\",\"p\":" + JSONObject.quote(p) + ",\"earned\":" + earned + "}"); }
    private void send(final String json) { act.runOnUiThread(() -> web.evaluateJavascript("window.__onAds && window.__onAds(" + json + ")", null)); }
}
