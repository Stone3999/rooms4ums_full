package com.rooms4ums.wear

import android.app.Activity
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.content.SharedPreferences
import android.view.View
import android.widget.Button
import android.widget.TextView
import androidx.core.app.ActivityCompat

class MainActivity : Activity() {
    private lateinit var notificationHistory: TextView
    private lateinit var callControls: View
    private lateinit var callStatus: TextView
    private lateinit var muteCallButton: Button
    private lateinit var endCallButton: Button
    private lateinit var notificationHeading: View
    private lateinit var notificationHistoryContainer: View
    private var hasNotificationHistory = false

    private val notificationPrefsListener =
        SharedPreferences.OnSharedPreferenceChangeListener { _, key ->
            when (key) {
                WearPostNotifier.KEY_POSTS -> updateNotificationHistory()
                WearCallState.KEY_ACTIVE, WearCallState.KEY_MUTED -> updateCallControls()
            }
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        notificationHistory = findViewById(R.id.notification_history)
        callControls = findViewById(R.id.call_controls)
        callStatus = findViewById(R.id.call_status)
        muteCallButton = findViewById(R.id.mute_call_button)
        endCallButton = findViewById(R.id.end_call_button)
        notificationHeading = findViewById(R.id.notification_heading)
        notificationHistoryContainer = findViewById(R.id.notification_history_container)
        muteCallButton.setOnClickListener {
            WearCallControl.send(this, "toggleMute")
        }
        endCallButton.setOnClickListener {
            WearCallControl.send(this, "endCall")
        }
        requestNotificationPermission()
        recordPostFromIntent(intent)
        updateNotificationHistory()
        updateCallControls()
    }

    override fun onResume() {
        super.onResume()
        getSharedPreferences(
            WearPostNotifier.PREFERENCES,
            MODE_PRIVATE,
        ).registerOnSharedPreferenceChangeListener(notificationPrefsListener)
        getSharedPreferences(
            WearCallState.PREFERENCES,
            MODE_PRIVATE,
        ).registerOnSharedPreferenceChangeListener(notificationPrefsListener)
        updateNotificationHistory()
        updateCallControls()
    }

    override fun onPause() {
        getSharedPreferences(
            WearPostNotifier.PREFERENCES,
            MODE_PRIVATE,
        ).unregisterOnSharedPreferenceChangeListener(notificationPrefsListener)
        getSharedPreferences(
            WearCallState.PREFERENCES,
            MODE_PRIVATE,
        ).unregisterOnSharedPreferenceChangeListener(notificationPrefsListener)
        super.onPause()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        recordPostFromIntent(intent)
        updateNotificationHistory()
        updateCallControls()
    }

    private fun recordPostFromIntent(intent: Intent?) {
        val extras = intent?.extras ?: return
        val postId = extras.getString("postId") ?: return
        val title = extras.getString("title")
            ?: extras.getString("gcm.n.title")
            ?: "Nueva publicación"
        val body = extras.getString("body")
            ?: extras.getString("gcm.n.body")
            ?: "Hay una publicación nueva en Rooms4ums"
        WearPostNotifier.recordPost(this, postId, title, body)
    }

    private fun updateNotificationHistory() {
        val history = WearPostNotifier.history(this)
        notificationHistory.text = history.text
        hasNotificationHistory = history.hasPosts
        updateCallControls()
    }

    private fun updateCallControls() {
        val active = WearCallState.isActive(this)
        val muted = WearCallState.isMuted(this)
        callControls.visibility = if (active) View.VISIBLE else View.GONE
        val showNotifications = !active && hasNotificationHistory
        notificationHeading.visibility = if (showNotifications) View.VISIBLE else View.GONE
        notificationHistoryContainer.visibility =
            if (showNotifications) View.VISIBLE else View.GONE
        callStatus.text = if (muted) "LLAMADA ACTIVA · SILENCIADO" else "LLAMADA ACTIVA"
        muteCallButton.text = if (muted) "ACTIVAR MIC" else "SILENCIAR"
    }

    private fun requestNotificationPermission() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(android.Manifest.permission.POST_NOTIFICATIONS),
                NOTIFICATION_PERMISSION_REQUEST,
            )
        }
    }

    companion object {
        private const val NOTIFICATION_PERMISSION_REQUEST = 100
    }
}
