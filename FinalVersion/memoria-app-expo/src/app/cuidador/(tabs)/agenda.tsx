import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';

import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores, ICONOS_EVENTO } from '@/tema';
import type { Evento } from '@/tipos';
import { aMinutos, diaISO, horaAmigable } from '@/utilidades/fechas';

export default conPaciente(function Agenda({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const { datos, cargando } = useColeccion<Evento>(rutas.agenda(pacienteId));
  const hoy = diaISO();

  const porHora = (a: Evento, b: Evento) => aMinutos(a.hora) - aMinutos(b.hora);
  const diarios = datos.filter((e) => e.repetir === 'diario').sort(porHora);
  // Las actividades de una sola vez que ya pasaron no se muestran.
  const especificos = datos
    .filter((e) => e.repetir === 'unaVez' && (e.fecha ?? '') >= hoy)
    .sort((a, b) => (a.fecha ?? '').localeCompare(b.fecha ?? '') || porHora(a, b));

  const fila = (evento: Evento, subtitulo: string) => (
    <Fila
      key={evento.id}
      izquierda={
        <MaterialCommunityIcons
          name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
          size={26}
          color={colores.primario}
        />
      }
      titulo={evento.titulo}
      subtitulo={subtitulo}
      onPress={puedeEditar ? () => router.push(`/cuidador/evento/${evento.id}`) : undefined}
    />
  );

  return (
    <PantallaCuidador>
      <TextoSuave>
        Lo que agregues aquí aparece en “Mi día” del celular de {paciente.nombre} y le suena un aviso
        a la hora indicada.
      </TextoSuave>
      {puedeEditar && (
        <Boton texto="Agregar actividad" icono="plus" onPress={() => router.push('/cuidador/evento/nuevo')} />
      )}
      <Tarjeta titulo="TODOS LOS DÍAS">
        {!cargando && diarios.length === 0 ? (
          <Vacio icono="calendar-refresh" texto="Sin rutina diaria todavía." />
        ) : (
          diarios.map((e) => fila(e, horaAmigable(e.hora)))
        )}
      </Tarjeta>
      <Tarjeta titulo="FECHAS ESPECÍFICAS">
        {!cargando && especificos.length === 0 ? (
          <Vacio icono="calendar-blank" texto="Sin citas ni visitas próximas." />
        ) : (
          especificos.map((e) =>
            fila(e, `${e.fecha === hoy ? 'Hoy' : e.fecha} · ${horaAmigable(e.hora)}`),
          )
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});
