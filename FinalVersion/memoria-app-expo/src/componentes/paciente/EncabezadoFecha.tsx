import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { useAhora } from '@/datos/hooks';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import { fechaLarga, horaAmigable, horaDe, horaHablada, momentoDelDia } from '@/utilidades/fechas';

interface Props {
  nombre: string;
  /** Mantener presionado 3 segundos abre los ajustes, pensados para el cuidador. */
  onAjustes: () => void;
}

/** Saludo, día y hora siempre visibles: ayudan a la persona a ubicarse en el tiempo. */
export function EncabezadoFecha({ nombre, onAjustes }: Props) {
  const ahora = useAhora(15000);
  const { saludo, icono } = momentoDelDia(ahora);
  const fecha = fechaLarga(ahora);

  return (
    <Pressable
      onPress={() => decir(`${saludo}, ${nombre}. Hoy es ${fecha}. ${horaHablada(ahora)}.`)}
      onLongPress={onAjustes}
      delayLongPress={3000}
      accessibilityRole="button"
      accessibilityLabel={`Hoy es ${fecha}. Toca para escucharlo.`}
      style={estilos.tarjeta}
    >
      <View style={estilos.fila}>
        <MaterialCommunityIcons name={icono} size={60} color={colores.dia} />
        <View style={estilos.textos}>
          <Text style={estilos.saludo}>
            {saludo}, {nombre}
          </Text>
          <Text style={estilos.fecha}>{fecha}</Text>
        </View>
      </View>
      <Text style={estilos.hora}>{horaAmigable(horaDe(ahora))}</Text>
      <View style={estilos.escuchar}>
        <MaterialCommunityIcons name="volume-high" size={22} color={colores.textoSuave} />
        <Text style={estilos.textoEscuchar}>Toca para escuchar</Text>
      </View>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    padding: 20,
    gap: 6,
  },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  textos: { flex: 1 },
  saludo: { fontSize: 24, color: colores.textoSuave, fontWeight: '600' },
  fecha: { fontSize: 32, color: colores.texto, fontWeight: '800' },
  hora: { fontSize: 30, color: colores.texto, fontWeight: '700' },
  escuchar: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  textoEscuchar: { fontSize: 18, color: colores.textoSuave },
});
