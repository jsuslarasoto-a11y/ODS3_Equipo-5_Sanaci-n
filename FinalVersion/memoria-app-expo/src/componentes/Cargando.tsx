import { ActivityIndicator, StyleSheet, View } from 'react-native';

export function Cargando({ fondo = '#FFFFFF' }: { fondo?: string }) {
  return (
    <View style={[estilos.centro, { backgroundColor: fondo }]}>
      <ActivityIndicator size="large" color="#1F5FBF" />
    </View>
  );
}

const estilos = StyleSheet.create({
  centro: { flex: 1, alignItems: 'center', justifyContent: 'center' },
});
