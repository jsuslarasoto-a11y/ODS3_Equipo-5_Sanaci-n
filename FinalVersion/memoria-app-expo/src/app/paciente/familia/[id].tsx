import { useLocalSearchParams } from 'expo-router';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { llamar } from '@/servicios/llamadas';
import { callar, decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import type { Familiar } from '@/tipos';

function descripcion(familiar: Familiar): string {
  return [
    `Se llama ${familiar.nombre}.`,
    familiar.parentesco && `Es tu ${familiar.parentesco.toLowerCase()}.`,
    familiar.edad && `Tiene ${familiar.edad} años.`,
    familiar.notas,
  ]
    .filter(Boolean)
    .join(' ');
}

/** Ficha de un familiar: se abre al tocar su foto o al escanear su código QR, y se lee en voz alta. */
export default function FichaFamiliar() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { pacienteId } = useSesionPaciente();
  const { datos: familiar, cargando } = useDocumento<Familiar>(
    pacienteId && id ? `${rutas.familiares(pacienteId)}/${id}` : null,
  );

  const texto = familiar ? descripcion(familiar) : '';
  useEffect(() => {
    if (texto) decir(texto);
    return () => callar();
  }, [texto]);

  if (cargando) return <Pantalla>{null}</Pantalla>;

  if (!familiar) {
    return (
      <Pantalla titulo="No encontré a esta persona">
        <Tarjeta>
          <Text style={estilos.texto}>
            Este código no es de tu familia. Pide ayuda a alguien de confianza.
          </Text>
        </Tarjeta>
      </Pantalla>
    );
  }

  return (
    <Pantalla>
      <View style={estilos.foto}>
        <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={260} cuadrado />
      </View>
      <View style={estilos.centro}>
        <Text style={estilos.etiqueta}>Se llama</Text>
        <Text style={estilos.nombre}>{familiar.nombre}</Text>
        {!!familiar.parentesco && (
          <Text style={estilos.parentesco}>Es tu {familiar.parentesco.toLowerCase()}</Text>
        )}
        {!!familiar.edad && <Text style={estilos.edad}>Tiene {familiar.edad} años</Text>}
      </View>
      {!!familiar.notas && (
        <Tarjeta>
          <Text style={estilos.texto}>{familiar.notas}</Text>
        </Tarjeta>
      )}
      <BotonAccion
        etiqueta="Escuchar otra vez"
        icono="volume-high"
        color={colores.familia}
        contorno
        onPress={() => decir(texto)}
      />
      {!!familiar.telefono && (
        <BotonAccion
          etiqueta={`Llamar a ${familiar.nombre}`}
          icono="phone"
          color={colores.llamar}
          onPress={() => llamar(familiar.telefono!)}
        />
      )}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  foto: { alignItems: 'center' },
  centro: { alignItems: 'center', gap: 4 },
  etiqueta: { fontSize: 24, color: colores.textoSuave },
  nombre: { fontSize: 52, fontWeight: '900', color: colores.texto, textAlign: 'center' },
  parentesco: { fontSize: 32, fontWeight: '700', color: colores.familia, textAlign: 'center' },
  edad: { fontSize: 26, color: colores.texto },
  texto: { fontSize: 26, lineHeight: 36, color: colores.texto },
});
