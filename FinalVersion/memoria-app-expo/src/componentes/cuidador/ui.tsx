import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
  type TextInputProps,
} from 'react-native';

import { cuidador as colores, type NombreIcono } from '@/tema';

export function PantallaCuidador({ children }: { children: ReactNode }) {
  return (
    <ScrollView
      style={estilos.pantalla}
      contentContainerStyle={estilos.contenido}
      keyboardShouldPersistTaps="handled"
    >
      {children}
    </ScrollView>
  );
}

export function Tarjeta({
  children,
  titulo,
  fondo,
}: {
  children: ReactNode;
  titulo?: string;
  fondo?: string;
}) {
  return (
    <View style={[estilos.tarjeta, fondo ? { backgroundColor: fondo, borderColor: fondo } : null]}>
      {titulo && <Text style={estilos.tituloTarjeta}>{titulo}</Text>}
      {children}
    </View>
  );
}

type Variante = 'primario' | 'secundario' | 'peligro' | 'exito';

const COLOR_VARIANTE: Record<Variante, { fondo: string; texto: string; borde: string }> = {
  primario: { fondo: colores.primario, texto: '#FFFFFF', borde: colores.primario },
  secundario: { fondo: colores.tarjeta, texto: colores.primario, borde: colores.borde },
  peligro: { fondo: colores.tarjeta, texto: colores.peligro, borde: colores.peligro },
  exito: { fondo: colores.exito, texto: '#FFFFFF', borde: colores.exito },
};

export function Boton({
  texto,
  icono,
  onPress,
  variante = 'primario',
  cargando = false,
  desactivado = false,
  compacto = false,
}: {
  texto: string;
  icono?: NombreIcono;
  onPress: () => void;
  variante?: Variante;
  cargando?: boolean;
  desactivado?: boolean;
  compacto?: boolean;
}) {
  const color = COLOR_VARIANTE[variante];
  const inactivo = desactivado || cargando;
  return (
    <Pressable
      onPress={onPress}
      disabled={inactivo}
      accessibilityRole="button"
      accessibilityState={{ disabled: inactivo, busy: cargando }}
      style={({ pressed }) => [
        estilos.boton,
        compacto && estilos.botonCompacto,
        { backgroundColor: color.fondo, borderColor: color.borde },
        (pressed || inactivo) && estilos.presionado,
      ]}
    >
      {cargando ? (
        <ActivityIndicator color={color.texto} />
      ) : (
        icono && <MaterialCommunityIcons name={icono} size={compacto ? 18 : 22} color={color.texto} />
      )}
      <Text style={[estilos.textoBoton, compacto && estilos.textoCompacto, { color: color.texto }]}>
        {texto}
      </Text>
    </Pressable>
  );
}

export function Campo({ etiqueta, ...props }: { etiqueta: string } & TextInputProps) {
  return (
    <View style={estilos.campo}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <TextInput
        placeholderTextColor="#9AA5AE"
        {...props}
        style={[estilos.entrada, props.multiline && estilos.entradaMultilinea]}
        accessibilityLabel={etiqueta}
      />
    </View>
  );
}

