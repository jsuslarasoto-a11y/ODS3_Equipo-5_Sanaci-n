import { Alert, StyleSheet, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { elegirFoto } from '@/servicios/fotos';

import { Boton } from './ui';

interface Props {
  nombre: string;
  foto: string | null;
  onCambiar: (foto: string | null) => void;
}

export function SelectorFoto({ nombre, foto, onCambiar }: Props) {
  const tomar = async (origen: 'camara' | 'galeria') => {
    try {
      const nueva = await elegirFoto(origen);
      if (nueva) onCambiar(nueva);
    } catch (error) {
      Alert.alert('Foto', error instanceof Error ? error.message : 'No se pudo cargar la foto.');
    }
  };

  return (
    <View style={estilos.fila}>
      <Avatar nombre={nombre || '?'} foto={foto} tamano={96} cuadrado />
      <View style={estilos.botones}>
        <Boton texto="Tomar foto" icono="camera" variante="secundario" compacto onPress={() => tomar('camara')} />
        <Boton texto="Elegir de galería" icono="image" variante="secundario" compacto onPress={() => tomar('galeria')} />
        {foto && <Boton texto="Quitar" icono="close" variante="peligro" compacto onPress={() => onCambiar(null)} />}
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  botones: { flex: 1, gap: 8 },
});
