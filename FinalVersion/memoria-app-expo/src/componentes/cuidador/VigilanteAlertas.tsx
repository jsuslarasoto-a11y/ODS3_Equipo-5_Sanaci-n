import * as Haptics from 'expo-haptics';
import { useRouter } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Alert, AppState, Platform } from 'react-native';

import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { useSesionCuidador } from '@/datos/sesion-cuidador';
import { llamar } from '@/servicios/llamadas';
import { avisoInmediato } from '@/servicios/notificaciones';
import type { Alerta } from '@/tipos';

/**
 * Mientras la app del cuidador está abierta, escucha las emergencias del paciente y avisa
 * al instante. Con la app cerrada el aviso llega por notificación push.
 */
export function VigilanteAlertas() {
  const router = useRouter();
  const { paciente } = useSesionCuidador();
  const { datos: alertas } = useColeccion<Alerta>(paciente ? rutas.alertas(paciente.id) : null, {
    ordenarPor: 'ts',
    descendente: true,
    limite: 5,
  });
  // Solo se avisan alertas nuevas, no las que ya estaban antes de abrir la app.
  const [desde] = useState(() => Date.now() - 60000);
  const avisadas = useRef(new Set<string>());

  useEffect(() => {
    if (!paciente) return;
    for (const alerta of alertas) {
      if (alerta.atendida || alerta.ts < desde || avisadas.current.has(alerta.id)) continue;
      avisadas.current.add(alerta.id);
      const titulo = `🚨 ${paciente.nombre} necesita ayuda`;
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error).catch(() => {});
      if (AppState.currentState !== 'active') {
        avisoInmediato(titulo, 'Presionó el botón de emergencia.');
      }
      const verMapa = () => router.push('/cuidador/mapa');
      if (Platform.OS === 'web') {
        verMapa();
        continue;
      }
      Alert.alert(titulo, 'Presionó el botón de emergencia.', [
        { text: 'Ver en el mapa', onPress: verMapa },
        ...(paciente.telefono
          ? [{ text: `Llamar a ${paciente.nombre}`, onPress: () => llamar(paciente.telefono!) }]
          : []),
        { text: 'Cerrar', style: 'cancel' as const },
      ]);
    }
  }, [alertas, paciente, router, desde]);

  return null;
}
