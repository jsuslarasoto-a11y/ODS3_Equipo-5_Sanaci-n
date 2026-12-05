import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import type { ReactNode } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { paciente as colores } from '@/tema';

interface Props {
  titulo?: string;
  children: ReactNode;
  /** Muestra el botón grande de "Volver". */
  volver?: boolean;
}

/** Marco común de las pantallas del paciente: botón de volver grande, título y contenido. */
export function Pantalla({ titulo, children, volver = true }: Props) {
  const router = useRouter();
  const margen = useSafeAreaInsets();

  return (
    <View style={[estilos.fondo, { paddingTop: margen.top }]}>
      {volver && (
        <Pressable
          onPress={() => (router.canGoBack() ? router.back() : router.replace('/paciente'))}
          accessibilityRole="button"
          accessibilityLabel="Volver"
          style={({ pressed }) => [estilos.volver, pressed && estilos.presionado]}
        >
          <MaterialCommunityIcons name="arrow-left" size={36} color={colores.texto} />
          <Text style={estilos.textoVolver}>Volver</Text>
        </Pressable>
      )}
      <ScrollView
        contentContainerStyle={[estilos.contenido, { paddingBottom: margen.bottom + 32 }]}
      >
        {titulo && (
          <Text style={estilos.titulo} accessibilityRole="header">
            {titulo}
          </Text>
        )}
        {children}
      </ScrollView>
    </View>
  );
}

/** Recuadro blanco; con `color` se resalta con un borde grueso de ese color. */
export function Tarjeta({
  children,
  color,
  estilo,
}: {
  children: ReactNode;
  color?: string;
  estilo?: ViewStyle;
}) {
  return (
    <View style={[estilos.tarjeta, color ? { borderColor: color, borderWidth: 4 } : null, estilo]}>
      {children}
    </View>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    padding: 20,
    gap: 12,
  },
  volver: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    gap: 8,
    marginTop: 8,
    marginLeft: 12,
    paddingVertical: 12,
    paddingHorizontal: 18,
    borderRadius: 16,
    borderWidth: 2,
    borderColor: colores.borde,
    backgroundColor: colores.tarjeta,
  },
  presionado: { opacity: 0.7 },
  textoVolver: { fontSize: 24, fontWeight: '700', color: colores.texto },
  contenido: { padding: 20, gap: 18 },
  titulo: { fontSize: 36, fontWeight: '800', color: colores.texto },
});
