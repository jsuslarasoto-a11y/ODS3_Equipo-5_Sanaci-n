import * as Speech from 'expo-speech';

import { IDIOMA_VOZ } from '@/config';

/** Lee un texto en voz alta, un poco más lento de lo normal. Corta lo que se estuviera leyendo. */
export async function decir(texto: string) {
  await Speech.stop();
  Speech.speak(texto, { language: IDIOMA_VOZ, rate: 0.85 });
}

export function callar() {
  Speech.stop();
}
