package com.stone3999.rooms4ums_mobile

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import com.google.android.gms.wearable.CapabilityClient
import com.google.android.gms.wearable.Node
import com.google.android.gms.wearable.Wearable
import androidx.core.content.ContextCompat
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.EventChannel
import io.flutter.plugin.common.MethodChannel
import org.json.JSONObject

class MainActivity : FlutterActivity() {
    private val channelName = "rooms4ums/wear"
    private val eventsChannelName = "rooms4ums/wear_events"
    private var wearCommandSink: EventChannel.EventSink? = null
    private var wearCommandReceiverRegistered = false

    private val wearCommandReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            val action = intent?.getStringExtra(EXTRA_ACTION) ?: return
            wearCommandSink?.success(mapOf("action" to action))
        }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, channelName)
            .setMethodCallHandler { call, result ->
                when (call.method) {
                    "link" -> link(
                        call.argument<String>("jwt"),
                        call.argument<String>("username"),
                        result,
                    )
                    "updateCallState" -> updateCallState(
                        call.argument<Boolean>("active") ?: false,
                        call.argument<Boolean>("muted") ?: false,
                        result,
                    )
                    else -> result.notImplemented()
                }
            }
        EventChannel(flutterEngine.dartExecutor.binaryMessenger, eventsChannelName)
            .setStreamHandler(object : EventChannel.StreamHandler {
                override fun onListen(arguments: Any?, events: EventChannel.EventSink?) {
                    wearCommandSink = events
                }

                override fun onCancel(arguments: Any?) {
                    wearCommandSink = null
                }
            })
    }

    override fun onStart() {
        super.onStart()
        if (!wearCommandReceiverRegistered) {
            ContextCompat.registerReceiver(
                this,
                wearCommandReceiver,
                IntentFilter(ACTION_WEAR_COMMAND),
                ContextCompat.RECEIVER_NOT_EXPORTED,
            )
            wearCommandReceiverRegistered = true
        }
    }

    override fun onDestroy() {
        if (wearCommandReceiverRegistered) {
            unregisterReceiver(wearCommandReceiver)
            wearCommandReceiverRegistered = false
        }
        super.onDestroy()
    }

    private fun link(jwt: String?, username: String?, result: MethodChannel.Result) {
        if (jwt.isNullOrBlank()) {
            result.success(mapOf("ok" to false, "error" to "INICIA SESION EN EL CELULAR"))
            return
        }

        withWearAppNode(result) { node ->
            val payload = JSONObject()
                .put("jwt", jwt)
                .put("username", username.orEmpty())
                .toString()
                .toByteArray(Charsets.UTF_8)

            Wearable.getMessageClient(this)
                .sendMessage(node.id, PATH_LINK, payload)
                .addOnSuccessListener {
                    result.success(mapOf("ok" to true))
                }
                .addOnFailureListener { error ->
                    result.success(
                        mapOf("ok" to false, "error" to (error.message ?: "NO SE PUDO ACTIVAR")),
                    )
                }
        }
    }

    private fun updateCallState(active: Boolean, muted: Boolean, result: MethodChannel.Result) {
        withWearAppNode(result) { node ->
            val payload = JSONObject()
                .put("active", active)
                .put("muted", muted)
                .toString()
                .toByteArray(Charsets.UTF_8)

            Wearable.getMessageClient(this)
                .sendMessage(node.id, PATH_CALL_STATE, payload)
                .addOnSuccessListener {
                    result.success(mapOf("ok" to true))
                }
                .addOnFailureListener { error ->
                    result.success(
                        mapOf("ok" to false, "error" to (error.message ?: "RELOJ NO DISPONIBLE")),
                    )
                }
        }
    }

    private fun withWearAppNode(
        result: MethodChannel.Result,
        action: (Node) -> Unit,
    ) {
        Wearable.getCapabilityClient(this)
            .getCapability(WEAR_CAPABILITY, CapabilityClient.FILTER_REACHABLE)
            .addOnSuccessListener { capability ->
                val wearIds = capability.nodes.map { it.id }.toSet()
                Wearable.getNodeClient(this).connectedNodes
                    .addOnSuccessListener { nodes ->
                        val node = nodes.firstOrNull { it.id in wearIds }
                        if (node == null) {
                            result.success(
                                mapOf(
                                    "ok" to false,
                                    "error" to "ABRE ROOMS4UMS EN EL RELOJ E INTENTA DE NUEVO",
                                ),
                            )
                        } else {
                            action(node)
                        }
                    }
                    .addOnFailureListener { error ->
                        result.success(
                            mapOf("ok" to false, "error" to (error.message ?: "RELOJ NO DISPONIBLE")),
                        )
                    }
            }
            .addOnFailureListener { error ->
                result.success(
                    mapOf("ok" to false, "error" to (error.message ?: "RELOJ NO DISPONIBLE")),
                )
            }
    }

    companion object {
        private const val WEAR_CAPABILITY = "rooms4ums_wear"
        private const val PATH_LINK = "/rooms4ums/link"
        private const val PATH_CALL_STATE = "/rooms4ums/call-state"
        const val ACTION_WEAR_COMMAND = "com.stone3999.rooms4ums_mobile.WEAR_COMMAND"
        const val EXTRA_ACTION = "action"
    }
}
