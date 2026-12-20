package ru.prizrak.launcher

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        window.statusBarColor = Color.rgb(9, 10, 19)
        window.navigationBarColor = Color.rgb(9, 10, 19)

        val rootLayout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(28), dp(32), dp(28), dp(32))
            setBackgroundColor(Color.rgb(9, 10, 19))
        }

        val emblem = ImageView(this).apply {
            setImageResource(R.drawable.ic_ghost)
            scaleType = ImageView.ScaleType.FIT_CENTER
            contentDescription = "Символ призрака"
        }
        rootLayout.addView(emblem, LinearLayout.LayoutParams(dp(82), dp(82)).apply {
            gravity = Gravity.CENTER_HORIZONTAL
            bottomMargin = dp(14)
        })

        val title = TextView(this).apply {
            text = "П Р И З Р А К"
            textSize = 27f
            typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            letterSpacing = 0.08f
        }
        rootLayout.addView(title, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(8) })

        val subtitle = TextView(this).apply {
            text = "ТВОЙ ПОРТАЛ В МИР MINECRAFT"
            textSize = 12f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(157, 159, 181))
            letterSpacing = 0.12f
        }
        rootLayout.addView(subtitle, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(38) })

        val launchButton = Button(this).apply {
            text = "ЗАПУСТИТЬ MINECRAFT"
            textSize = 14f
            typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
            setTextColor(Color.WHITE)
            background = GradientDrawable().apply {
                setColor(Color.rgb(111, 92, 238))
                cornerRadius = dp(18).toFloat()
            }
            setPadding(dp(20), dp(10), dp(20), dp(10))
            setOnClickListener { launchMinecraft() }
        }
        rootLayout.addView(launchButton, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            dp(58)
        ))

        val footer = TextView(this).apply {
            text = "ОФИЦИАЛЬНАЯ ВЕРСИЯ • ANDROID"
            textSize = 10f
            gravity = Gravity.CENTER
            setTextColor(Color.rgb(110, 112, 137))
            letterSpacing = 0.08f
        }
        rootLayout.addView(footer, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.WRAP_CONTENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { gravity = Gravity.CENTER_HORIZONTAL; topMargin = dp(22) })

        setContentView(rootLayout)
    }

    private fun launchMinecraft() {
        val launchIntent = packageManager.getLaunchIntentForPackage(MINECRAFT_PACKAGE)
        if (launchIntent == null) {
            Toast.makeText(this, "Не удалось найти установленный Minecraft.", Toast.LENGTH_LONG).show()
            return
        }

        try {
            startActivity(launchIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: android.content.ActivityNotFoundException) {
            Toast.makeText(this, "Не удалось открыть Minecraft.", Toast.LENGTH_LONG).show()
        }
    }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()

    private companion object {
        const val MINECRAFT_PACKAGE = "com.mojang.minecraftpe"
    }
}
