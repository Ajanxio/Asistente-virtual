package cl.luna

import android.app.*
import android.content.*
import android.graphics.BitmapFactory
import android.media.AudioManager
import android.net.Uri
import android.os.*
import android.speech.RecognizerIntent
import android.speech.tts.*
import android.view.KeyEvent
import android.widget.*
import org.json.*
import java.net.*
import java.text.Normalizer
import java.util.*

class MainActivity : Activity() {
    private val prefs by lazy { getSharedPreferences("luna", 0) }
    private lateinit var chat: TextView
    private lateinit var scroll: ScrollView
    private lateinit var cara: ImageView
    private lateinit var alPc: Switch
    private lateinit var foto: ImageView
    private lateinit var voz: TextToSpeech
    private val hilo = Handler(Looper.getMainLooper())
    private var hablando = false

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        val raiz = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(32, 32, 32, 32) }
        cara = ImageView(this)
        raiz.addView(cara, LinearLayout.LayoutParams(-1, 420))
        foto = ImageView(this).apply { visibility = android.view.View.GONE; adjustViewBounds = true; setOnClickListener { visibility = android.view.View.GONE } }
        raiz.addView(foto, LinearLayout.LayoutParams(-1, 600))
        alPc = Switch(this).apply { text = "Mandar órdenes al PC" }
        raiz.addView(alPc)
        chat = TextView(this).apply { textSize = 16f; text = prefs.getString("chat", "") }
        scroll = ScrollView(this).apply { addView(chat) }
        raiz.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val entrada = EditText(this).apply { hint = "Escríbele a Luna" }
        raiz.addView(entrada)
        fun boton(t: String, f: () -> Unit) = raiz.addView(Button(this).apply { text = t; setOnClickListener { f() } })
        boton("Enviar") { orden(entrada.text.toString()); entrada.setText("") }
        boton("🎤 Hablar") { escuchar() }
        boton("⚙ Ajustes") { ajustes() }
        setContentView(raiz)
        voz = TextToSpeech(this) { voz.language = Locale("es", "CL") }
        voz.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(id: String?) { hablando = true; hilo.post { boca(false) } }
            override fun onDone(id: String?) { hablando = false }
            @Deprecated("") override fun onError(id: String?) { hablando = false }
        })
        imagen("cerrada")
    }

    private fun imagen(cual: String) {
        val uri = prefs.getString(cual, null) ?: prefs.getString("cerrada", null) ?: return
        try {
            contentResolver.openInputStream(Uri.parse(uri))?.use {
                cara.setImageBitmap(BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = 2 }))
            }
        } catch (e: Exception) { }
    }

    private fun boca(abierta: Boolean) {
        imagen(if (abierta && hablando) "abierta" else "cerrada")
        if (hablando) hilo.postDelayed({ boca(!abierta) }, 180)
    }

    private fun escuchar() {
        voz.stop(); hablando = false
        val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "es-CL")
        try { startActivityForResult(i, 1) } catch (e: ActivityNotFoundException) { decir("Instala la app de Google para usar la voz") }
    }

    override fun onActivityResult(req: Int, res: Int, data: Intent?) {
        if (res != RESULT_OK) return
        if (req == 1) orden(data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull() ?: return)
        else {
            val uri = data?.data ?: return
            contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION)
            prefs.edit().putString(if (req == 2) "cerrada" else "abierta", uri.toString()).apply()
            imagen("cerrada")
        }
    }

    private fun anotar(linea: String) {
        chat.append(linea + "\n\n")
        prefs.edit().putString("chat", chat.text.toString().takeLast(6000)).apply()
        scroll.post { scroll.fullScroll(ScrollView.FOCUS_DOWN) }
    }

    private fun decir(t: String) {
        val r = if (prefs.getBoolean("neko", false)) "$t nya" else t
        anotar("Luna: $r")
        voz.setPitch(if (prefs.getBoolean("hombre", false)) 0.7f else 1.15f)
        voz.speak(r, TextToSpeech.QUEUE_FLUSH, null, "luna")
    }

    private fun limpio(s: String) = Normalizer.normalize(s.lowercase(), Normalizer.Form.NFD).replace(Regex("\\p{Mn}"), "").trim()

    private fun red(f: () -> String) = Thread {
        val r = try { f() } catch (e: Exception) { "No pude conectarme (${e.javaClass.simpleName}). Revisa la red" }
        hilo.post { decir(r) }
    }.start()

    private fun pedir(url: String, cuerpo: JSONObject? = null, clave: String? = null): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 8000; c.readTimeout = 300000
        clave?.let { c.setRequestProperty("x-goog-api-key", it) }
        if (cuerpo != null) {
            c.doOutput = true
            c.setRequestProperty("Content-Type", "application/json")
            c.outputStream.use { it.write(cuerpo.toString().toByteArray()) }
        }
        return JSONObject(c.inputStream.bufferedReader().use { it.readText() })
    }

    private fun web(url: String) = startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))

    private fun orden(frase: String) {
        if (frase.isBlank()) return
        anotar("Tú: $frase")
        var f = limpio(frase).replace(Regex("^(oye )?luna[ ,]*"), "")
        if (f == "/dieta") { pedirDieta(); return }
        if (Regex("^/(ejercicio|imagen)( |$)").containsMatchIn(f)) {
            if (' ' !in f) decir("Escribe los datos después del comando, por ejemplo: /imagen en la playa. Para ejercicio: objetivo, nivel, días, casa o gimnasio y lesiones")
            else { anotar("Luna: Trabajando en eso, puede tardar"); alPc(frase.trim()) }
            return
        }
        val remoto = Regex("^(en (el|mi) )?(pc|computador)[ ,:]+")
        if (alPc.isChecked || remoto.containsMatchIn(f)) { alPc(frase.replace(Regex("(?i)^(oye )?(luna[ ,]*)?(en (el|mi) )?(pc|computador)[ ,:]+"), "")); return }
        f = f.trim('.', '?', '!', ' ')
        val audio = getSystemService(AUDIO_SERVICE) as AudioManager
        fun media(k: Int) { for (a in listOf(KeyEvent.ACTION_DOWN, KeyEvent.ACTION_UP)) audio.dispatchMediaKeyEvent(KeyEvent(a, k)) }
        fun volumen(d: Int) = audio.adjustStreamVolume(AudioManager.STREAM_MUSIC, d, AudioManager.FLAG_SHOW_UI)
        val yt = Regex("^(pon|reproduce|busca en youtube) (.+)").find(f)
        val busca = Regex("^(busca|buscame) (.+)").find(f)
        val abre = Regex("^abre (.+)").find(f)
        when {
            f == "/borrar" -> { chat.text = ""; prefs.edit().remove("chat").apply() }
            "modo neko" in f -> { val si = !Regex("desactiv|quita|apaga").containsMatchIn(f); prefs.edit().putBoolean("neko", si).apply(); decir(if (si) "Modo neko activado" else "Modo neko desactivado") }
            "voz de hombre" in f || "voz de mujer" in f -> { prefs.edit().putBoolean("hombre", "hombre" in f).apply(); decir("Listo, cambié mi voz") }
            "que hora" in f -> decir("Son las " + java.text.SimpleDateFormat("HH:mm", Locale.US).format(Date()))
            Regex("^(como esta el |dime el )?(clima|temperatura)").containsMatchIn(f) -> red { clima() }
            f.startsWith("sube") -> volumen(AudioManager.ADJUST_RAISE)
            f.startsWith("baja") -> volumen(AudioManager.ADJUST_LOWER)
            Regex("^(pausa|continua|reanuda)").containsMatchIn(f) -> media(KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE)
            f.startsWith("siguiente") -> media(KeyEvent.KEYCODE_MEDIA_NEXT)
            yt != null -> web("https://www.youtube.com/results?search_query=" + Uri.encode(yt.groupValues[2]))
            busca != null -> web("https://www.google.com/search?q=" + Uri.encode(busca.groupValues[2]))
            abre != null -> abrirApp(abre.groupValues[1])
            else -> gemini(frase)
        }
    }

    private fun abrirApp(nombre: String) {
        val pm = packageManager
        val apps = pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0)
        val app = apps.firstOrNull { limpio(it.loadLabel(pm).toString()) == nombre }
            ?: apps.firstOrNull { nombre in limpio(it.loadLabel(pm).toString()) }
        val i = app?.let { pm.getLaunchIntentForPackage(it.activityInfo.packageName) }
        if (i == null) decir("No encontré la aplicación $nombre") else { decir("Abriendo $nombre"); startActivity(i) }
    }

    private fun clima(): String {
        val d = pedir("https://api.open-meteo.com/v1/forecast?latitude=-32.88&longitude=-71.25&current=temperature_2m&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1")
        val h = d.getJSONObject("daily")
        return "En Quillota hay ${d.getJSONObject("current").getInt("temperature_2m")} grados, máxima ${h.getJSONArray("temperature_2m_max").getInt(0)} y mínima ${h.getJSONArray("temperature_2m_min").getInt(0)}"
    }

    private fun gemini(frase: String) {
        val clave = prefs.getString("clave", "")!!
        if (clave.isEmpty()) { decir("Pon tu clave de Gemini en Ajustes"); return }
        val previo = chat.text.toString().takeLast(3000)
        red {
            fun parte(t: String) = JSONObject().put("parts", JSONArray().put(JSONObject().put("text", t)))
            val cuerpo = JSONObject()
                .put("system_instruction", parte("Eres Luna, asistente de voz. Responde en español, breve y sin símbolos. Si no sabes algo, dilo."))
                .put("contents", JSONArray().put(parte("Conversación reciente:\n$previo\nResponde al último mensaje: $frase")))
            val r = pedir("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent", cuerpo, clave)
            r.getJSONArray("candidates").getJSONObject(0).getJSONObject("content").getJSONArray("parts").getJSONObject(0).getString("text").replace("*", "")
        }
    }

    private fun buscarPc(): String {
        val fija = prefs.getString("ipfija", "")!!
        if (fija.isNotEmpty()) return fija
        DatagramSocket().use { s ->
            s.broadcast = true; s.soTimeout = 3000
            val m = "LUNA?".toByteArray()
            s.send(DatagramPacket(m, m.size, InetAddress.getByName("255.255.255.255"), 8766))
            val p = DatagramPacket(ByteArray(64), 64)
            s.receive(p)
            return p.address.hostAddress!!
        }
    }

    private fun vincular(codigo: String) = red {
        val ip = buscarPc()
        val r = pedir("http://$ip:8765/vincular", JSONObject().put("codigo", codigo))
        prefs.edit().putString("ip", ip).putString("token", r.getString("token")).apply()
        val clave = r.optString("clave")
        if (clave.isNotEmpty()) prefs.edit().putString("clave", clave).apply()
        "Quedé vinculada con tu PC"
    }

    private fun alPc(frase: String) {
        val token = prefs.getString("token", null)
        if (token == null) { decir("Primero vincúlame con tu PC en Ajustes"); return }
        red {
            val cuerpo = JSONObject().put("token", token).put("frase", frase)
            fun enviar(ip: String): String {
                val r = pedir("http://$ip:8765/orden", cuerpo)
                if (r.has("imagen")) {
                    val b = android.util.Base64.decode(r.getString("imagen"), android.util.Base64.DEFAULT)
                    hilo.post { foto.setImageBitmap(BitmapFactory.decodeByteArray(b, 0, b.size)); foto.visibility = android.view.View.VISIBLE }
                }
                return r.getString("respuesta")
            }
            try { enviar(prefs.getString("ip", "")!!) }
            catch (e: ConnectException) { val ip = buscarPc(); prefs.edit().putString("ip", ip).apply(); enviar(ip) }
        }
    }

    private fun pedirDieta() {
        val caja = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(48, 24, 48, 0) }
        val campos = listOf("Edad" to 2, "Sexo para el cálculo (hombre o mujer)" to 1, "Peso en kilos" to 8194,
            "Estatura en centímetros" to 2, "Alergias o cosas que no comes" to 1)
            .map { (t, tipo) -> EditText(this).apply { hint = t; inputType = tipo; caja.addView(this) } }
        AlertDialog.Builder(this).setTitle("Dieta").setView(caja).setPositiveButton("Crear") { _, _ ->
            anotar("Luna: Preparando tu rutina, puede tardar un par de minutos")
            alPc("/dieta " + campos.joinToString(";") { it.text.toString().replace(";", ",").trim() })
        }.show()
    }

    private fun ajustes() {
        val caja = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(48, 24, 48, 0) }
        val clave = EditText(this).apply { hint = "Clave de Gemini"; setText(prefs.getString("clave", "")); inputType = 129 }
        val codigo = EditText(this).apply { hint = "Código del PC (6 números)"; inputType = 2 }
        val ip = EditText(this).apply { hint = "IP del PC (opcional)"; setText(prefs.getString("ipfija", "")); inputType = 524289 }
        caja.addView(clave); caja.addView(ip); caja.addView(codigo)
        for ((n, t) in listOf(2 to "Imagen boca cerrada", 3 to "Imagen boca abierta"))
            caja.addView(Button(this).apply { text = t; setOnClickListener {
                startActivityForResult(Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*"), n)
            } })
        AlertDialog.Builder(this).setTitle("Ajustes").setView(caja).setPositiveButton("Guardar") { _, _ ->
            prefs.edit().putString("clave", clave.text.toString().trim()).putString("ipfija", ip.text.toString().trim()).apply()
            if (ip.text.isNotBlank()) prefs.edit().putString("ip", ip.text.toString().trim()).apply()
            if (codigo.text.length == 6) vincular(codigo.text.toString())
        }.show()
    }

    override fun onDestroy() { voz.shutdown(); super.onDestroy() }
}
