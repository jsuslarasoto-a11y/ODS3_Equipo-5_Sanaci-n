import { Stack } from 'expo-router';
import { useEffect } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { SesionPacienteProvider, useSesionPaciente } from '@/datos/sesion-paciente';
import { prepararNotificaciones } from '@/servicios/notificaciones';
import { paciente as colores } from '@/tema';

export default function LayoutPaciente() {
  return (
    <SesionPacienteProvider>
      <NavegacionPaciente />
    </SesionPacienteProvider>
  );
}

function NavegacionPaciente() {
  const { cargando, pacienteId } = useSesionPaciente();

  useEffect(() => {
    prepararNotificaciones().catch((error) => console.warn('Notificaciones no disponibles:', error));
  }, []);

  if (cargando) return <Cargando fondo={colores.fondo} />;

  // Hasta que un cuidador vincula este celular solo se ve la pantalla de vinculación.
  const vinculado = !!pacienteId;
  return (
    <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colores.fondo } }}>
      <Stack.Protected guard={vinculado}>
        <Stack.Screen name="index" />
        <Stack.Screen name="familia/index" />
        <Stack.Screen name="familia/[id]" />
        <Stack.Screen name="pastillas" />
        <Stack.Screen name="mi-dia" />
        <Stack.Screen name="escanear" />
        <Stack.Screen name="ayuda" options={{ gestureEnabled: false }} />
        <Stack.Screen name="ajustes" />
      </Stack.Protected>
      <Stack.Protected guard={!vinculado}>
        <Stack.Screen name="vincular" />
      </Stack.Protected>
    </Stack>
  );
}
