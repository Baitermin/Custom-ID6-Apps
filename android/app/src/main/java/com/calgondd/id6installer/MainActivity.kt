package com.calgondd.id6installer

import android.Manifest
import android.app.Activity
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.TextView
import androidx.webkit.WebViewAssetLoader
import org.json.JSONObject

class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var cover: TextView
    private lateinit var share: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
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

        // Shown when the app is opened again while a car action started earlier is still running: this new page
        // missed that action's progress, so it waits under the cover and reloads when the action is done.
        cover = TextView(this).apply {
            text = "Still working on your car…\nKeep the cable connected."
            textSize = 20f
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.argb(235, 20, 22, 28))
            isClickable = true // nothing under it can be pressed
            visibility = if (EventPump.busy) View.VISIBLE else View.GONE
        }
        share = Button(this).apply {
            text = "Share diagnostics"
            visibility = View.GONE
            setOnClickListener { visibility = View.GONE; Share.lastDiagnostics(this@MainActivity) }
        }
        setContentView(FrameLayout(this).apply {
            addView(web)
            addView(cover, FrameLayout.LayoutParams(-1, -1))
            addView(share, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { bottomMargin = 48 })
        })
        web.loadUrl(PAGE)
        EventPump.screen = this

        // Android 13+: the "Working on your car" notification needs this; without it the work still runs.
        if (Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        }
    }

    override fun onDestroy() {
        if (EventPump.screen === this) EventPump.screen = null
        web.destroy()
        super.onDestroy()
    }

    /** Called on the event thread. */
    fun onInstallerEvent(kind: String, payloadJson: String) {
        when (kind) {
            "quit" -> runOnUiThread { finish() }
            "busy" -> runOnUiThread { share.visibility = View.GONE }
            "idle" -> runOnUiThread {
                if (cover.visibility == View.VISIBLE) {
                    cover.visibility = View.GONE
                    web.reload()
                }
            }
            else -> runOnUiThread {
                web.evaluateJavascript(Events.pageJs(kind, payloadJson), null)
                if (kind == "diagnostics" && runCatching { JSONObject(payloadJson).optString("Error") }.getOrNull() == "") {
                    share.visibility = View.VISIBLE
                }
            }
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
