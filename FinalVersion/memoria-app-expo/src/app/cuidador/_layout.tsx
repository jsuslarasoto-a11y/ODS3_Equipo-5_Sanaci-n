import { Stack } from 'expo-router';
import { useEffect } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { VigilanteAlertas } from '@/componentes/cuidador/VigilanteAlertas';
import { SesionCuidadorProvider, useSesionCuidador } from '@/datos/sesion-cuidador';
import { prepararNotificaciones } from '@/servicios/notificaciones';
import { cuidador as colores } from '@/tema';

export default function LayoutCuidador() {
  return (
    <SesionCuidadorProvider>
      <NavegacionCuidador />
    </SesionCuidadorProvider>
  );
}

function NavegacionCuidador() {
  const { cargando, uid, paciente } = useSesionCuidador();

  useEffect(() => {
    prepararNotificaciones().catch((error) => console.warn('Notificaciones no disponibles:', error));
  }, []);

  if (cargando) return <Cargando fondo={colores.fondo} />;

  const conSesion = !!uid;
  const conPaciente = conSesion && !!paciente;
  return (
    <>
      <Stack
        screenOptions={{
          headerTintColor: colores.primario,
          headerTitleStyle: { color: colores.texto },
          contentStyle: { backgroundColor: colores.fondo },
          headerBackButtonDisplayMode: 'minimal',
        }}
      >
        {/* Sin sesión → login; con sesión pero sin paciente → bienvenida; si no, las pestañas. */}
        <Stack.Protected guard={conPaciente}>
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="familiar/[id]" options={{ title: 'Familiar' }} />
          <Stack.Screen name="familiar-qr/[id]" options={{ title: 'Código QR' }} />
          <Stack.Screen name="medicamento/[id]" options={{ title: 'Medicamento' }} />
          <Stack.Screen name="evento/[id]" options={{ title: 'Actividad' }} />
          <Stack.Screen name="vincular-celular" options={{ title: 'Celular del paciente' }} />
          <Stack.Screen name="invitar" options={{ title: 'Invitar al equipo' }} />
          <Stack.Screen name="paciente-datos" options={{ title: 'Datos del paciente' }} />
          <Stack.Screen name="bitacora" options={{ title: 'Bitácora' }} />
        </Stack.Protected>
        <Stack.Protected guard={conSesion}>
          <Stack.Screen name="bienvenida" options={{ title: 'Agregar paciente' }} />
        </Stack.Protected>
        <Stack.Protected guard={!conSesion}>
          <Stack.Screen name="login" options={{ headerShown: false }} />
        </Stack.Protected>
      </Stack>
      {conPaciente && <VigilanteAlertas />}
    </>
  );
}
