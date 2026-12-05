import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRef } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

interface Props {
  onLeido: (contenido: string) => void;
  alto?: number;
  /** Textos y botón más grandes para la app del paciente. */
  grande?: boolean;
}

export function EscanerQR({ onLeido, alto = 320, grande = false }: Props) {
  const [permiso, pedirPermiso] = useCameraPermissions();
  // La cámara reporta el mismo código muchas veces por segundo: se atiende solo la primera.
  const ocupado = useRef(false);

  if (!permiso) return <View style={[estilos.marco, { height: alto }]} />;

  if (!permiso.granted) {
    return (
      <View style={[estilos.marco, estilos.sinPermiso, { height: alto }]}>
        <Text style={[estilos.aviso, grande && estilos.avisoGrande]}>
          Para leer el código hace falta usar la cámara.
        </Text>
        <Pressable
          onPress={pedirPermiso}
          accessibilityRole="button"
          style={[estilos.boton, grande && estilos.botonGrande]}
        >
          <Text style={[estilos.textoBoton, grande && estilos.textoBotonGrande]}>Permitir cámara</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <View style={[estilos.marco, { height: alto }]}>
      <CameraView
        style={StyleSheet.absoluteFill}
        facing="back"
        barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
        onBarcodeScanned={({ data }) => {
          if (ocupado.current) return;
          ocupado.current = true;
          onLeido(data);
          setTimeout(() => (ocupado.current = false), 2500);
        }}
      />
      <View style={estilos.mira} pointerEvents="none" />
    </View>
  );
}

const estilos = StyleSheet.create({
  marco: {
    borderRadius: 20,
    overflow: 'hidden',
    backgroundColor: '#222',
    alignItems: 'center',
    justifyContent: 'center',
  },
  sinPermiso: { padding: 20, gap: 16, backgroundColor: '#ECEFF3' },
  aviso: { fontSize: 16, color: '#14212B', textAlign: 'center' },
  avisoGrande: { fontSize: 24 },
  boton: { backgroundColor: '#1F5FBF', paddingVertical: 12, paddingHorizontal: 20, borderRadius: 12 },
  botonGrande: { paddingVertical: 20, paddingHorizontal: 28, borderRadius: 18 },
  textoBoton: { color: '#FFFFFF', fontSize: 16, fontWeight: '700' },
  textoBotonGrande: { fontSize: 24 },
  mira: {
    width: '62%',
    aspectRatio: 1,
    borderWidth: 4,
    borderColor: '#FFFFFF',
    borderRadius: 24,
    opacity: 0.85,
  },
});
