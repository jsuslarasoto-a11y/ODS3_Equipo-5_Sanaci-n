import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Boton, Campo, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { agregarNota, rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Nota } from '@/tipos';
import { fechaLarga, horaAmigable, horaDe } from '@/utilidades/fechas';

/** Notas compartidas: cómo amaneció, qué comió, cambios de ánimo… Útiles para el médico. */
export default conPaciente(function Bitacora({ pacienteId, perfil, uid }) {
  const { datos: notas, cargando } = useColeccion<Nota>(rutas.bitacora(pacienteId), {
    ordenarPor: 'ts',
    descendente: true,
    limite: 50,
  });
  const [texto, setTexto] = useState('');
  const [guardando, setGuardando] = useState(false);

  const guardar = async () => {
    setGuardando(true);
    try {
      await agregarNota(pacienteId, texto, perfil?.nombre ?? 'Cuidador', uid);
      setTexto('');
    } finally {
      setGuardando(false);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta>
        <Campo
          etiqueta="Nueva nota"
          value={texto}
          onChangeText={setTexto}
          multiline
          placeholder="Hoy estuvo desorientada en la tarde, preguntó por su mamá…"
        />
        <Boton texto="Guardar nota" icono="note-plus" onPress={guardar} cargando={guardando} desactivado={!texto.trim()} />
      </Tarjeta>
      {!cargando && notas.length === 0 && <Vacio icono="notebook-outline" texto="Sin notas todavía." />}
      {notas.map((nota) => {
        const fecha = new Date(nota.ts);
        return (
          <Tarjeta key={nota.id}>
            <View style={estilos.encabezado}>
              <Text style={estilos.autor}>{nota.autor}</Text>
              <TextoSuave>
                {fechaLarga(fecha)} · {horaAmigable(horaDe(fecha))}
              </TextoSuave>
            </View>
            <Text style={estilos.texto}>{nota.texto}</Text>
          </Tarjeta>
        );
      })}
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  encabezado: { gap: 2 },
  autor: { fontSize: 15, fontWeight: '800', color: colores.texto },
  texto: { fontSize: 16, lineHeight: 22, color: colores.texto },
});
