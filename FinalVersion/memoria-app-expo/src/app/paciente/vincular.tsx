import { useState } from 'react';
import { StyleSheet, Text, TextInput } from 'react-native';

import { EscanerQR } from '@/componentes/EscanerQR';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { paciente as colores } from '@/tema';
import { leerQR } from '@/utilidades/qr';

/** Primera configuración del celular del paciente. La hace un familiar, una sola vez. */
export default function Vincular() {
  const { vincular } = useSesionPaciente();
  const [codigo, setCodigo] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const enviar = async (valor: string) => {
    if (enviando) return;
    setEnviando(true);
    setError(null);
    try {
      // Al vincularse, el layout cambia solo a la pantalla de inicio.
      await vincular(valor);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo vincular.');
      setEnviando(false);
    }
  };

  return (
    <Pantalla titulo="Bienvenido a Memoria" volver={false}>
      <Tarjeta>
        <Text style={estilos.paso}>Este paso lo hace un familiar:</Text>
        <Text style={estilos.texto}>
          1. En la app Memoria Cuidador, entra a Más → Celular del paciente.
        </Text>
        <Text style={estilos.texto}>2. Apunta esta cámara al código que aparece ahí.</Text>
      </Tarjeta>
      <EscanerQR
        alto={300}
        grande
        onLeido={(contenido) => {
          const qr = leerQR(contenido);
          if (qr?.tipo === 'vinculo') enviar(qr.codigo);
          else setError('Ese no es un código para vincular.');
        }}
      />
      <Text style={estilos.texto}>O escribe el código de 6 letras:</Text>
      <TextInput
        value={codigo}
        onChangeText={(texto) => setCodigo(texto.toUpperCase())}
        autoCapitalize="characters"
        autoCorrect={false}
        maxLength={6}
        placeholder="ABC234"
        placeholderTextColor="#B5AA98"
        style={estilos.campo}
        accessibilityLabel="Código de vinculación"
      />
      {error && <Text style={estilos.error}>{error}</Text>}
      <BotonAccion
        etiqueta={enviando ? 'Vinculando…' : 'Vincular'}
        icono="link-variant"
        color={colores.familia}
        desactivado={enviando || codigo.length < 6}
        onPress={() => enviar(codigo)}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  paso: { fontSize: 22, fontWeight: '800', color: colores.texto },
  texto: { fontSize: 22, lineHeight: 30, color: colores.texto },
  campo: {
    fontSize: 40,
    fontWeight: '800',
    letterSpacing: 8,
    textAlign: 'center',
    color: colores.texto,
    backgroundColor: colores.tarjeta,
    borderWidth: 3,
    borderColor: colores.borde,
    borderRadius: 18,
    paddingVertical: 14,
  },
  error: { fontSize: 22, fontWeight: '700', color: colores.sos },
});
