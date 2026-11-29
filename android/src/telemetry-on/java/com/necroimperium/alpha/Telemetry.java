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
            // ads consent is handled by Google's consent form; analytics never feeds ad personalization
            Map<FirebaseAnalytics.ConsentType, FirebaseAnalytics.ConsentStatus> c = new EnumMap<>(FirebaseAnalytics.ConsentType.class);
            c.put(FirebaseAnalytics.ConsentType.ANALYTICS_STORAGE, FirebaseAnalytics.ConsentStatus.GRANTED);
            c.put(FirebaseAnalytics.ConsentType.AD_STORAGE, FirebaseAnalytics.ConsentStatus.DENIED);
            c.put(FirebaseAnalytics.ConsentType.AD_USER_DATA, FirebaseAnalytics.ConsentStatus.DENIED);
            c.put(FirebaseAnalytics.ConsentType.AD_PERSONALIZATION, FirebaseAnalytics.ConsentStatus.DENIED);
            fa.setConsent(c);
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

    void error(String message, String stack) {
        try {
            FirebaseCrashlytics.getInstance().log(stack == null ? "" : stack);
            FirebaseCrashlytics.getInstance().recordException(new RuntimeException("JS: " + message));
        } catch (Exception ignored) { }
    }

    void setUser(String uid) {
        try { FirebaseCrashlytics.getInstance().setUserId(uid == null ? "" : uid); if (fa != null) fa.setUserId(uid == null || uid.isEmpty() ? null : uid); } catch (Exception ignored) { }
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
