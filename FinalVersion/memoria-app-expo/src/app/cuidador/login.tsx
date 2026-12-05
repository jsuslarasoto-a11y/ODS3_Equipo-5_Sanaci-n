import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Boton, Campo, Chips, MensajeError, PantallaCuidador, Tarjeta } from '@/componentes/cuidador/ui';
import { iniciarSesion, recuperarContrasena, registrarCuidador } from '@/datos/api';
import { cuidador as colores } from '@/tema';

type Modo = 'entrar' | 'registro';

function mensajeDeError(error: unknown): string {
  const codigo = (error as { code?: string })?.code ?? '';
  if (codigo.includes('invalid-credential') || codigo.includes('wrong-password')) {
    return 'Correo o contraseña incorrectos.';
  }
  if (codigo.includes('email-already-in-use')) return 'Ya existe una cuenta con ese correo.';
  if (codigo.includes('weak-password')) return 'La contraseña debe tener al menos 6 caracteres.';
  if (codigo.includes('invalid-email')) return 'El correo no es válido.';
  if (codigo.includes('user-not-found')) return 'No hay ninguna cuenta con ese correo.';
  if (codigo.includes('too-many-requests')) return 'Demasiados intentos. Espera unos minutos.';
  if (codigo.includes('network')) return 'Sin conexión a internet.';
  return 'No se pudo completar. Intenta de nuevo.';
}

export default function Login() {
  const margen = useSafeAreaInsets();
  const [modo, setModo] = useState<Modo>('entrar');
  const [nombre, setNombre] = useState('');
  const [telefono, setTelefono] = useState('');
  const [correo, setCorreo] = useState('');
  const [contrasena, setContrasena] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [recuperando, setRecuperando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  const recuperar = async () => {
    setError(null);
    setAviso(null);
    if (!correo.trim()) {
      setError('Escribe arriba el correo de tu cuenta y vuelve a tocar "¿Olvidaste tu contraseña?".');
      return;
    }
    setRecuperando(true);
    try {
      await recuperarContrasena(correo);
      setAviso(
        `Te enviamos un correo a ${correo.trim()} con un enlace para crear una contraseña nueva. ` +
          'Si no lo ves en unos minutos, revisa la carpeta de spam.',
      );
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setRecuperando(false);
    }
  };

  const enviar = async () => {
    setError(null);
    setAviso(null);
    if (modo === 'registro' && !nombre.trim()) {
      setError('Escribe tu nombre.');
      return;
    }
    setEnviando(true);
    try {
      // Al iniciar sesión el layout cambia solo de pantalla.
      if (modo === 'entrar') await iniciarSesion(correo, contrasena);
      else await registrarCuidador({ nombre: nombre.trim(), telefono: telefono.trim() }, correo, contrasena);
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  };

  return (
    <View style={[estilos.fondo, { paddingTop: margen.top }]}>
      <PantallaCuidador>
        <View style={estilos.marca}>
          <MaterialCommunityIcons name="hand-heart" size={56} color={colores.primario} />
          <Text style={estilos.titulo}>Memoria Cuidador</Text>
          <Text style={estilos.subtitulo}>
            Cuida a tu familiar: ubicación, medicinas, agenda y emergencias en un solo lugar.
          </Text>
        </View>
        <Tarjeta>
          <Chips
            opciones={[
              { valor: 'entrar', texto: 'Ya tengo cuenta' },
              { valor: 'registro', texto: 'Crear cuenta' },
            ]}
            valor={modo}
            onCambiar={setModo}
          />
          {modo === 'registro' && (
            <>
              <Campo etiqueta="Tu nombre" value={nombre} onChangeText={setNombre} placeholder="Ana López" />
              <Campo
                etiqueta="Tu teléfono"
                value={telefono}
                onChangeText={setTelefono}
                keyboardType="phone-pad"
                placeholder="Con lada, ej. +52 55 1234 5678"
              />
            </>
          )}
          <Campo
            etiqueta="Correo"
            value={correo}
            onChangeText={setCorreo}
            keyboardType="email-address"
            autoCapitalize="none"
            autoComplete="email"
          />
          <Campo
            etiqueta="Contraseña"
            value={contrasena}
            onChangeText={setContrasena}
            secureTextEntry
            autoComplete={modo === 'entrar' ? 'current-password' : 'new-password'}
          />
          <MensajeError texto={error} />
          {aviso && <Text style={estilos.aviso}>{aviso}</Text>}
          <Boton
            texto={modo === 'entrar' ? 'Entrar' : 'Crear cuenta'}
            icono={modo === 'entrar' ? 'login' : 'account-plus'}
            onPress={enviar}
            cargando={enviando}
            desactivado={!correo || !contrasena}
          />
          {modo === 'entrar' && (
            <Pressable
              onPress={recuperar}
              disabled={recuperando}
              accessibilityRole="button"
              hitSlop={8}
              style={estilos.olvide}
            >
              <Text style={estilos.textoOlvide}>
                {recuperando ? 'Enviando correo…' : '¿Olvidaste tu contraseña?'}
              </Text>
            </Pressable>
          )}
        </Tarjeta>
      </PantallaCuidador>
    </View>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  marca: { alignItems: 'center', gap: 6, paddingVertical: 24 },
  titulo: { fontSize: 28, fontWeight: '800', color: colores.texto },
  subtitulo: { fontSize: 15, color: colores.textoSuave, textAlign: 'center', maxWidth: 320 },
  aviso: { fontSize: 14, fontWeight: '600', color: colores.exito, lineHeight: 20 },
  olvide: { alignSelf: 'center', paddingVertical: 6 },
  textoOlvide: { fontSize: 15, fontWeight: '700', color: colores.primario },
});
