import Constants from 'expo-constants';
import type { NotificationChannelInput, NotificationResponse } from 'expo-notifications';
import { useRouter } from 'expo-router';
import { useEffect } from 'react';
import { Platform } from 'react-native';

import type { Evento, Medicamento } from '@/tipos';
import { horaAmigable } from '@/utilidades/fechas';

const CANAL_PASTILLAS = 'pastillas';
const CANAL_AGENDA = 'agenda';
const CANAL_ALERTAS = 'alertas';

/**
 * Los módulos de notificaciones se cargan con require dentro de un try, no con import:
 * si a Expo Go le falta alguna pieza nativa (pasó con ExpoApplication), el import normal
 * tumbaba la app entera. Así la app abre igual, solo que sin avisos.
 */
function cargar<T>(nombre: string, cargarModulo: () => T): T | null {
  if (Platform.OS === 'web') return null;
  try {
    return cargarModulo();
  } catch (error) {
    console.warn(`${nombre} no está disponible en esta app:`, error);
    return null;
  }
}

/* eslint-disable @typescript-eslint/no-require-imports -- require a propósito, ver arriba */
const Notifications = cargar(
  'expo-notifications',
  () => require('expo-notifications') as typeof import('expo-notifications'),
);
const Device = cargar('expo-device', () => require('expo-device') as typeof import('expo-device'));
/* eslint-enable @typescript-eslint/no-require-imports */

Notifications?.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

async function crearCanal(id: string, opciones: NotificationChannelInput) {
  if (!Notifications) return;
  try {
    await Notifications.setNotificationChannelAsync(id, opciones);
  } catch (error) {
    // Expo Go rechaza en algunos Android las opciones avanzadas del canal: se reintenta
    // solo con nombre e importancia para que los avisos sigan llegando.
    console.warn(`Canal "${id}" sin opciones avanzadas:`, error);
    try {
      await Notifications.setNotificationChannelAsync(id, {
        name: opciones.name,
        importance: opciones.importance,
      });
    } catch (otroError) {
      console.warn(`No se pudo crear el canal "${id}":`, otroError);
    }
  }
}

/** Crea los canales de Android y pide permiso. Devuelve si se pueden mostrar notificaciones. */
export async function prepararNotificaciones(): Promise<boolean> {
  if (!Notifications) return false;
  const { AndroidImportance, AndroidNotificationVisibility } = Notifications;
  if (Platform.OS === 'android') {
    // Android 13 exige crear los canales antes de pedir el permiso.
    await crearCanal(CANAL_PASTILLAS, {
      name: 'Recordatorio de pastillas',
      importance: AndroidImportance.MAX,
      vibrationPattern: [0, 500, 300, 500],
      lockscreenVisibility: AndroidNotificationVisibility.PUBLIC,
    });
    await crearCanal(CANAL_AGENDA, {
      name: 'Actividades del día',
      importance: AndroidImportance.HIGH,
    });
    await crearCanal(CANAL_ALERTAS, {
      name: 'Emergencias',
      importance: AndroidImportance.MAX,
      vibrationPattern: [0, 800, 400, 800, 400, 800],
      lockscreenVisibility: AndroidNotificationVisibility.PUBLIC,
    });
  }
  const actual = await Notifications.getPermissionsAsync();
  if (actual.granted) return true;
  return (await Notifications.requestPermissionsAsync()).granted;
}

const separarHora = (hora: string) => {
  const [hour, minute] = hora.split(':').map(Number);
  return { hour, minute };
};

export async function cancelarRecordatorios() {
  await Notifications?.cancelAllScheduledNotificationsAsync();
}

