package com.necroimperium.alpha;

import android.app.Activity;
import android.os.Bundle;

import com.google.firebase.FirebaseApp;
import com.google.firebase.analytics.FirebaseAnalytics;
import com.google.firebase.crashlytics.FirebaseCrashlytics;
import com.google.firebase.remoteconfig.FirebaseRemoteConfig;
import com.google.firebase.remoteconfig.FirebaseRemoteConfigSettings;

import org.json.JSONObject;

import java.util.EnumMap;
import java.util.Iterator;
import java.util.Map;

/** Firebase Analytics + Crashlytics + Remote Config (built only when google-services.json is present). */
final class Telemetry {
    private FirebaseAnalytics fa;
    private FirebaseRemoteConfig rc;

    Telemetry(Activity a) {
        try {
            if (FirebaseApp.getApps(a).isEmpty()) FirebaseApp.initializeApp(a);
            fa = FirebaseAnalytics.getInstance(a);
            // Consent Mode v2: everything denied until Google's consent form (UMP) has answered (consentFromUmp).
            // The manifest sets the same defaults, so nothing is stored before this code runs. Ad types stay denied:
            // analytics never feeds ad personalization (AdMob reads the consent form's own TCF string).
            Map<FirebaseAnalytics.ConsentType, FirebaseAnalytics.ConsentStatus> c = new EnumMap<>(FirebaseAnalytics.ConsentType.class);
            c.put(FirebaseAnalytics.ConsentType.ANALYTICS_STORAGE, FirebaseAnalytics.ConsentStatus.DENIED);
            c.put(FirebaseAnalytics.ConsentType.AD_STORAGE, FirebaseAnalytics.ConsentStatus.DENIED);
            c.put(FirebaseAnalytics.ConsentType.AD_USER_DATA, FirebaseAnalytics.ConsentStatus.DENIED);
            c.put(FirebaseAnalytics.ConsentType.AD_PERSONALIZATION, FirebaseAnalytics.ConsentStatus.DENIED);
            fa.setConsent(c);
            fa.setUserId(null); // earlier builds set one; the studio guide asks for none
            FirebaseCrashlytics.getInstance().setCustomKey("flavor", BuildConfig.FLAVOR);
            rc = FirebaseRemoteConfig.getInstance();
            rc.setConfigSettingsAsync(new FirebaseRemoteConfigSettings.Builder().setMinimumFetchIntervalInSeconds(BuildConfig.FLAVOR.equals("dev") ? 60 : 3600).build());
        } catch (Exception e) { fa = null; rc = null; }
    }
    boolean enabled() { return fa != null; }

    void event(String name, String paramsJson) {
        if (fa == null) return;
        Bundle b = new Bundle();
        try {
            JSONObject o = new JSONObject(paramsJson == null ? "{}" : paramsJson);
            for (Iterator<String> it = o.keys(); it.hasNext(); ) {
                String k = it.next(); Object v = o.get(k);
                if (v instanceof Integer || v instanceof Long) b.putLong(k, ((Number) v).longValue());
                else if (v instanceof Number) b.putDouble(k, ((Number) v).doubleValue());
                else b.putString(k, String.valueOf(v));
            }
        } catch (Exception ignored) { }
        fa.logEvent(name, b);
    }

    /** analytics storage: granted where no consent is required, otherwise only with TCF purpose 1 (store/access info) */
    void consentFromUmp(Activity a) {
        if (fa == null) return;
        try {
            int st = com.google.android.ump.UserMessagingPlatform.getConsentInformation(a).getConsentStatus();
            boolean ok;
            if (st == com.google.android.ump.ConsentInformation.ConsentStatus.NOT_REQUIRED) ok = true;
            else if (st == com.google.android.ump.ConsentInformation.ConsentStatus.OBTAINED) {
                String pc = android.preference.PreferenceManager.getDefaultSharedPreferences(a).getString("IABTCF_PurposeConsents", "");
                ok = pc.length() > 0 && pc.charAt(0) == '1';
            } else ok = false;
            Map<FirebaseAnalytics.ConsentType, FirebaseAnalytics.ConsentStatus> c = new EnumMap<>(FirebaseAnalytics.ConsentType.class);
            c.put(FirebaseAnalytics.ConsentType.ANALYTICS_STORAGE, ok ? FirebaseAnalytics.ConsentStatus.GRANTED : FirebaseAnalytics.ConsentStatus.DENIED);
            fa.setConsent(c);
        } catch (Exception ignored) { }
    }

    /** Crashlytics custom keys for triage (screen, wave, save version); never personal data */
    void keys(String json) {
        try {
            JSONObject o = new JSONObject(json);
            for (Iterator<String> it = o.keys(); it.hasNext(); ) { String k = it.next(); FirebaseCrashlytics.getInstance().setCustomKey(k, String.valueOf(o.get(k))); }
        } catch (Exception ignored) { }
    }

    void error(String message, String stack) {
        try {
            FirebaseCrashlytics.getInstance().log(stack == null ? "" : stack);
            FirebaseCrashlytics.getInstance().recordException(new RuntimeException("JS: " + message));
        } catch (Exception ignored) { }
    }

    void setUser(String uid) {
        // Crashlytics only (pseudonymous Firebase uid, covered by the privacy policy). No Analytics user id (studio guide §6).
        try { FirebaseCrashlytics.getInstance().setUserId(uid == null ? "" : uid); } catch (Exception ignored) { }
    }

    void fetchConfig(Runnable done) {
        if (rc == null) { done.run(); return; }
        rc.fetchAndActivate().addOnCompleteListener(t -> done.run());
    }

    String config() {
        JSONObject o = new JSONObject();
        if (rc == null) return "{}";
        try { for (String k : new String[]{ "live_config", "events", "min_version_code" }) o.put(k, rc.getString(k)); } catch (Exception ignored) { }
        return o.toString();
    }
}
