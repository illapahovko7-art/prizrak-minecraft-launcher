package ru.prizrak.launcher

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Intent
import android.os.Bundle
import android.widget.Toast

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val minecraftIntent = packageManager.getLaunchIntentForPackage(MINECRAFT_PACKAGE)
        if (minecraftIntent == null) {
            Toast.makeText(this, "Не удалось найти установленный Minecraft.", Toast.LENGTH_LONG).show()
            finish()
            return
        }

        try {
            startActivity(minecraftIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(this, "Не удалось открыть Minecraft.", Toast.LENGTH_LONG).show()
        } finally {
            finish()
        }
    }

    private companion object {
        const val MINECRAFT_PACKAGE = "com.mojang.minecraftpe"
    }
}
