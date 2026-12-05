import { useRouter } from 'expo-router';
import { StyleSheet, View } from 'react-native';

import { Boton, estilosComunes, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { MapaPaciente } from '@/componentes/MapaPaciente';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { abrirEnlace, llamar } from '@/servicios/llamadas';
import { cuidador as colores } from '@/tema';
import type { PuntoRecorrido } from '@/tipos';
import { haceCuanto, horaAmigable, horaDe, inicioDelDia } from '@/utilidades/fechas';
import { urlComoLlegar, urlVerEnMapa } from '@/utilidades/geo';

export default conPaciente(function Mapa({ paciente, pacienteId }) {
  const router = useRouter();
  const ahora = useAhora();
  const { datos: recorrido } = useColeccion<PuntoRecorrido>(rutas.recorrido(pacienteId), {
    desde: { campo: 'ts', valor: inicioDelDia(ahora) },
    ordenarPor: 'ts',
  });
  const { ubicacion } = paciente;

  if (!ubicacion) {
    return (
      <PantallaCuidador>
        <Tarjeta>
          <Vacio
            icono="map-marker-question"
            texto={`Todavía no hay ubicación de ${paciente.nombre}. Vincula su celular y acepta el permiso de ubicación.`}
          />
          {!paciente.dispositivoUid && (
            <Boton
              texto="Vincular su celular"
              icono="cellphone-link"
              onPress={() => router.push('/cuidador/vincular-celular')}
            />
          )}
        </Tarjeta>
      </PantallaCuidador>
    );
  }

  return (
    <View style={estilos.contenedor}>
      <MapaPaciente nombre={paciente.nombre} ubicacion={ubicacion} recorrido={recorrido} />
      <View style={estilos.panel}>
        <Tarjeta>
          <TextoSuave>
            Última ubicación {haceCuanto(ubicacion.ts, ahora.getTime())} (
            {horaAmigable(horaDe(new Date(ubicacion.ts)))})
            {ubicacion.precision ? ` · precisión ±${Math.round(ubicacion.precision)} m` : ''}
          </TextoSuave>
          <View style={estilosComunes.filaBotones}>
            <Boton
              texto="Cómo llegar"
              icono="directions"
              compacto
              onPress={() => abrirEnlace(urlComoLlegar(ubicacion.lat, ubicacion.lng))}
            />
            <Boton
              texto="Abrir en Google Maps"
              icono="google-maps"
              variante="secundario"
              compacto
              onPress={() => abrirEnlace(urlVerEnMapa(ubicacion.lat, ubicacion.lng))}
            />
            {!!paciente.telefono && (
              <Boton
                texto="Llamar"
                icono="phone"
                variante="exito"
                compacto
                onPress={() => llamar(paciente.telefono!)}
              />
            )}
          </View>
        </Tarjeta>
      </View>
    </View>
  );
});

const estilos = StyleSheet.create({
  contenedor: { flex: 1, backgroundColor: colores.fondo },
  panel: { position: 'absolute', left: 12, right: 12, bottom: 12 },
});
