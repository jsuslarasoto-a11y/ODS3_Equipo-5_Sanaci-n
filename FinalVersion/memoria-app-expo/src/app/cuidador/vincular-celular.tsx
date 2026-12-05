import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useCallback, useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { CodigoQR } from '@/componentes/CodigoQR';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { Boton, MensajeError, PantallaCuidador, Tarjeta, TextoSuave } from '@/componentes/cuidador/ui';
import { HORAS_VIGENCIA_CODIGO } from '@/config';
import { actualizarPaciente, crearCodigo } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import { qrDeVinculo } from '@/utilidades/qr';

export default conPaciente(function VincularCelular({ paciente, pacienteId }) {
  const [codigo, setCodigo] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const vinculado = !!paciente.dispositivoUid;

  const generar = useCallback(() => {
    setError(null);
    crearCodigo(pacienteId, paciente.nombre, 'dispositivo')
      .then(setCodigo)
      .catch((e) => setError(e instanceof Error ? e.message : 'No se pudo crear el código.'));
  }, [pacienteId, paciente.nombre]);

  useEffect(() => {
    if (!vinculado) generar();
  }, [vinculado, generar]);

  const desvincular = async () => {
    if (!(await confirmar('¿Desvincular su celular?', 'Dejarás de ver su ubicación.', 'Desvincular'))) {
      return;
    }
    await actualizarPaciente(pacienteId, { dispositivoUid: null });
  };

  return (
    <PantallaCuidador>
      {vinculado && (
        <Tarjeta fondo={colores.exitoSuave}>
          <View style={estilos.fila}>
            <MaterialCommunityIcons name="cellphone-check" size={32} color={colores.exito} />
            <Text style={estilos.ok}>El celular de {paciente.nombre} está vinculado.</Text>
          </View>
          <Boton texto="Vincular otro celular" variante="secundario" compacto onPress={generar} />
          <Boton texto="Desvincular" variante="peligro" compacto onPress={desvincular} />
        </Tarjeta>
      )}

      {codigo && (
        <>
          <Tarjeta titulo="PASOS">
            <TextoSuave>1. Instala la app “Memoria” en el celular de {paciente.nombre}.</TextoSuave>
            <TextoSuave>2. Ábrela: te pedirá escanear un código.</TextoSuave>
            <TextoSuave>3. Escanea este código o escribe las 6 letras.</TextoSuave>
            <TextoSuave>
              4. Acepta los permisos de ubicación (elige “Todo el tiempo”) y de notificaciones.
            </TextoSuave>
          </Tarjeta>
          <Tarjeta>
            <View style={estilos.centro}>
              <CodigoQR valor={qrDeVinculo(codigo)} tamano={230} />
              <Text style={estilos.codigo}>{codigo}</Text>
              <TextoSuave>Vence en {HORAS_VIGENCIA_CODIGO} horas.</TextoSuave>
            </View>
          </Tarjeta>
        </>
      )}
      <MensajeError texto={error} />
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  ok: { flex: 1, fontSize: 16, fontWeight: '700', color: colores.exito },
  centro: { alignItems: 'center', gap: 8 },
  codigo: { fontSize: 34, fontWeight: '900', letterSpacing: 6, color: colores.texto },
});
