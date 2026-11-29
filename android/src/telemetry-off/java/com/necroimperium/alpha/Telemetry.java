package com.necroimperium.alpha;

import android.app.Activity;

/** Built when no google-services.json is present: analytics, crash reports and remote config do nothing. */
final class Telemetry {
    Telemetry(Activity a) { }
    boolean enabled() { return false; }
    void event(String name, String paramsJson) { }
    void error(String message, String stack) { }
    void setUser(String uid) { }
    void fetchConfig(Runnable done) { done.run(); }
    String config() { return "{}"; }
}
