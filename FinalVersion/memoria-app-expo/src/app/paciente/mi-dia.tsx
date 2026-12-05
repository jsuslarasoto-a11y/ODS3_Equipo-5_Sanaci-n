import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { callar, decir } from '@/servicios/voz';
import { ICONOS_EVENTO, paciente as colores } from '@/tema';
import type { Evento } from '@/tipos';
import { aMinutos, eventosDelDia, fechaLarga, horaAmigable } from '@/utilidades/fechas';

// Una actividad sigue contando como "lo que sigue" hasta 30 minutos después de su hora.
const MINUTOS_EN_CURSO = 30;

export default function MiDia() {
  const { pacienteId } = useSesionPaciente();
  const ahora = useAhora();
  const { datos, cargando } = useColeccion<Evento>(pacienteId ? rutas.agenda(pacienteId) : null);
  const eventos = eventosDelDia(datos, ahora);
  const minutosAhora = ahora.getHours() * 60 + ahora.getMinutes();
  const siguiente = eventos.find((e) => aMinutos(e.hora) + MINUTOS_EN_CURSO >= minutosAhora);

  useEffect(() => {
    if (cargando) return;
    decir(
      siguiente
        ? `Lo que sigue: ${siguiente.titulo}, a las ${horaAmigable(siguiente.hora)}.`
        : 'Ya terminaron las actividades de hoy.',
    );
    return () => callar();
    // Solo una vez, cuando terminan de cargar los datos.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cargando]);

  return (
    <Pantalla titulo="Mi día">
      <Text style={estilos.fecha}>{fechaLarga(ahora)}</Text>
      {!cargando && eventos.length === 0 && (
        <Tarjeta>
          <Text style={estilos.vacio}>Hoy no hay actividades anotadas.</Text>
        </Tarjeta>
      )}
      {eventos.map((evento) => {
        const esSiguiente = evento.id === siguiente?.id;
        const yaPaso = aMinutos(evento.hora) + MINUTOS_EN_CURSO < minutosAhora;
        return (
          <Tarjeta
            key={evento.id}
            color={esSiguiente ? colores.dia : undefined}
            estilo={yaPaso ? estilos.pasada : undefined}
          >
            {esSiguiente && <Text style={estilos.sigue}>LO QUE SIGUE</Text>}
            <View style={estilos.fila}>
              <MaterialCommunityIcons
                name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
                size={52}
                color={esSiguiente ? colores.dia : colores.textoSuave}
              />
              <View style={estilos.textos}>
                <Text style={estilos.hora}>{horaAmigable(evento.hora)}</Text>
                <Text style={estilos.titulo}>{evento.titulo}</Text>
                {!!evento.notas && <Text style={estilos.notas}>{evento.notas}</Text>}
              </View>
              {yaPaso && <MaterialCommunityIcons name="check" size={36} color={colores.exito} />}
            </View>
          </Tarjeta>
        );
      })}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  fecha: { fontSize: 26, fontWeight: '700', color: colores.textoSuave, marginTop: -8 },
  vacio: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
  pasada: { opacity: 0.55 },
  sigue: { fontSize: 18, fontWeight: '900', color: colores.dia, letterSpacing: 1 },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 16 },
  textos: { flex: 1 },
  hora: { fontSize: 22, fontWeight: '700', color: colores.textoSuave },
  titulo: { fontSize: 30, fontWeight: '800', color: colores.texto },
  notas: { fontSize: 20, color: colores.textoSuave },
});
