import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import { StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BannerDemo } from '@/componentes/BannerDemo';
import { EtiquetaDosis } from '@/componentes/cuidador/EstadoDosis';
import {
  Boton,
  estilosComunes,
  Fila,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
  Vacio,
} from '@/componentes/cuidador/ui';
import { marcarAlertaAtendida, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { abrirEnlace, abrirWhatsApp, llamar } from '@/servicios/llamadas';
import { cuidador as colores, ICONOS_EVENTO } from '@/tema';
import type { Alerta, Evento, Medicamento, Toma } from '@/tipos';
import {
  aMinutos,
  dosisDelDia,
  eventosDelDia,
  haceCuanto,
  horaAmigable,
  inicioDelDia,
} from '@/utilidades/fechas';
import { urlComoLlegar } from '@/utilidades/geo';

// Si la última ubicación tiene más de esto, se avisa que puede estar desactualizada.
const MINUTOS_UBICACION_VIEJA = 30;

export default conPaciente(function InicioCuidador({ paciente, pacienteId, perfil, uid, puedeEditar }) {
  const router = useRouter();
  const ahora = useAhora();

  const { datos: alertas } = useColeccion<Alerta>(rutas.alertas(pacienteId), {
    ordenarPor: 'ts',
    descendente: true,
    limite: 10,
  });
  const { datos: medicamentos } = useColeccion<Medicamento>(rutas.medicamentos(pacienteId));
  const { datos: tomas } = useColeccion<Toma>(rutas.tomas(pacienteId), {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const { datos: eventos } = useColeccion<Evento>(rutas.agenda(pacienteId));

  const activas = alertas.filter((a) => !a.atendida);
  const dosis = dosisDelDia(medicamentos, tomas, ahora);
  const minutosAhora = ahora.getHours() * 60 + ahora.getMinutes();
  const proximos = eventosDelDia(eventos, ahora)
    .filter((e) => aMinutos(e.hora) >= minutosAhora - 30)
    .slice(0, 3);

  const { ubicacion, bateria } = paciente;
  const ubicacionVieja =
    !!ubicacion && ahora.getTime() - ubicacion.ts > MINUTOS_UBICACION_VIEJA * 60000;

  return (
    <PantallaCuidador>
      <BannerDemo />

      {activas.map((alerta) => (
        <Tarjeta key={alerta.id} fondo={colores.peligroSuave}>
          <View style={estilos.filaAlerta}>
            <MaterialCommunityIcons name="alarm-light" size={32} color={colores.peligro} />
            <View style={estilos.flex}>
              <Text style={estilos.tituloAlerta}>{paciente.nombre} pidió ayuda</Text>
              <TextoSuave>{haceCuanto(alerta.ts, ahora.getTime())}</TextoSuave>
            </View>
          </View>
          <View style={estilosComunes.filaBotones}>
            <Boton texto="Ver en mapa" icono="map-marker" compacto onPress={() => router.push('/cuidador/mapa')} />
            {!!paciente.telefono && (
              <Boton texto="Llamar" icono="phone" variante="exito" compacto onPress={() => llamar(paciente.telefono!)} />
            )}
            <Boton
              texto="Ya está atendida"
              icono="check"
              variante="secundario"
              compacto
              onPress={() => marcarAlertaAtendida(pacienteId, alerta.id, perfil?.nombre ?? uid)}
            />
          </View>
        </Tarjeta>
      ))}

      <Tarjeta>
        <View style={estilos.filaEstado}>
          <Avatar nombre={paciente.nombre} foto={paciente.foto} tamano={64} />
          <View style={estilos.flex}>
            <Text style={estilosComunes.titulo}>{paciente.nombre}</Text>
            <TextoSuave>
              {ubicacion
                ? `Ubicación ${haceCuanto(ubicacion.ts, ahora.getTime())}`
                : 'Sin ubicación todavía'}
            </TextoSuave>
            {bateria != null && (
              <View style={estilos.bateria}>
                <MaterialCommunityIcons
                  name={bateria < 0.2 ? 'battery-alert' : 'battery-medium'}
                  size={18}
                  color={bateria < 0.2 ? colores.peligro : colores.exito}
                />
                <Text style={[estilos.textoBateria, bateria < 0.2 && { color: colores.peligro }]}>
                  Batería {Math.round(bateria * 100)}%
                </Text>
              </View>
            )}
          </View>
        </View>
        {!paciente.dispositivoUid && (
          <Fila
            izquierda={<MaterialCommunityIcons name="cellphone-link" size={24} color={colores.aviso} />}
            titulo="Su celular no está vinculado"
            subtitulo="Vincúlalo para ver su ubicación y enviarle recordatorios."
            onPress={() => router.push('/cuidador/vincular-celular')}
          />
        )}
        {ubicacionVieja && (
          <TextoSuave>
            ⚠️ La ubicación no se actualiza desde hace rato: puede que su celular esté apagado o sin
            internet.
          </TextoSuave>
        )}
        <View style={estilosComunes.filaBotones}>
          {!!paciente.telefono && (
            <>
              <Boton texto="Llamar" icono="phone" variante="exito" compacto onPress={() => llamar(paciente.telefono!)} />
              <Boton
                texto="WhatsApp"
                icono="whatsapp"
                variante="secundario"
                compacto
                onPress={() => abrirWhatsApp(paciente.telefono!)}
              />
            </>
          )}
          {ubicacion && (
            <Boton
              texto="Cómo llegar"
              icono="directions"
              variante="secundario"
              compacto
              onPress={() => abrirEnlace(urlComoLlegar(ubicacion.lat, ubicacion.lng))}
            />
          )}
        </View>
      </Tarjeta>

      <Tarjeta titulo="MEDICINAS DE HOY">
        {dosis.length === 0 ? (
          <Vacio icono="pill" texto="No hay medicinas registradas." />
        ) : (
          dosis.map((d) => (
            <Fila
              key={`${d.medicamento.id}-${d.hora}`}
              titulo={d.medicamento.nombre}
              subtitulo={`${horaAmigable(d.hora)} · ${d.medicamento.dosis}`}
              derecha={<EtiquetaDosis estado={d.estado} />}
            />
          ))
        )}
        {puedeEditar && (
          <Boton
            texto="Administrar medicinas"
            variante="secundario"
            compacto
            onPress={() => router.push('/cuidador/medicinas')}
          />
        )}
      </Tarjeta>

      <Tarjeta titulo="LO QUE SIGUE HOY">
        {proximos.length === 0 ? (
          <Vacio icono="calendar-check" texto="No quedan actividades para hoy." />
        ) : (
          proximos.map((evento) => (
            <Fila
              key={evento.id}
              izquierda={
                <MaterialCommunityIcons
                  name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
                  size={24}
                  color={colores.primario}
                />
              }
              titulo={evento.titulo}
              subtitulo={horaAmigable(evento.hora)}
            />
          ))
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  flex: { flex: 1 },
  filaAlerta: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  tituloAlerta: { fontSize: 18, fontWeight: '800', color: colores.peligro },
  filaEstado: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  bateria: { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 2 },
  textoBateria: { fontSize: 14, fontWeight: '600', color: colores.textoSuave },
});
