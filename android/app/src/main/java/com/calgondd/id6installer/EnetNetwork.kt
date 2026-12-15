package com.calgondd.id6installer

import android.content.Context
import android.net.ConnectivityManager
import android.net.LinkProperties
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import java.net.Inet4Address

/**
 * Follows the USB Ethernet network (the ENET cable) and tells the installer its addresses, and ties the
 * installer's car sockets to it, so nothing for the car goes out over Wi-Fi or mobile data.
 */
class EnetNetwork(context: Context) {
    private val cm = context.getSystemService(ConnectivityManager::class.java)
    @Volatile private var current: Network? = null

    private val callback = object : ConnectivityManager.NetworkCallback() {
        override fun onLinkPropertiesChanged(network: Network, lp: LinkProperties) {
            current = network
            val v4 = lp.linkAddresses.mapNotNull { (it.address as? Inet4Address)?.hostAddress }
            Bridge.setLocalAddrs(v4.joinToString(","))
            Bridge.setNetwork(network.networkHandle)
        }

        override fun onLost(network: Network) {
            if (network == current) {
                current = null
                Bridge.setLocalAddrs("")
                Bridge.setNetwork(0)
            }
        }
    }

    fun start() {
        val request = NetworkRequest.Builder()
            .addTransportType(NetworkCapabilities.TRANSPORT_ETHERNET)
            .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET) // the car link has no internet
            .build()
        cm.registerNetworkCallback(request, callback)
    }

    fun stop() = cm.unregisterNetworkCallback(callback)
}
