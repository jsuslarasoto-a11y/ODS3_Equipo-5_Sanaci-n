import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { useState } from 'react';
import { Animated, Easing, Pressable, StyleSheet, Text, View } from 'react-native';

import { paciente as colores } from '@/tema';

// Hay que mantenerlo presionado este tiempo, para que un toque sin querer no dispare la alarma.
const DURACION_MS = 2500;

export function BotonSOS({ onActivar }: { onActivar: () => void }) {
  const [progreso] = useState(() => new Animated.Value(0));
  const [presionando, setPresionando] = useState(false);

  const empezar = () => {
    setPresionando(true);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy).catch(() => {});
    Animated.timing(progreso, {
      toValue: 1,
      duration: DURACION_MS,
      easing: Easing.linear,
      useNativeDriver: false,
    }).start(({ finished }) => {
      if (!finished) return;
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning).catch(() => {});
      progreso.setValue(0);
      setPresionando(false);
      onActivar();
    });
  };

  const soltar = () => {
    progreso.stopAnimation();
    Animated.timing(progreso, { toValue: 0, duration: 200, useNativeDriver: false }).start();
    setPresionando(false);
  };

  return (
    <Pressable
      onPressIn={empezar}
      onPressOut={soltar}
      accessibilityRole="button"
      accessibilityLabel="Necesito ayuda. Mantén presionado para avisar a tu familia."
      // Con lector de pantalla no se puede mantener presionado: el doble toque lo activa.
      accessibilityActions={[{ name: 'activate' }]}
      onAccessibilityAction={onActivar}
      style={estilos.boton}
    >
      <Animated.View
        style={[
          estilos.relleno,
          { width: progreso.interpolate({ inputRange: [0, 1], outputRange: ['0%', '100%'] }) },
        ]}
      />
      <MaterialCommunityIcons name="alarm-light" size={56} color="#FFFFFF" />
      <View style={estilos.textos}>
        <Text style={estilos.titulo}>{presionando ? 'Sigue presionando…' : 'Necesito ayuda'}</Text>
        <Text style={estilos.subtitulo}>Mantén presionado</Text>
      </View>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  boton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
    minHeight: 120,
    borderRadius: 28,
    paddingHorizontal: 24,
    backgroundColor: colores.sos,
    overflow: 'hidden',
    borderWidth: 4,
    borderColor: '#8E1B1B',
  },
  relleno: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    backgroundColor: '#8E1B1B',
  },
  textos: { flex: 1 },
  titulo: { color: '#FFFFFF', fontSize: 28, fontWeight: '900' },
  subtitulo: { color: '#FFE3E3', fontSize: 20, fontWeight: '600' },
});