export function Chips<T extends string>({
  opciones,
  valor,
  onCambiar,
}: {
  opciones: { valor: T; texto: string; icono?: NombreIcono }[];
  valor: T | null;
  onCambiar: (valor: T) => void;
}) {
  return (
    <View style={estilos.chips}>
      {opciones.map((opcion) => {
        const activo = opcion.valor === valor;
        return (
          <Pressable
            key={opcion.valor}
            onPress={() => onCambiar(opcion.valor)}
            accessibilityRole="button"
            accessibilityState={{ selected: activo }}
            style={[estilos.chip, activo && estilos.chipActivo]}
          >
            {opcion.icono && (
              <MaterialCommunityIcons
                name={opcion.icono}
                size={16}
                color={activo ? '#FFFFFF' : colores.texto}
              />
            )}
            <Text style={[estilos.textoChip, activo && estilos.textoChipActivo]}>{opcion.texto}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export function Fila({
  izquierda,
  titulo,
  subtitulo,
  derecha,
  onPress,
}: {
  izquierda?: ReactNode;
  titulo: string;
  subtitulo?: string;
  derecha?: ReactNode;
  onPress?: () => void;
}) {
  // `derecha` va fuera del Pressable: suele ser otro botón, y un botón dentro de otro
  // no se puede tocar bien (y en la versión web ni siquiera es válido).
  return (
    <View style={estilos.fila}>
      <Pressable
        onPress={onPress}
        disabled={!onPress}
        accessibilityRole={onPress ? 'button' : undefined}
        style={({ pressed }) => [estilos.filaPrincipal, pressed && estilos.presionado]}
      >
        {izquierda}
        <View style={estilos.textosFila}>
          <Text style={estilos.tituloFila}>{titulo}</Text>
          {!!subtitulo && <Text style={estilos.subtituloFila}>{subtitulo}</Text>}
        </View>
        {!derecha && onPress && (
          <MaterialCommunityIcons name="chevron-right" size={24} color={colores.textoSuave} />
        )}
      </Pressable>
      {derecha}
    </View>
  );
}

export function Vacio({ icono, texto }: { icono: NombreIcono; texto: string }) {
  return (
    <View style={estilos.vacio}>
      <MaterialCommunityIcons name={icono} size={40} color={colores.textoSuave} />
      <Text style={estilos.textoVacio}>{texto}</Text>
    </View>
  );
}

export function TextoSuave({ children }: { children: ReactNode }) {
  return <Text style={estilos.textoSuave}>{children}</Text>;
}

export function MensajeError({ texto }: { texto: string | null }) {
  if (!texto) return null;
  return <Text style={estilos.error}>{texto}</Text>;
}

export const estilosComunes = StyleSheet.create({
  filaBotones: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  titulo: { fontSize: 22, fontWeight: '800', color: colores.texto },
});

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { padding: 16, gap: 14, paddingBottom: 40 },
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colores.borde,
    padding: 16,
    gap: 10,
  },
  tituloTarjeta: { fontSize: 13, fontWeight: '800', color: colores.textoSuave, letterSpacing: 0.6 },
  boton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    minHeight: 48,
    paddingHorizontal: 16,
    borderRadius: 12,
    borderWidth: 1.5,
  },
  botonCompacto: { minHeight: 38, paddingHorizontal: 12, borderRadius: 10 },
  presionado: { opacity: 0.6 },
  textoBoton: { fontSize: 16, fontWeight: '700' },
  textoCompacto: { fontSize: 14 },
  campo: { gap: 6 },
  etiqueta: { fontSize: 14, fontWeight: '700', color: colores.texto },
  entrada: {
    borderWidth: 1,
    borderColor: colores.borde,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 16,
    color: colores.texto,
    backgroundColor: '#FFFFFF',
  },
  entradaMultilinea: { minHeight: 90, textAlignVertical: 'top' },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: colores.borde,
    backgroundColor: '#FFFFFF',
  },
  chipActivo: { backgroundColor: colores.primario, borderColor: colores.primario },
  textoChip: { fontSize: 14, color: colores.texto, fontWeight: '600' },
  textoChipActivo: { color: '#FFFFFF' },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 8 },
  filaPrincipal: { flex: 1, flexDirection: 'row', alignItems: 'center', gap: 12 },
  textosFila: { flex: 1 },
  tituloFila: { fontSize: 16, fontWeight: '700', color: colores.texto },
  subtituloFila: { fontSize: 14, color: colores.textoSuave },
  vacio: { alignItems: 'center', gap: 8, paddingVertical: 20 },
  textoVacio: { fontSize: 15, color: colores.textoSuave, textAlign: 'center' },
  textoSuave: { fontSize: 14, color: colores.textoSuave, lineHeight: 20 },
  error: { fontSize: 14, fontWeight: '700', color: colores.peligro },
});
