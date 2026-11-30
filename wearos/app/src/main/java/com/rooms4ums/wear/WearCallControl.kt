package com.rooms4ums.wear

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build
import android.util.Log
import androidx.core.app.NotificationCompat
import com.google.android.gms.wearable.Wearable
import org.json.JSONObject
import java.util.concurrent.atomic.AtomicInteger

object WearCallState {
    const val PREFERENCES = "rooms4ums_call_state"
    const val KEY_ACTIVE = "active"
    const val KEY_MUTED = "muted"

    fun isActive(context: Context): Boolean =
        context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)
            .getBoolean(KEY_ACTIVE, false)

    fun isMuted(context: Context): Boolean =
        context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)
            .getBoolean(KEY_MUTED, false)

    fun update(context: Context, active: Boolean, muted: Boolean) {
        context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)
            .edit()
            .putBoolean(KEY_ACTIVE, active)
            .putBoolean(KEY_MUTED, muted)
            .apply()
        if (active) {
            WearCallNotifier.show(context, muted)
        } else {
            WearCallNotifier.dismiss(context)
        }
    }
}

object WearCallNotifier {
    private const val CHANNEL_ID = "rooms4ums_calls"
    private const val NOTIFICATION_ID = 4200

    fun show(context: Context, muted: Boolean) {
        val manager = context.getSystemService(NotificationManager::class.java) ?: return
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            manager.createNotificationChannel(
                NotificationChannel(
                    CHANNEL_ID,
                    "Llamadas de voz",
                    NotificationManager.IMPORTANCE_HIGH,
                ).apply {
                    description = "Controles de llamada de Rooms4ums"
                    setSound(null, null)
                },
            )
        }

        val openIntent = Intent(context, MainActivity::class.java)
        val openPendingIntent = PendingIntent.getActivity(
            context,
            NOTIFICATION_ID,
            openIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        val muteText = if (muted) "Activar micrófono" else "Silenciar"
        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_watch_notification)
            .setContentTitle("Llamada de voz activa")
            .setContentText(if (muted) "Micrófono silenciado" else "En Rooms4ums")
            .setCategory(NotificationCompat.CATEGORY_CALL)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setContentIntent(openPendingIntent)
            .addAction(
                R.drawable.ic_watch_notification,
                muteText,
                actionPendingIntent(context, WearCallActionReceiver.ACTION_TOGGLE_MUTE, 4201),
            )
            .addAction(
                R.drawable.ic_watch_notification,
                "Colgar",
                actionPendingIntent(context, WearCallActionReceiver.ACTION_END_CALL, 4202),
            )
            .build()
        manager.notify(NOTIFICATION_ID, notification)
    }

    fun dismiss(context: Context) {
        context.getSystemService(NotificationManager::class.java)
            ?.cancel(NOTIFICATION_ID)
    }

    private fun actionPendingIntent(
        context: Context,
        action: String,
        requestCode: Int,
    ): PendingIntent {
        val intent = Intent(context, WearCallActionReceiver::class.java).setAction(action)
        return PendingIntent.getBroadcast(
            context,
            requestCode,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
    }
}

class WearCallActionReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val action = when (intent.action) {
            ACTION_TOGGLE_MUTE -> "toggleMute"
            ACTION_END_CALL -> "endCall"
            else -> return
        }
        val pendingResult = goAsync()
        WearCallControl.send(context, action) { pendingResult.finish() }
    }

    companion object {
        const val ACTION_TOGGLE_MUTE = "com.rooms4ums.wear.TOGGLE_MUTE"
        const val ACTION_END_CALL = "com.rooms4ums.wear.END_CALL"
    }
}

object WearCallControl {
    private const val TAG = "Rooms4umsWearControl"
    private const val PATH_CALL_CONTROL = "/rooms4ums/call-control"

    fun send(context: Context, action: String, onComplete: () -> Unit = {}) {
        if (action !in setOf("toggleMute", "endCall")) return
        val payload = JSONObject().put("action", action).toString().toByteArray(Charsets.UTF_8)

        Wearable.getNodeClient(context).connectedNodes
            .addOnSuccessListener { nodes ->
                if (nodes.isEmpty()) {
                    Log.w(TAG, "No hay teléfono conectado para enviar $action")
                    onComplete()
                    return@addOnSuccessListener
                }
                val remaining = AtomicInteger(nodes.size)
                nodes.forEach { node ->
                    Wearable.getMessageClient(context)
                        .sendMessage(node.id, PATH_CALL_CONTROL, payload)
                        .addOnFailureListener { error ->
                            Log.e(TAG, "No se pudo enviar $action al teléfono", error)
                        }
                        .addOnCompleteListener {
                            if (remaining.decrementAndGet() == 0) onComplete()
                        }
                }
            }
            .addOnFailureListener { error ->
                Log.e(TAG, "No se pudieron consultar los teléfonos conectados", error)
                onComplete()
            }
    }
}
