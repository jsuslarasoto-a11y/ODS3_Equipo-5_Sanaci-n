import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import Constants, { ExecutionEnvironment } from 'expo-constants';
import { useEffect, useRef } from 'react';
import { Platform, StyleSheet, Text, View } from 'react-native';
import MapView, { Marker, Polyline, PROVIDER_GOOGLE } from 'react-native-maps';

import { cuidador as colores } from '@/tema';
import type { PuntoRecorrido, Ubicacion } from '@/tipos';

interface Props {
  nombre: string;
  ubicacion: Ubicacion;
  recorrido: PuntoRecorrido[];
}

const ZOOM = { latitudeDelta: 0.012, longitudeDelta: 0.012 };

// En Android el mapa es de Google y la app compilada necesita su propia clave
// (GOOGLE_MAPS_API_KEY); Expo Go trae la suya. Sin clave el mapa saldría en blanco.
const mapaDisponible =
  Platform.OS !== 'android' ||
  Constants.executionEnvironment === ExecutionEnvironment.StoreClient ||
  Constants.expoConfig?.extra?.mapaGoogleAndroid === true;

/** Mapa de Google (en Android) o Apple (en iPhone) con la posición actual y el recorrido de hoy. */
export function MapaPaciente({ nombre, ubicacion, recorrido }: Props) {
  const mapa = useRef<MapView>(null);

  // Sigue a la persona cuando llega una ubicación nueva.
  useEffect(() => {
    mapa.current?.animateToRegion({ latitude: ubicacion.lat, longitude: ubicacion.lng, ...ZOOM }, 600);
  }, [ubicacion.lat, ubicacion.lng]);

  if (!mapaDisponible) {
    return (
      <View style={estilos.sinMapa}>
        <MaterialCommunityIcons name="map-marker-radius" size={56} color={colores.primario} />
        <Text style={estilos.titulo}>{nombre} tiene ubicación</Text>
        <Text style={estilos.texto}>
          Toca “Abrir en Google Maps” o “Cómo llegar” para verla en el mapa.
        </Text>
      </View>
    );
  }

  return (
    <MapView
      ref={mapa}
      style={StyleSheet.absoluteFill}
      provider={Platform.OS === 'android' ? PROVIDER_GOOGLE : undefined}
      initialRegion={{ latitude: ubicacion.lat, longitude: ubicacion.lng, ...ZOOM }}
      showsCompass
      toolbarEnabled={false}
    >
      {recorrido.length > 1 && (
        <Polyline
          coordinates={recorrido.map((p) => ({ latitude: p.lat, longitude: p.lng }))}
          strokeColor="#1F5FBF"
          strokeWidth={4}
        />
      )}
      <Marker
        coordinate={{ latitude: ubicacion.lat, longitude: ubicacion.lng }}
        title={nombre}
        pinColor="#C62828"
      />
    </MapView>
  );
}

const estilos = StyleSheet.create({
  sinMapa: {
    position: 'absolute',
    top: 0,
    right: 0,
    bottom: 0,
    left: 0,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    padding: 24,
    paddingBottom: 180,
    backgroundColor: colores.primarioSuave,
  },
  titulo: { fontSize: 20, fontWeight: '800', color: colores.texto, textAlign: 'center' },
  texto: { fontSize: 15, color: colores.textoSuave, textAlign: 'center' },
});
