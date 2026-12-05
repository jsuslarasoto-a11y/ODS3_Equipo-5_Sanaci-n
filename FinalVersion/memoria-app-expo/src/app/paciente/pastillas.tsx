import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { useEffect } from 'react';
import { Image, StyleSheet, Text, View } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { registrarToma, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { callar, decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, horaAmigable, horaDe, inicioDelDia, type Dosis } from '@/utilidades/fechas';

export default function MisPastillas() {
  const { pacienteId } = useSesionPaciente();
  const ahora = useAhora();
  const medicamentos = useColeccion<Medicamento>(pacienteId ? rutas.medicamentos(pacienteId) : null);
  const tomas = useColeccion<Toma>(pacienteId ? rutas.tomas(pacienteId) : null, {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const cargando = medicamentos.cargando || tomas.cargando;
  const dosis = dosisDelDia(medicamentos.datos, tomas.datos, ahora);
  const porTomar = dosis.filter((d) => d.estado === 'toca' || d.estado === 'olvidada');

  // Al entrar se dice en voz alta qué toca tomar ahora.
  useEffect(() => {
    if (cargando) return;
    decir(
      porTomar.length
        ? `Te toca tomar ${porTomar.map((d) => d.medicamento.nombre).join(' y ')}.`
        : 'No tienes pastillas pendientes ahora.',
    );
    return () => callar();
    // Solo una vez, cuando terminan de cargar los datos.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cargando]);

  const tomar = async (d: Dosis) => {
    if (!pacienteId) return;
    await registrarToma(pacienteId, d.medicamento.id, d.hora);
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    decir('Muy bien. Ya quedó anotado.');
  };

  return (
    <Pantalla titulo="Mis pastillas">
      {!cargando && porTomar.length === 0 && (
        <Tarjeta color={colores.exito}>
          <View style={estilos.fila}>
            <MaterialCommunityIcons name="check-circle" size={48} color={colores.exito} />
            <Text style={estilos.mensaje}>No tienes pastillas pendientes ahora.</Text>
          </View>
        </Tarjeta>
      )}
      {!cargando && dosis.length === 0 && (
        <Text style={estilos.nota}>Tu familia todavía no ha anotado medicinas.</Text>
      )}
      {dosis.map((d) => (
        <TarjetaDosis key={`${d.medicamento.id}-${d.hora}`} dosis={d} onTomar={() => tomar(d)} />
      ))}
    </Pantalla>
  );
}

function TarjetaDosis({ dosis, onTomar }: { dosis: Dosis; onTomar: () => void }) {
  const { medicamento, hora, estado, toma } = dosis;
  const resaltar = estado === 'toca' || estado === 'olvidada';
  return (
    <Tarjeta
      color={resaltar ? colores.pastillas : undefined}
      estilo={estado === 'tomada' || estado === 'pendiente' ? estilos.apagada : undefined}
    >
      <View style={estilos.fila}>
        {medicamento.foto ? (
          <Image source={{ uri: medicamento.foto }} style={estilos.foto} />
        ) : (
          <View style={[estilos.foto, estilos.sinFoto]}>
            <MaterialCommunityIcons name="pill" size={52} color={colores.pastillas} />
          </View>
        )}
        <View style={estilos.textos}>
          <Text style={estilos.nombre}>{medicamento.nombre}</Text>
          <Text style={estilos.detalle}>{medicamento.dosis}</Text>
          <Text style={estilos.detalle}>{horaAmigable(hora)}</Text>
        </View>
      </View>
      {!!medicamento.indicaciones && <Text style={estilos.detalle}>{medicamento.indicaciones}</Text>}

      {estado === 'tomada' && toma && (
        <View style={estilos.fila}>
          <MaterialCommunityIcons name="check-circle" size={34} color={colores.exito} />
          <Text style={[estilos.estado, { color: colores.exito }]}>
            Ya la tomaste ({horaAmigable(horaDe(new Date(toma.tomadaEn)))})
          </Text>
        </View>
      )}
      {estado === 'pendiente' && <Text style={estilos.estado}>Todavía no es hora</Text>}
      {estado === 'olvidada' && (
        <Text style={[estilos.estado, { color: colores.dia }]}>Ya pasó la hora</Text>
      )}
      {resaltar && (
        <BotonAccion
          etiqueta="Ya me la tomé"
          icono="check-bold"
          color={colores.exito}
          onPress={onTomar}
        />
      )}
    </Tarjeta>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  mensaje: { flex: 1, fontSize: 26, fontWeight: '700', color: colores.texto },
  nota: { fontSize: 22, color: colores.textoSuave, textAlign: 'center' },
  apagada: { opacity: 0.7 },
  foto: { width: 96, height: 96, borderRadius: 18 },
  sinFoto: { backgroundColor: '#F1EAF8', alignItems: 'center', justifyContent: 'center' },
  textos: { flex: 1, gap: 2 },
  nombre: { fontSize: 30, fontWeight: '800', color: colores.texto },
  detalle: { fontSize: 22, color: colores.textoSuave },
  estado: { fontSize: 24, fontWeight: '700', color: colores.textoSuave, flexShrink: 1 },
});
