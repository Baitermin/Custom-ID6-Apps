package com.calgondd.id6installer

import org.json.JSONObject

/** One thread for the whole app that takes the installer's events and hands them to the screen that is open. */
object EventPump {
    @Volatile var screen: MainActivity? = null
    private var started = false

    @Synchronized fun start() {
        if (started) return
        started = true
        Thread({
            while (true) {
                val event = JSONObject(Bridge.nextEvent())
                val kind = event.getString("Kind")
                val payload = if (event.isNull("Payload")) "null" else event.get("Payload").toString()
                screen?.onInstallerEvent(kind, payload)
            }
        }, "installer-events").apply { isDaemon = true }.start()
    }
}
