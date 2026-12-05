import { useRouter } from 'expo-router';
import { StyleSheet, Text } from 'react-native';

import { EscanerQR } from '@/componentes/EscanerQR';
import { Pantalla } from '@/componentes/paciente/Pantalla';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import { leerQR } from '@/utilidades/qr';

export default function Escanear() {
  const router = useRouter();

  const alLeer = (contenido: string) => {
    const qr = leerQR(contenido);
    if (qr?.tipo === 'familiar') router.replace(`/paciente/familia/${qr.id}`);
    else decir('Ese código no es de tu familia. Prueba con otro.');
  };

  return (
    <Pantalla titulo="¿Quién es?">
      <Text style={estilos.instruccion}>
        Apunta la cámara al código que está junto a la foto.
      </Text>
      <EscanerQR onLeido={alLeer} alto={380} grande />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  instruccion: { fontSize: 26, lineHeight: 34, color: colores.texto },
});
