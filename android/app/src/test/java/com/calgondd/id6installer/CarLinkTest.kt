package com.calgondd.id6installer

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class CarLinkTest {
    private val cable = CarLink(1, true, listOf("169.254.10.20"))
    private val adapter = CarLink(2, false, listOf("169.254.128.50"))
    private val home = CarLink(3, false, listOf("192.168.1.40"))

    @Test fun cableIsUsed() = assertEquals(cable, pickCarLink(listOf(cable)))
    @Test fun wifiAdapterIsUsedWithoutACable() = assertEquals(adapter, pickCarLink(listOf(home, adapter)))
    @Test fun cableWinsOverWifiAdapter() = assertEquals(cable, pickCarLink(listOf(adapter, cable)))
    @Test fun homeWifiIsNeverTheCar() = assertNull(pickCarLink(listOf(home)))
    @Test fun adapterOnAnotherRangeIsRefused() =
        assertNull(pickCarLink(listOf(CarLink(4, false, listOf("192.168.16.100")))))
    @Test fun cableStillWaitingForItsAddressIsKept() {
        val waiting = CarLink(5, true, emptyList())
        assertEquals(waiting, pickCarLink(listOf(home, waiting)))
        assertEquals(adapter, pickCarLink(listOf(waiting, adapter)))
    }
    @Test fun nothingConnected() = assertNull(pickCarLink(emptyList()))
}
