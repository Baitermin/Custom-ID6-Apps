package com.calgondd.id6installer

import android.app.Activity
import android.net.Uri
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.webkit.WebViewAssetLoader

class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var enet: EnetNetwork

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Task 5 replaces this placeholder key with one kept by the Android Keystore.
        Bridge.init(filesDir.absolutePath, "0".repeat(64))
        enet = EnetNetwork(this).also { it.start() }

        val loader = WebViewAssetLoader.Builder().addPathHandler("/", PageHandler(this)).build()
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true // the page keeps its theme and language there
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false
        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
                loader.shouldInterceptRequest(request.url)

            // The page never leaves the app's own address.
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest) =
                request.url.host != Uri.parse(PAGE).host
        }
        web.addJavascriptInterface(NativeCalls(), "ID6Native")
        setContentView(web)
        web.loadUrl(PAGE)

        EventPump.screen = this
        EventPump.start()
    }

    override fun onDestroy() {
        if (EventPump.screen === this) EventPump.screen = null
        enet.stop()
        web.destroy()
        super.onDestroy()
    }

    /** Called on the event thread. */
    fun onInstallerEvent(kind: String, payloadJson: String) {
        when (kind) {
            "quit" -> runOnUiThread { finish() }
            "busy", "idle" -> Unit // Task 6 keeps the app alive while busy
            else -> runOnUiThread { web.evaluateJavascript(Events.pageJs(kind, payloadJson), null) }
        }
    }

    private class NativeCalls {
        @JavascriptInterface
        fun call(name: String, argsJson: String): String = Bridge.call(name, argsJson)
    }

    companion object {
        const val PAGE = "https://appassets.androidplatform.net/web/index.html"
    }
}
