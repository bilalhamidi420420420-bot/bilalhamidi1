
package com.hbtrading.hbapp

import android.content.pm.PackageManager
import android.os.Bundle
import androidx.appcompat.app.AppCompatActivity
import kotlinx.android.synthetic.main.activity_main.*
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject

class MainActivity : AppCompatActivity() {
    private val client = OkHttpClient()
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        btnLogin.setOnClickListener { login() }
        btnAnalyze.setOnClickListener { analyze() }
    }

    private fun getAppSignatureHash(): String {
        try {
            val pm = packageManager
            val packageName = packageName
            val signatures = if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
                pm.getPackageInfo(packageName, PackageManager.GET_SIGNING_CERTIFICATES).signingInfo.apkContentsSigners
            } else {
                pm.getPackageInfo(packageName, PackageManager.GET_SIGNATURES).signatures
            }
            val sig = signatures[0].toByteArray()
            return android.util.Base64.encodeToString(java.security.MessageDigest.getInstance("SHA-256").digest(sig), android.util.Base64.NO_WRAP)
        } catch (e: Exception) {
            return ""
        }
    }

    private fun login() {
        val url = editApiUrl.text.toString().trim().removeSuffix("/") + "/auth/login"
        val json = JSONObject().put("email", editEmail.text.toString()).put("password", editPassword.text.toString()).toString()
        txtOutput.text = "Logging in..."
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val body = json.toRequestBody("application/json".toMediaTypeOrNull())
                val req = Request.Builder().url(url).post(body).build()
                val resp = client.newCall(req).execute()
                val txt = resp.body?.string() ?: "{}"
                runOnUiThread { txtOutput.text = txt }
            } catch (e: Exception) {
                runOnUiThread { txtOutput.text = "Error: " + e.message }
            }
        }
    }

    private fun analyze() {
        val base = editApiUrl.text.toString().trim().removeSuffix("/")
        val url = base + "/analyze?symbol=BTC-USDT-SWAP&timeframe=15m"
        txtOutput.text = "Analyzing..."
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val req = Request.Builder().url(url).addHeader("Authorization","Bearer "+editToken.text.toString().trim()).get().build()
                val resp = client.newCall(req).execute()
                val body = resp.body?.string() ?: "{}"
                runOnUiThread { txtOutput.text = body }
            } catch (e: Exception) {
                runOnUiThread { txtOutput.text = "Error: " + e.message }
            }
        }
    }
}
