package com.calgondd.id6installer

import android.content.Context
import android.content.Intent
import org.json.JSONObject

/** One thread for the whole app that takes the installer's events, keeps car actions alive in the background, and
 * hands the events to the screen that is open. */
object EventPump {
    @Volatile var screen: MainActivity? = null
    /** A car action is running (between the installer's "busy" and "idle"). */
    @Volatile var busy = false
        private set
    /** The zip of the last successful diagnostics pull, also copied to Downloads (Share.kt). */
    @Volatile var diagnosticsZip: java.io.File? = null
        private set
    private var started = false

    @Synchronized fun start(context: Context) {
        if (started) return
        started = true
        val app = context.applicationContext
        Thread({
            while (true) {
                val event = JSONObject(Bridge.nextEvent())
                val kind = event.getString("Kind")
                val payload = if (event.isNull("Payload")) "null" else event.get("Payload").toString()
                when (kind) {
                    "busy" -> { busy = true; app.startForegroundService(Intent(app, CarActionService::class.java)) }
                    "idle" -> { busy = false; app.stopService(Intent(app, CarActionService::class.java)) }
                    "diagnostics" -> if (runCatching { JSONObject(payload).optString("Error") }.getOrNull() == "") {
                        diagnosticsZip = runCatching { Share.saveLastDiagnostics(app) }.getOrNull()
                    }
                }
                screen?.onInstallerEvent(kind, payload)
            }
        }, "installer-events").apply { isDaemon = true }.start()
    }
}
