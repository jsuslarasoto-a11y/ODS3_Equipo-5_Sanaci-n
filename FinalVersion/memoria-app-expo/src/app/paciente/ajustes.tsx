import { Alert, Platform, StyleSheet, Text } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { MODO_DEMO } from '@/config';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { avisoInmediato } from '@/servicios/notificaciones';
import type { EstadoRastreo } from '@/servicios/ubicacion';
import { paciente as colores } from '@/tema';

const TEXTO_RASTREO: Record<EstadoRastreo, string> = {
  'segundo-plano': 'La ubicación se comparte siempre, aunque la app esté cerrada.',
  'primer-plano':
    'La ubicación solo se comparte con la app abierta. Para compartirla siempre, instala la app compilada (no Expo Go) y permite la ubicación "Todo el tiempo".',
  'sin-permiso': 'No hay permiso de ubicación. Toca "Activar ubicación".',
  inactivo: 'La ubicación todavía no se ha activado.',
};

/**
 * Ajustes para el cuidador. Se abren manteniendo presionada la fecha 3 segundos,
 * para que la persona no llegue aquí por accidente.
 */
export default function Ajustes() {
  const { paciente, rastreo, activarRastreo, desvincular } = useSesionPaciente();

  const confirmarDesvincular = () => {
    const mensaje = 'Este celular dejará de compartir la ubicación y de recibir la agenda.';
    if (Platform.OS === 'web') {
      desvincular();
      return;
    }
    Alert.alert('¿Desvincular este celular?', mensaje, [
      { text: 'Cancelar', style: 'cancel' },
      { text: 'Desvincular', style: 'destructive', onPress: desvincular },
    ]);
  };

  return (
    <Pantalla titulo="Ajustes">
      <Tarjeta>
        <Text style={estilos.etiqueta}>Celular de</Text>
        <Text style={estilos.valor}>{paciente?.nombre ?? '—'}</Text>
        {MODO_DEMO && <Text style={estilos.nota}>Modo demostración</Text>}
      </Tarjeta>
      <Tarjeta>
        <Text style={estilos.etiqueta}>Ubicación</Text>
        <Text style={estilos.nota}>{TEXTO_RASTREO[rastreo]}</Text>
        {rastreo !== 'segundo-plano' && (
          <BotonAccion
            etiqueta="Activar ubicación"
            icono="crosshairs-gps"
            color={colores.familia}
            onPress={activarRastreo}
          />
        )}
      </Tarjeta>
      <BotonAccion
        etiqueta="Probar recordatorio"
        icono="bell-ring"
        color={colores.pastillas}
        contorno
        onPress={() => avisoInmediato('💊 Prueba de recordatorio', 'Así se verán los avisos de pastillas.')}
      />
      <BotonAccion
        etiqueta="Desvincular este celular"
        icono="link-variant-off"
        color={colores.sos}
        contorno
        onPress={confirmarDesvincular}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  etiqueta: { fontSize: 20, color: colores.textoSuave, fontWeight: '600' },
  valor: { fontSize: 30, fontWeight: '800', color: colores.texto },
  nota: { fontSize: 20, lineHeight: 28, color: colores.texto },
});
