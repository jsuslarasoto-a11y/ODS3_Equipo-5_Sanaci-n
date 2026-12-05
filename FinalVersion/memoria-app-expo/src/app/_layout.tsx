import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { VARIANTE } from '@/config';

// Cada variante solo puede abrir su propia parte: la app del paciente nunca muestra
// las pantallas del cuidador y viceversa.
export default function LayoutRaiz() {
  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerShown: false }}>
        <Stack.Screen name="index" />
        <Stack.Protected guard={VARIANTE === 'paciente'}>
          <Stack.Screen name="paciente" />
        </Stack.Protected>
        <Stack.Protected guard={VARIANTE === 'cuidador'}>
          <Stack.Screen name="cuidador" />
        </Stack.Protected>
      </Stack>
    </SafeAreaProvider>
  );
}
