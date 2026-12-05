import { Alert, Linking } from 'react-native';

const soloDigitos = (telefono: string) => telefono.replace(/[^\d+]/g, '');

async function abrir(url: string) {
  try {
    await Linking.openURL(url);
  } catch {
    Alert.alert('No se pudo abrir', 'Este celular no permitió abrir la aplicación.');
  }
}

/** Abre el marcador del teléfono con el número listo para llamar. */
export const llamar = (telefono: string) => abrir(`tel:${soloDigitos(telefono)}`);

/** WhatsApp necesita el número con código de país, por ejemplo +52 55 1234 5678. */
export const abrirWhatsApp = (telefono: string) =>
  abrir(`https://wa.me/${soloDigitos(telefono).replace('+', '')}`);

export const abrirEnlace = abrir;
