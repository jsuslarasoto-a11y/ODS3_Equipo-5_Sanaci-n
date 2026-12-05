import * as Print from 'expo-print';
import { useLocalSearchParams } from 'expo-router';
import * as Sharing from 'expo-sharing';
import { useState } from 'react';
import { Alert, Platform, StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { Cargando } from '@/componentes/Cargando';
import { CodigoQR } from '@/componentes/CodigoQR';
import { Boton, estilosComunes, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Familiar } from '@/tipos';
import { qrDeFamiliar, svgQR } from '@/utilidades/qr';

const escapar = (texto: string) =>
  texto.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** Hoja con 4 tarjetas iguales para recortar y pegar junto a fotos, en el refrigerador, etc. */
function hojaParaImprimir(familiar: Familiar): string {
  const qr = svgQR(qrDeFamiliar(familiar.id), 200);
  const foto = familiar.foto
    ? `<img class="foto" src="${familiar.foto}" />`
    : `<div class="foto inicial">${escapar(familiar.nombre.charAt(0).toUpperCase())}</div>`;
  const tarjeta = `
    <div class="tarjeta">
      ${foto}
      <div class="nombre">${escapar(familiar.nombre)}</div>
      ${familiar.parentesco ? `<div class="parentesco">${escapar(familiar.parentesco)}</div>` : ''}
      ${qr}
      <div class="ayuda">Escanéame con la app Memoria</div>
    </div>`;
  return `<!doctype html><html><head><meta charset="utf-8" />
    <style>
      @page { margin: 12mm; }
      body { font-family: -apple-system, Roboto, Arial, sans-serif; margin: 0; }
      .hoja { display: grid; grid-template-columns: 1fr 1fr; gap: 10mm; }
      .tarjeta { border: 2px dashed #999; border-radius: 6mm; padding: 6mm; text-align: center;
                 page-break-inside: avoid; }
      .foto { width: 40mm; height: 40mm; border-radius: 4mm; object-fit: cover; margin: 0 auto; }
      .inicial { background: #1F5FBF; color: #fff; font-size: 22mm; line-height: 40mm; font-weight: 700; }
      .nombre { font-size: 20pt; font-weight: 800; margin-top: 3mm; }
      .parentesco { font-size: 14pt; color: #1F5FBF; font-weight: 700; }
      svg { width: 40mm; height: 40mm; margin-top: 3mm; }
      .ayuda { font-size: 9pt; color: #555; }
    </style></head>
    <body><div class="hoja">${tarjeta.repeat(4)}</div></body></html>`;
}

export default conPaciente(function QRFamiliar({ paciente, pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { datos: familiar, cargando } = useDocumento<Familiar>(`${rutas.familiares(pacienteId)}/${id}`);
  const [ocupado, setOcupado] = useState<'imprimir' | 'compartir' | null>(null);

  if (cargando) return <Cargando />;
  if (!familiar) {
    return (
      <PantallaCuidador>
        <Vacio icono="account-question" texto="No se encontró a este familiar." />
      </PantallaCuidador>
    );
  }

  const ejecutar = async (accion: 'imprimir' | 'compartir') => {
    setOcupado(accion);
    try {
      const html = hojaParaImprimir(familiar);
      if (accion === 'imprimir') {
        await Print.printAsync({ html });
      } else {
        const { uri } = await Print.printToFileAsync({ html });
        await Sharing.shareAsync(uri, { mimeType: 'application/pdf', dialogTitle: `QR de ${familiar.nombre}` });
      }
    } catch (error) {
      Alert.alert('No se pudo', error instanceof Error ? error.message : 'Intenta de nuevo.');
    } finally {
      setOcupado(null);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta>
        <View style={estilos.vista}>
          <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={120} cuadrado />
          <Text style={estilos.nombre}>{familiar.nombre}</Text>
          {!!familiar.parentesco && <Text style={estilos.parentesco}>{familiar.parentesco}</Text>}
          <CodigoQR valor={qrDeFamiliar(familiar.id)} tamano={200} />
        </View>
      </Tarjeta>
      <TextoSuave>
        Imprime este código y pégalo junto a una foto de {familiar.nombre}, en el refrigerador o en
        su cartera. Cuando {paciente.nombre} lo escanee con su app (Mi familia → Escanear un código),
        verá quién es y lo escuchará en voz alta. El código no contiene datos personales: solo
        funciona con la app de {paciente.nombre}.
      </TextoSuave>
      <View style={estilosComunes.filaBotones}>
        <Boton
          texto="Imprimir"
          icono="printer"
          onPress={() => ejecutar('imprimir')}
          cargando={ocupado === 'imprimir'}
        />
        {Platform.OS !== 'web' && (
          <Boton
            texto="Compartir PDF"
            icono="share-variant"
            variante="secundario"
            onPress={() => ejecutar('compartir')}
            cargando={ocupado === 'compartir'}
          />
        )}
      </View>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  vista: { alignItems: 'center', gap: 6, paddingVertical: 8 },
  nombre: { fontSize: 26, fontWeight: '800', color: colores.texto },
  parentesco: { fontSize: 18, fontWeight: '700', color: colores.primario },
});
