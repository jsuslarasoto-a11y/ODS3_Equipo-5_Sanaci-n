import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';

const opciones: ImagePicker.ImagePickerOptions = {
  mediaTypes: ['images'],
  allowsEditing: true,
  aspect: [1, 1],
  quality: 1,
};

/**
 * Toma o elige una foto cuadrada y la devuelve como data URI JPEG de 480 px.
 * Así cabe dentro del documento de la base de datos (límite de 1 MB) y no hace falta
 * Firebase Storage, que exige el plan de pago.
 */
export async function elegirFoto(origen: 'camara' | 'galeria'): Promise<string | null> {
  if (origen === 'camara') {
    const permiso = await ImagePicker.requestCameraPermissionsAsync();
    if (!permiso.granted) throw new Error('Se necesita permiso para usar la cámara.');
  }
  const resultado =
    origen === 'camara'
      ? await ImagePicker.launchCameraAsync(opciones)
      : await ImagePicker.launchImageLibraryAsync(opciones);
  if (resultado.canceled) return null;

  const contexto = ImageManipulator.manipulate(resultado.assets[0].uri);
  contexto.resize({ width: 480, height: null });
  const imagen = await contexto.renderAsync();
  const { base64 } = await imagen.saveAsync({ base64: true, compress: 0.6, format: SaveFormat.JPEG });
  return `data:image/jpeg;base64,${base64}`;
}
