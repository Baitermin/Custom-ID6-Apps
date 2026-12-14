package com.calgondd.id6installer

import android.content.Context
import android.content.Intent
import androidx.core.content.FileProvider
import java.io.File
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

/** Hands the newest diagnostics folder (vehicle_actions.go: <home>/Desktop/ID6-App-Installer-diagnostics-*) to
 * Android's Share sheet as one zip, since a phone has no Desktop folder to open. */
object Share {
    fun lastDiagnostics(context: Context) {
        val folder = File(context.filesDir, "Desktop")
            .listFiles { f -> f.isDirectory && f.name.startsWith("ID6-App-Installer-diagnostics-") }
            ?.maxByOrNull { it.name } ?: return
        val outDir = File(context.cacheDir, "share").apply { deleteRecursively(); mkdirs() }
        val zip = File(outDir, folder.name + ".zip")
        ZipOutputStream(zip.outputStream()).use { out ->
            folder.walkTopDown().filter { it.isFile }.forEach { file ->
                out.putNextEntry(ZipEntry(folder.name + "/" + file.relativeTo(folder).invariantSeparatorsPath))
                file.inputStream().use { it.copyTo(out) }
                out.closeEntry()
            }
        }
        val uri = FileProvider.getUriForFile(context, "com.calgondd.id6installer.files", zip)
        val send = Intent(Intent.ACTION_SEND).setType("application/zip").putExtra(Intent.EXTRA_STREAM, uri)
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        context.startActivity(Intent.createChooser(send, "Share diagnostics"))
    }
}
