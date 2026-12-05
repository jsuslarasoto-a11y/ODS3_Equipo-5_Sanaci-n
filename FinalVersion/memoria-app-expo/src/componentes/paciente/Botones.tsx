import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { paciente as colores, type NombreIcono } from '@/tema';

const vibrar = () => Haptics.selectionAsync().catch(() => {});

interface PropsBotonGrande {
  etiqueta: string;
  icono: NombreIcono;
  color: string;
  onPress: () => void;
  /** Número pequeño en la esquina, por ejemplo pastillas pendientes. */
  insignia?: number;
}

/** Botón cuadrado de la pantalla de inicio: ícono enorme y texto corto. */
export function BotonGrande({ etiqueta, icono, color, onPress, insignia }: PropsBotonGrande) {
  return (
    <Pressable
      onPress={() => {
        vibrar();
        onPress();
      }}
      accessibilityRole="button"
      accessibilityLabel={insignia ? `${etiqueta}, ${insignia} pendientes` : etiqueta}
      style={({ pressed }) => [
        estilos.grande,
        { backgroundColor: color },
        pressed && estilos.presionado,
      ]}
    >
      <MaterialCommunityIcons name={icono} size={64} color="#FFFFFF" />
      <Text style={estilos.etiquetaGrande} numberOfLines={2} adjustsFontSizeToFit>
        {etiqueta}
      </Text>
      {!!insignia && (
        <View style={estilos.insignia}>
          <Text style={estilos.textoInsignia}>{insignia}</Text>
        </View>
      )}
    </Pressable>
  );
}

interface PropsBotonAccion {
  etiqueta: string;
  icono: NombreIcono;
  onPress: () => void;
  color?: string;
  /** Contorno en lugar de relleno, para acciones secundarias. */
  contorno?: boolean;
  desactivado?: boolean;
}

/** Botón ancho para la acción principal de una pantalla ("Ya me la tomé", "Llamar a Ana"). */
export function BotonAccion({
  etiqueta,
  icono,
  onPress,
  color = colores.familia,
  contorno = false,
  desactivado = false,
}: PropsBotonAccion) {
  const colorTexto = contorno ? color : '#FFFFFF';
  return (
    <Pressable
      onPress={() => {
        vibrar();
        onPress();
      }}
      disabled={desactivado}
      accessibilityRole="button"
      accessibilityState={{ disabled: desactivado }}
      style={({ pressed }) => [
        estilos.accion,
        contorno
          ? { borderColor: color, borderWidth: 3, backgroundColor: colores.tarjeta }
          : { backgroundColor: color },
        (pressed || desactivado) && estilos.presionado,
      ]}
    >
      <MaterialCommunityIcons name={icono} size={36} color={colorTexto} />
      <Text style={[estilos.etiquetaAccion, { color: colorTexto }]}>{etiqueta}</Text>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  grande: {
    flexBasis: '47%',
    flexGrow: 1,
    minHeight: 160,
    borderRadius: 24,
    padding: 16,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  presionado: { opacity: 0.75, transform: [{ scale: 0.98 }] },
  etiquetaGrande: { color: '#FFFFFF', fontSize: 26, fontWeight: '800', textAlign: 'center' },
  insignia: {
    position: 'absolute',
    top: 10,
    right: 10,
    minWidth: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#FFFFFF',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 8,
  },
  textoInsignia: { color: colores.sos, fontSize: 22, fontWeight: '800' },
  accion: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
    minHeight: 76,
    borderRadius: 20,
    paddingHorizontal: 20,
    paddingVertical: 14,
  },
  etiquetaAccion: { fontSize: 26, fontWeight: '800', flexShrink: 1, textAlign: 'center' },
});
