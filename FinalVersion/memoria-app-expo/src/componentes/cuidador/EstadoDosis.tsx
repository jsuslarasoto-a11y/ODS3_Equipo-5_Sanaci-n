import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { StyleSheet, Text, View } from 'react-native';

import { cuidador as colores, type NombreIcono } from '@/tema';
import type { EstadoDosis } from '@/utilidades/fechas';

const ESTILO: Record<EstadoDosis, { texto: string; icono: NombreIcono; color: string; fondo: string }> = {
  tomada: { texto: 'Tomada', icono: 'check-circle', color: colores.exito, fondo: colores.exitoSuave },
  pendiente: { texto: 'Más tarde', icono: 'clock-outline', color: colores.textoSuave, fondo: colores.fondo },
  toca: { texto: 'Le toca ahora', icono: 'bell-ring', color: colores.aviso, fondo: colores.avisoSuave },
  olvidada: { texto: 'No confirmada', icono: 'alert-circle', color: colores.peligro, fondo: colores.peligroSuave },
};

export function EtiquetaDosis({ estado }: { estado: EstadoDosis }) {
  const { texto, icono, color, fondo } = ESTILO[estado];
  return (
    <View style={[estilos.etiqueta, { backgroundColor: fondo }]}>
      <MaterialCommunityIcons name={icono} size={16} color={color} />
      <Text style={[estilos.texto, { color }]}>{texto}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  etiqueta: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  texto: { fontSize: 13, fontWeight: '700' },
});
