import { Alert, Platform } from 'react-native';

/** Pregunta antes de una acción que no se puede deshacer, como borrar. */
export function confirmar(titulo: string, mensaje: string, accion = 'Borrar'): Promise<boolean> {
  if (Platform.OS === 'web') return Promise.resolve(window.confirm(`${titulo}\n\n${mensaje}`));
  return new Promise((resolver) =>
    Alert.alert(titulo, mensaje, [
      { text: 'Cancelar', style: 'cancel', onPress: () => resolver(false) },
      { text: accion, style: 'destructive', onPress: () => resolver(true) },
    ]),
  );
}
