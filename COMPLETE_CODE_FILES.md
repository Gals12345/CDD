# Complete Code Files for Treatment System

## File 1: ModelUpdateService.kt

Copy this entire content into: `app/src/main/java/com/crophealth/detector/network/ModelUpdateService.kt`

```kotlin
package com.crophealth.detector.network

import android.content.Context
import android.util.Log
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.*
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

class ModelUpdateService(private val context: Context) {
    
    private val client = OkHttpClient()
    
    private fun getBaseUrl(): String {
        val prefs = context.getSharedPreferences("app_settings", Context.MODE_PRIVATE)
        val savedIp = prefs.getString("admin_panel_ip", "192.168.1.100")
        val savedPort = prefs.getString("admin_panel_port", "5000")
        return "http://$savedIp:$savedPort/api/android"
    }
    
    companion object {
        private const val TAG = "ModelUpdateService"
        private const val PREFS_NAME = "model_updates"
        private const val KEY_CURRENT_VERSION = "current_version"
    }
    
    data class ModelUpdate(
        val hasUpdate: Boolean,
        val version: String?,
        val modelSizeMb: Float?,
        val accuracy: Float?,
        val numClasses: Int?,
        val classNames: List<String>?,
        val downloadUrl: String?,
        val labelsUrl: String?,
        val treatmentsUrl: String?
    )
    
    suspend fun checkForUpdates(): ModelUpdate = withContext(Dispatchers.IO) {
        try {
            val client = OkHttpClient.Builder()
                .connectTimeout(10, java.util.concurrent.TimeUnit.SECONDS)
                .readTimeout(10, java.util.concurrent.TimeUnit.SECONDS)
                .build()
                
            val request = Request.Builder()
                .url("${getBaseUrl()}/check-updates")
                .build()
            
            val response = client.newCall(request).execute()
            val responseBody = response.body?.string()
            
            if (response.isSuccessful && responseBody != null) {
                val json = JSONObject(responseBody)
                
                val classNames = mutableListOf<String>()
                if (json.has("class_names")) {
                    val classNamesArray = json.getJSONArray("class_names")
                    for (i in 0 until classNamesArray.length()) {
                        classNames.add(classNamesArray.getString(i))
                    }
                }
                
                ModelUpdate(
                    hasUpdate = json.getBoolean("has_update"),
                    version = if (json.has("version")) json.getString("version") else null,
                    modelSizeMb = if (json.has("model_size_mb")) json.getDouble("model_size_mb").toFloat() else null,
                    accuracy = if (json.has("accuracy")) json.getDouble("accuracy").toFloat() else null,
                    numClasses = if (json.has("num_classes")) json.getInt("num_classes") else null,
                    classNames = if (classNames.isNotEmpty()) classNames else null,
                    downloadUrl = if (json.has("download_url")) json.getString("download_url") else null,
                    labelsUrl = if (json.has("labels_url")) json.getString("labels_url") else null,
                    treatmentsUrl = if (json.has("treatments_url")) json.getString("treatments_url") else null
                )
            } else {
                Log.e(TAG, "Failed to check for updates: ${response.code}")
                throw IOException("Server returned error: ${response.code}")
            }
        } catch (e: java.net.ConnectException) {
            Log.e(TAG, "Connection failed", e)
            throw IOException("Cannot connect to admin panel. Check IP address.")
        } catch (e: java.net.SocketTimeoutException) {
            Log.e(TAG, "Connection timeout", e)
            throw IOException("Connection timeout.")
        } catch (e: java.net.UnknownHostException) {
            Log.e(TAG, "Unknown host", e)
            throw IOException("Invalid IP address.")
        } catch (e: IOException) {
            Log.e(TAG, "Network error", e)
            throw e
        } catch (e: Exception) {
            Log.e(TAG, "Unexpected error", e)
            throw IOException("Unexpected error: ${e.message}")
        }
    }
    
    suspend fun downloadModel(downloadUrl: String): Boolean = withContext(Dispatchers.IO) {
        try {
            val fullUrl = if (downloadUrl.startsWith("http")) {
                downloadUrl
            } else {
                val prefs = context.getSharedPreferences("app_settings", Context.MODE_PRIVATE)
                val savedIp = prefs.getString("admin_panel_ip", "192.168.1.100")
                val savedPort = prefs.getString("admin_panel_port", "5000")
                "http://$savedIp:$savedPort$downloadUrl"
            }
            
            val request = Request.Builder().url(fullUrl).build()
            val response = client.newCall(request).execute()
            
            if (response.isSuccessful) {
                val assetsDir = File(context.filesDir, "assets")
                if (!assetsDir.exists()) assetsDir.mkdirs()
                
                val modelFile = File(assetsDir, "crop_disease_model.tflite")
                response.body?.byteStream()?.use { input ->
                    FileOutputStream(modelFile).use { output ->
                        input.copyTo(output)
                    }
                }
                Log.d(TAG, "Model downloaded successfully")
                true
            } else {
                Log.e(TAG, "Failed to download model: ${response.code}")
                false
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error downloading model", e)
            false
        }
    }
    
    suspend fun downloadLabels(labelsUrl: String): Boolean = withContext(Dispatchers.IO) {
        try {
            val fullUrl = if (labelsUrl.startsWith("http")) {
                labelsUrl
            } else {
                val prefs = context.getSharedPreferences("app_settings", Context.MODE_PRIVATE)
                val savedIp = prefs.getString("admin_panel_ip", "192.168.1.100")
                val savedPort = prefs.getString("admin_panel_port", "5000")
                "http://$savedIp:$savedPort$labelsUrl"
            }
            
            val request = Request.Builder().url(fullUrl).build()
            val response = client.newCall(request).execute()
            
            if (response.isSuccessful) {
                val assetsDir = File(context.filesDir, "assets")
                if (!assetsDir.exists()) assetsDir.mkdirs()
                
                val labelsFile = File(assetsDir, "labels.txt")
                response.body?.string()?.let { labelsFile.writeText(it) }
                Log.d(TAG, "Labels downloaded successfully")
                true
            } else {
                Log.e(TAG, "Failed to download labels: ${response.code}")
                false
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error downloading labels", e)
            false
        }
    }
    
    suspend fun downloadTreatments(treatmentsUrl: String): Boolean = withContext(Dispatchers.IO) {
        try {
            val fullUrl = if (treatmentsUrl.startsWith("http")) {
                treatmentsUrl
            } else {
                val prefs = context.getSharedPreferences("app_settings", Context.MODE_PRIVATE)
                val savedIp = prefs.getString("admin_panel_ip", "192.168.1.100")
                val savedPort = prefs.getString("admin_panel_port", "5000")
                "http://$savedIp:$savedPort$treatmentsUrl"
            }
            
            Log.d(TAG, "Downloading treatments from: $fullUrl")
            val request = Request.Builder().url(fullUrl).build()
            val response = client.newCall(request).execute()
            
            if (response.isSuccessful) {
                val assetsDir = File(context.filesDir, "assets")
                if (!assetsDir.exists()) assetsDir.mkdirs()
                
                val treatmentsFile = File(assetsDir, "treatments.json")
                response.body?.string()?.let { 
                    treatmentsFile.writeText(it)
                    Log.d(TAG, "Treatments downloaded: ${treatmentsFile.length()} bytes")
                }
                true
            } else {
                Log.e(TAG, "Failed to download treatments: ${response.code}")
                false
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error downloading treatments", e)
            false
        }
    }
    
    fun getCurrentVersion(): String? {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        return prefs.getString(KEY_CURRENT_VERSION, null)
    }
    
    fun setCurrentVersion(version: String) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit().putString(KEY_CURRENT_VERSION, version).apply()
    }
    
    fun hasLocalModel(): Boolean {
        val assetsDir = File(context.filesDir, "assets")
        val modelFile = File(assetsDir, "crop_disease_model.tflite")
        return modelFile.exists()
    }
    
    fun hasLocalTreatments(): Boolean {
        val assetsDir = File(context.filesDir, "assets")
        val treatmentsFile = File(assetsDir, "treatments.json")
        return treatmentsFile.exists()
    }
    
    fun getTreatmentsCount(): Int {
        try {
            val assetsDir = File(context.filesDir, "assets")
            val treatmentsFile = File(assetsDir, "treatments.json")
            
            if (treatmentsFile.exists()) {
                val json = JSONObject(treatmentsFile.readText())
                if (json.has("treatments")) {
                    return json.getJSONArray("treatments").length()
                }
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error reading treatments count", e)
        }
        return 0
    }
}
```

---

## Instructions:

1. Open the file: `app/src/main/java/com/crophealth/detector/network/ModelUpdateService.kt`
2. Delete all content
3. Copy and paste the code above
4. Save the file
5. Run: `.\gradlew.bat assembleDebug`

The APK will be built with dynamic treatment downloading functionality!
