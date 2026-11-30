package com.stone3999.rooms4ums_mobile

import android.content.Intent
import android.util.Log
import com.google.android.gms.wearable.MessageEvent
import com.google.android.gms.wearable.WearableListenerService
import org.json.JSONException
import org.json.JSONObject

class WearCommandListenerService : WearableListenerService() {
    override fun onMessageReceived(messageEvent: MessageEvent) {
        if (messageEvent.path != PATH_CALL_CONTROL) return

        val payload = try {
            JSONObject(messageEvent.data.toString(Charsets.UTF_8))
        } catch (error: JSONException) {
            Log.e(TAG, "Control del reloj inválido", error)
            return
        }
        val action = payload.optString("action")
        if (action !in ALLOWED_ACTIONS) {
            Log.w(TAG, "Control del reloj desconocido: $action")
            return
        }

        sendBroadcast(
            Intent(MainActivity.ACTION_WEAR_COMMAND)
                .setPackage(packageName)
                .putExtra(MainActivity.EXTRA_ACTION, action),
        )
    }

    companion object {
        private const val TAG = "Rooms4umsWearControl"
        private const val PATH_CALL_CONTROL = "/rooms4ums/call-control"
        private val ALLOWED_ACTIONS = setOf("toggleMute", "endCall")
    }
}
