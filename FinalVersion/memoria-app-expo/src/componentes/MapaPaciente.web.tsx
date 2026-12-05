import { StyleSheet, View } from 'react-native';

import type { PuntoRecorrido, Ubicacion } from '@/tipos';

interface Props {
  nombre: string;
  ubicacion: Ubicacion;
  recorrido: PuntoRecorrido[];
}

// react-native-maps no funciona en navegador: en la vista web se usa el mapa embebido de Google.
export function MapaPaciente({ ubicacion }: Props) {
  return (
    <View style={StyleSheet.absoluteFill}>
      <iframe
        title="Ubicación"
        src={`https://maps.google.com/maps?q=${ubicacion.lat},${ubicacion.lng}&z=16&output=embed`}
        style={{ border: 0, width: '100%', height: '100%' }}
      />
    </View>
  );
}
