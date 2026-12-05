import { Image, StyleSheet, Text, View } from 'react-native';

const COLORES = ['#1F5FBF', '#6A3FA0', '#B04F00', '#1E7B34', '#AD1457', '#00796B'];

interface Props {
  nombre: string;
  foto?: string | null;
  tamano?: number;
  /** Las fotos grandes del paciente se ven mejor cuadradas con esquinas redondeadas. */
  cuadrado?: boolean;
}

/** Foto de la persona o, si no hay, sus iniciales sobre un color fijo según el nombre. */
export function Avatar({ nombre, foto, tamano = 56, cuadrado = false }: Props) {
  const forma = {
    width: tamano,
    height: tamano,
    borderRadius: cuadrado ? tamano * 0.12 : tamano / 2,
  };
  if (foto) {
    return <Image source={{ uri: foto }} style={forma} accessibilityLabel={`Foto de ${nombre}`} />;
  }
  const suma = [...nombre].reduce((total, letra) => total + letra.charCodeAt(0), 0);
  const iniciales = nombre
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((parte) => parte[0]?.toUpperCase())
    .join('');
  return (
    <View style={[forma, estilos.iniciales, { backgroundColor: COLORES[suma % COLORES.length] }]}>
      <Text style={[estilos.texto, { fontSize: tamano * 0.38 }]}>{iniciales || '?'}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  iniciales: { alignItems: 'center', justifyContent: 'center' },
  texto: { color: '#FFFFFF', fontWeight: '700' },
});
