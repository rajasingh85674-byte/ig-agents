package com.ankit.studio

import android.annotation.SuppressLint
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.appcompat.app.AppCompatActivity
import androidx.webkit.WebViewAssetLoader

class MainActivity : AppCompatActivity() {

    private lateinit var engine: PythonEngine

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        engine = PythonEngine(this)
        engine.start()

        val webView = WebView(this)
        setContentView(webView)

        val assetLoader = WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this))
            .build()

        webView.settings.javaScriptEnabled = true
        webView.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest) =
                assetLoader.shouldInterceptRequest(request.url)
        }
        webView.addJavascriptInterface(BrainBridge(engine), "AndroidBrain")
        webView.loadUrl("https://appassets.androidplatform.net/assets/voicebrain/index.html")
    }

    private class BrainBridge(private val engine: PythonEngine) {
        @JavascriptInterface fun getStatus(): String = engine.getStatus()
        @JavascriptInterface fun setupCheck(): String = engine.setupCheck()
        @JavascriptInterface fun compileProject(): String = engine.compileProject()
        @JavascriptInterface fun getHistory(): String = engine.getHistory()
        @JavascriptInterface fun prepareComedy0002(): String = engine.prepareComedy0002()
        @JavascriptInterface fun inspectApprovedQueue(): String = engine.inspectApprovedQueue()
    }
}
