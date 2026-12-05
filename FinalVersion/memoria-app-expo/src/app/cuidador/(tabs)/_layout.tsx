import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { Tabs } from 'expo-router';
import type { ColorValue } from 'react-native';

import { useSesionCuidador } from '@/datos/sesion-cuidador';
import { cuidador as colores, type NombreIcono } from '@/tema';

function icono(nombre: NombreIcono) {
  return function IconoPestana({ color, size }: { color: ColorValue; size: number }) {
    return <MaterialCommunityIcons name={nombre} size={size} color={color as string} />;
  };
}

export default function PestanasCuidador() {
  const { paciente } = useSesionCuidador();
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: colores.primario,
        tabBarInactiveTintColor: colores.textoSuave,
        headerTitleStyle: { color: colores.texto },
        sceneStyle: { backgroundColor: colores.fondo },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{ title: 'Inicio', headerTitle: paciente?.nombre ?? 'Inicio', tabBarIcon: icono('home-heart') }}
      />
      <Tabs.Screen name="mapa" options={{ title: 'Ubicación', tabBarIcon: icono('map-marker-radius') }} />
      <Tabs.Screen name="agenda" options={{ title: 'Agenda', tabBarIcon: icono('calendar-clock') }} />
      <Tabs.Screen name="medicinas" options={{ title: 'Medicinas', tabBarIcon: icono('pill') }} />
      <Tabs.Screen name="familia" options={{ title: 'Familia', tabBarIcon: icono('account-group') }} />
      <Tabs.Screen name="mas" options={{ title: 'Más', tabBarIcon: icono('dots-horizontal-circle') }} />
    </Tabs>
  );
}
