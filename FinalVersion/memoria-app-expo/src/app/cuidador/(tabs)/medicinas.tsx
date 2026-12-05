import { useRouter } from 'expo-router';
import { Image, StyleSheet, View } from 'react-native';

import { EtiquetaDosis } from '@/componentes/cuidador/EstadoDosis';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { MINUTOS_TOLERANCIA_PASTILLA } from '@/config';
import { registrarToma, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, horaAmigable, horaDe, inicioDelDia } from '@/utilidades/fechas';

export default conPaciente(function Medicinas({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const ahora = useAhora();
  const { datos: medicamentos, cargando } = useColeccion<Medicamento>(rutas.medicamentos(pacienteId), {
    ordenarPor: 'nombre',
  });
  const { datos: tomas } = useColeccion<Toma>(rutas.tomas(pacienteId), {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const dosis = dosisDelDia(medicamentos, tomas, ahora);

  return (
    <PantallaCuidador>
      <Tarjeta titulo="HOY">
        {dosis.length === 0 ? (
          <Vacio icono="pill" texto="No hay tomas programadas para hoy." />
        ) : (
          dosis.map((d) => (
            <View key={`${d.medicamento.id}-${d.hora}`}>
              <Fila
                titulo={`${horaAmigable(d.hora)} · ${d.medicamento.nombre}`}
                subtitulo={
                  d.toma
                    ? `Confirmada a las ${horaAmigable(horaDe(new Date(d.toma.tomadaEn)))}`
                    : d.medicamento.dosis
                }
                derecha={<EtiquetaDosis estado={d.estado} />}
              />
              {/* Por si el cuidador se la dio en persona y el paciente no la confirmó. */}
              {d.estado !== 'tomada' && d.estado !== 'pendiente' && (
                <Boton
                  texto="Marcar como tomada"
                  icono="check"
                  variante="secundario"
                  compacto
                  onPress={() => registrarToma(pacienteId, d.medicamento.id, d.hora)}
                />
              )}
            </View>
          ))
        )}
      </Tarjeta>

      {puedeEditar && (
        <Boton
          texto="Agregar medicamento"
          icono="plus"
          onPress={() => router.push('/cuidador/medicamento/nuevo')}
        />
      )}
      <Tarjeta titulo="MEDICAMENTOS">
        {!cargando && medicamentos.length === 0 ? (
          <Vacio
            icono="pill-off"
            texto={`Agrega las medicinas de ${paciente.nombre} y su celular le recordará tomarlas.`}
          />
        ) : (
          medicamentos.map((m) => (
            <Fila
              key={m.id}
              izquierda={
                m.foto ? <Image source={{ uri: m.foto }} style={estilos.foto} /> : undefined
              }
              titulo={m.activo ? m.nombre : `${m.nombre} (pausado)`}
              subtitulo={`${m.dosis} · ${m.horarios.map(horaAmigable).join(', ')}`}
              onPress={puedeEditar ? () => router.push(`/cuidador/medicamento/${m.id}`) : undefined}
            />
          ))
        )}
      </Tarjeta>
      <TextoSuave>
        Si una toma no se confirma en {MINUTOS_TOLERANCIA_PASTILLA} minutos, aparece como “No
        confirmada” en rojo.
      </TextoSuave>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  foto: { width: 44, height: 44, borderRadius: 8, backgroundColor: colores.fondo },
});
