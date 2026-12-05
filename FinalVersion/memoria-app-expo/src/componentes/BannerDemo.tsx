import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { StyleSheet, Text, View } from 'react-native';

import { MODO_DEMO } from '@/config';

/** Aviso visible mientras la app funciona con datos de ejemplo. */
export function BannerDemo() {
  if (!MODO_DEMO) return null;
  return (
    <View style={estilos.banner}>
      <MaterialCommunityIcons name="flask-outline" size={20} color="#5B4300" />
      <Text style={estilos.texto}>
        Modo demostración: datos de ejemplo que no se guardan. Configura Firebase para usarla de
        verdad.
      </Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  banner: {
    flexDirection: 'row',
    gap: 8,
    alignItems: 'center',
    backgroundColor: '#FFF4C2',
    borderColor: '#E9D27A',
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 8,
  },
  texto: { flex: 1, color: '#5B4300', fontSize: 13 },
});
