import { useRouter } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { paciente as colores } from '@/tema';
import type { Familiar } from '@/tipos';

export default function MiFamilia() {
  const router = useRouter();
  const { pacienteId } = useSesionPaciente();
  const { datos: familiares, cargando } = useColeccion<Familiar>(
    pacienteId ? rutas.familiares(pacienteId) : null,
    { ordenarPor: 'nombre' },
  );

  return (
    <Pantalla titulo="Mi familia">
      <BotonAccion
        etiqueta="Escanear un código"
        icono="qrcode-scan"
        color={colores.familia}
        onPress={() => router.push('/paciente/escanear')}
      />
      {!cargando && familiares.length === 0 && (
        <Tarjeta>
          <Text style={estilos.vacio}>Tu familia todavía no ha agregado fotos.</Text>
        </Tarjeta>
      )}
      <View style={estilos.cuadricula}>
        {familiares.map((familiar) => (
          <Pressable
            key={familiar.id}
            onPress={() => router.push(`/paciente/familia/${familiar.id}`)}
            accessibilityRole="button"
            accessibilityLabel={`${familiar.nombre}, ${familiar.parentesco}`}
            style={({ pressed }) => [estilos.persona, pressed && estilos.presionado]}
          >
            <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={130} cuadrado />
            <Text style={estilos.nombre} numberOfLines={1}>
              {familiar.nombre}
            </Text>
            {!!familiar.parentesco && <Text style={estilos.parentesco}>{familiar.parentesco}</Text>}
          </Pressable>
        ))}
      </View>
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  vacio: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
  cuadricula: { flexDirection: 'row', flexWrap: 'wrap', gap: 14 },
  persona: {
    flexBasis: '47%',
    alignItems: 'center',
    gap: 6,
    padding: 14,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    backgroundColor: colores.tarjeta,
  },
  presionado: { opacity: 0.75 },
  nombre: { fontSize: 28, fontWeight: '800', color: colores.texto },
  parentesco: { fontSize: 22, color: colores.textoSuave },
});