/** Vuelve a programar todas las alarmas de pastillas y actividades del celular del paciente. */
export async function programarRecordatorios(medicamentos: Medicamento[], eventos: Evento[]) {
  if (!Notifications) return;
  const { SchedulableTriggerInputTypes } = Notifications;
  await Notifications.cancelAllScheduledNotificationsAsync();

  for (const medicamento of medicamentos) {
    if (!medicamento.activo) continue;
    for (const hora of medicamento.horarios) {
      await Notifications.scheduleNotificationAsync({
        content: {
          title: '💊 Hora de tu pastilla',
          body: `${medicamento.nombre}: ${medicamento.dosis}`,
          data: { ruta: '/paciente/pastillas' },
          sound: 'default',
        },
        trigger: {
          type: SchedulableTriggerInputTypes.DAILY,
          ...separarHora(hora),
          channelId: CANAL_PASTILLAS,
          // Para medicinas conviene la alarma exacta, que Android no retrasa para ahorrar batería.
          delivery: 'alarmClock',
        },
      });
    }
  }

  const ahora = Date.now();
  for (const evento of eventos) {
    const content = {
      title: `📅 ${evento.titulo}`,
      body: `Es la hora: ${horaAmigable(evento.hora)}`,
      data: { ruta: '/paciente/mi-dia' },
    };
    const { hour, minute } = separarHora(evento.hora);
    if (evento.repetir === 'diario') {
      await Notifications.scheduleNotificationAsync({
        content,
        trigger: { type: SchedulableTriggerInputTypes.DAILY, hour, minute, channelId: CANAL_AGENDA },
      });
    } else if (evento.fecha) {
      const [anio, mes, dia] = evento.fecha.split('-').map(Number);
      const cuando = new Date(anio, mes - 1, dia, hour, minute);
      if (cuando.getTime() > ahora) {
        await Notifications.scheduleNotificationAsync({
          content,
          trigger: { type: SchedulableTriggerInputTypes.DATE, date: cuando, channelId: CANAL_AGENDA },
        });
      }
    }
  }
}

/** Notificación inmediata en este mismo celular. */
export async function avisoInmediato(titulo: string, cuerpo: string) {
  await Notifications?.scheduleNotificationAsync({
    content: { title: titulo, body: cuerpo, sound: 'default' },
    trigger: { channelId: CANAL_ALERTAS },
  });
}

/**
 * Token para recibir avisos push de otros celulares. Requiere una app compilada con EAS
 * (Expo Go en Android ya no recibe push) y EAS_PROJECT_ID en el .env.
 */
export async function obtenerTokenPush(): Promise<string | null> {
  if (!Notifications || !Device?.isDevice) return null;
  const projectId =
    Constants.expoConfig?.extra?.eas?.projectId ?? Constants.easConfig?.projectId;
  if (!projectId) return null;
  try {
    if (!(await prepararNotificaciones())) return null;
    return (await Notifications.getExpoPushTokenAsync({ projectId })).data;
  } catch (error) {
    console.warn('No se pudo obtener el token push:', error);
    return null;
  }
}

/** Envía un aviso push a los celulares de los cuidadores mediante el servicio gratuito de Expo. */
export async function enviarPush(
  tokens: string[],
  titulo: string,
  cuerpo: string,
  datos: Record<string, string>,
) {
  if (!tokens.length) return;
  await fetch('https://exp.host/--/api/v2/push/send', {
    method: 'POST',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: JSON.stringify(
      tokens.map((to) => ({
        to,
        title: titulo,
        body: cuerpo,
        data: datos,
        sound: 'default',
        priority: 'high',
        channelId: CANAL_ALERTAS,
      })),
    ),
  });
}

/** Al tocar una notificación que trae una ruta, abre esa pantalla. */
export function useAbrirDesdeNotificacion() {
  const router = useRouter();

  useEffect(() => {
    const modulo = Notifications;
    if (!modulo) return;
    const abrir = (respuesta: NotificationResponse | null) => {
      const ruta = respuesta?.notification.request.content.data?.ruta;
      if (typeof ruta === 'string') router.push(ruta);
    };
    // Si la app estaba cerrada, la notificación tocada llega como "última respuesta".
    modulo.getLastNotificationResponseAsync().then((respuesta) => {
      abrir(respuesta);
      if (respuesta) modulo.clearLastNotificationResponseAsync();
    });
    const suscripcion = modulo.addNotificationResponseReceivedListener(abrir);
    return () => suscripcion.remove();
  }, [router]);
}
