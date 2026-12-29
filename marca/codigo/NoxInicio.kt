package tv.own.owntv.nox

import android.content.Context
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import org.koin.core.context.GlobalContext
import tv.own.owntv.core.settings.SettingsRepository

/** Ajustes de fábrica de NoxTv: una sola vez por instalación y sin pisar lo que ya esté elegido. */
object NoxInicio {
    private const val NARANJA = "#FC973A"

    fun aplicar(context: Context) {
        val marcas = context.getSharedPreferences("nox_inicio", Context.MODE_PRIVATE)
        if (marcas.getBoolean("color", false)) return
        CoroutineScope(Dispatchers.IO).launch {
            runCatching {
                val ajustes = GlobalContext.get().get<SettingsRepository>()
                if (ajustes.customAccent.first().isBlank()) ajustes.setCustomAccent(NARANJA)
                marcas.edit().putBoolean("color", true).apply()
            }.onFailure { android.util.Log.w("NoxInicio", "No se pudo poner el color de Nox", it) }
        }
    }
}
