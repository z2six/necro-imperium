package com.necroimperium.alpha;

import android.app.Activity;
import android.webkit.WebView;

import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.PurchasesUpdatedListener;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryPurchasesParams;
import com.android.billingclient.api.QueryProductDetailsResult;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Google Play Billing for one-time, non-consumable products (supporter pack, starter bundle, cosmetics).
 * Every event goes to the game as window.__onBilling(json):
 *   {t:'ready', products:[{sku, price}]}   connected, with localized prices
 *   {t:'owned', skus:[...]}                owned products (restore)
 *   {t:'purchased', sku, item}             a purchase completed (item = {sku, token, orderId, acked})
 *   {t:'pending', sku}                     payment pending (e.g. cash); granted later via 'owned'
 *   {t:'result', sku, code}                cancel / error / unavailable for a launched purchase
 * With VERIFY_PURCHASES the game acknowledges through ack(token) only after the studio backend confirmed the purchase
 * (fail closed: an unconfirmed purchase is never acknowledged, so Play refunds it after 3 days). Without it, acknowledged here.
 */
final class Billing implements PurchasesUpdatedListener {
    private final Activity act;
    private final WebView web;
    private BillingClient client;
    private final Map<String, ProductDetails> details = new HashMap<>();
    private List<String> skus = new ArrayList<>();
    private String pendingSku = null;
    private final boolean ackAfterVerify = BuildConfig.VERIFY_PURCHASES;

    Billing(Activity act, WebView web) { this.act = act; this.web = web; }

    void connect(String skuCsv) {
        skus = new ArrayList<>();
        for (String s : skuCsv.split(",")) if (!s.trim().isEmpty()) skus.add(s.trim());
        if (client == null) client = BillingClient.newBuilder(act).setListener(this)
            .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
            .enableAutoServiceReconnection().build();
        if (client.isReady()) { loadProducts(); return; }
        client.startConnection(new BillingClientStateListener() {
            @Override public void onBillingSetupFinished(BillingResult r) {
                if (r.getResponseCode() == BillingClient.BillingResponseCode.OK) loadProducts();
                else emit(new JSONObjectB().put("t", "unavailable").put("code", r.getResponseCode()).put("msg", r.getDebugMessage()).o);
            }
            @Override public void onBillingServiceDisconnected() { /* reconnect on the next call */ }
        });
    }

    private void loadProducts() {
        List<QueryProductDetailsParams.Product> ps = new ArrayList<>();
        for (String s : skus) ps.add(QueryProductDetailsParams.Product.newBuilder().setProductId(s).setProductType(BillingClient.ProductType.INAPP).build());
        if (ps.isEmpty()) return;
        // Billing 8: the callback gets a QueryProductDetailsResult (products that weren't found are listed separately)
        client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(ps).build(), (r, res) -> {
            JSONArray arr = new JSONArray();
            List<ProductDetails> list = res != null ? res.getProductDetailsList() : null;
            if (list != null) for (ProductDetails d : list) {
                details.put(d.getProductId(), d);
                ProductDetails.OneTimePurchaseOfferDetails o = d.getOneTimePurchaseOfferDetails();
                arr.put(new JSONObjectB().put("sku", d.getProductId()).put("price", o != null ? o.getFormattedPrice() : "").o);
            }
            emit(new JSONObjectB().put("t", "ready").put("products", arr).o);
            restore();
        });
    }

    void restore() {
        if (client == null || !client.isReady()) { emit(new JSONObjectB().put("t", "unavailable").put("code", -1).o); return; }
        client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build(), (r, purchases) -> {
            JSONArray owned = new JSONArray(), items = new JSONArray();
            for (Purchase p : purchases) if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) {
                if (!ackAfterVerify) acknowledge(p);
                for (String s : p.getProducts()) { owned.put(s); items.put(item(s, p)); }
            }
            emit(new JSONObjectB().put("t", "owned").put("skus", owned).put("items", items).o);
        });
    }

    void purchase(final String sku) {
        act.runOnUiThread(() -> {
            ProductDetails d = details.get(sku);
            if (client == null || !client.isReady() || d == null) { emit(new JSONObjectB().put("t", "result").put("sku", sku).put("code", "unavailable").o); return; }
            pendingSku = sku;
            List<BillingFlowParams.ProductDetailsParams> l = new ArrayList<>();
            l.add(BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(d).build());
            BillingResult r = client.launchBillingFlow(act, BillingFlowParams.newBuilder().setProductDetailsParamsList(l).build());
            if (r.getResponseCode() != BillingClient.BillingResponseCode.OK) onPurchasesUpdated(r, null);
        });
    }

    @Override public void onPurchasesUpdated(BillingResult r, List<Purchase> purchases) {
        int code = r.getResponseCode();
        String sku = pendingSku; pendingSku = null;
        if (code == BillingClient.BillingResponseCode.OK && purchases != null) {
            for (Purchase p : purchases) handle(p);
        } else if (code == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
            restore();
            if (sku != null) emit(new JSONObjectB().put("t", "purchased").put("sku", sku).o);
        } else {
            String c = code == BillingClient.BillingResponseCode.USER_CANCELED ? "cancel" : "error:" + code;
            emit(new JSONObjectB().put("t", "result").put("sku", sku == null ? "" : sku).put("code", c).put("msg", r.getDebugMessage()).o);
        }
    }

    private void handle(Purchase p) {
        for (String s : p.getProducts()) {
            if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) { if (!ackAfterVerify) acknowledge(p); emit(new JSONObjectB().put("t", "purchased").put("sku", s).put("item", item(s, p)).o); }
            else if (p.getPurchaseState() == Purchase.PurchaseState.PENDING) emit(new JSONObjectB().put("t", "pending").put("sku", s).o);
        }
    }

    private static JSONObject item(String sku, Purchase p) {
        return new JSONObjectB().put("sku", sku).put("token", p.getPurchaseToken()).put("orderId", p.getOrderId() == null ? "" : p.getOrderId()).put("acked", p.isAcknowledged()).o;
    }

    /** called by the game after the backend confirmed the purchase and the item was granted */
    void ack(String token) {
        if (client == null || !client.isReady() || token == null || token.isEmpty()) return;
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(token).build(), r -> { });
    }

    /** non-consumables must be acknowledged within 3 days or Play refunds them */
    private void acknowledge(Purchase p) {
        if (p.isAcknowledged()) return;
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.getPurchaseToken()).build(), r -> { });
    }

    private void emit(final JSONObject o) {
        act.runOnUiThread(() -> web.evaluateJavascript("window.__onBilling && window.__onBilling(" + o.toString() + ")", null));
    }

    /** JSONObject.put throws a checked exception; this wrapper keeps the call sites short */
    private static final class JSONObjectB {
        final JSONObject o = new JSONObject();
        JSONObjectB put(String k, Object v) { try { o.put(k, v); } catch (Exception ignored) { } return this; }
    }
}
