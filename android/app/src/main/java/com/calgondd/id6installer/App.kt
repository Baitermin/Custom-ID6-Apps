package com.calgondd.id6installer

import android.app.Application

/** The installer, the cable network and the event thread live here, so they outlive any one screen. */
class App : Application() {
    override fun onCreate() {
        super.onCreate()
        Bridge.init(filesDir.absolutePath, DataKey.get(this))
        EnetNetwork(this).start()
        EventPump.start(this)
    }
}
