import { useState } from 'react';
import { Share, StyleSheet, Text, View } from 'react-native';

import {
  Boton,
  Chips,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { HORAS_VIGENCIA_CODIGO } from '@/config';
import { crearCodigo } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import { ROLES, type Rol } from '@/tipos';

/** Invita a otro familiar, al médico o a un vecino a formar parte del equipo de cuidado. */
export default conPaciente(function Invitar({ paciente, pacienteId }) {
  const [rol, setRol] = useState<Rol>('familiar');
  const [codigo, setCodigo] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generar = async () => {
    setCargando(true);
    setError(null);
    try {
      setCodigo(await crearCodigo(pacienteId, paciente.nombre, 'cuidador', rol));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo crear la invitación.');
    } finally {
      setCargando(false);
    }
  };

  const compartir = () =>
    Share.share({
      message:
        `Te invito a cuidar a ${paciente.nombre} con la app Memoria Cuidador. ` +
        `Crea tu cuenta y usa el código ${codigo} (vence en ${HORAS_VIGENCIA_CODIGO} horas).`,
    });

  const descripcion = ROLES.find((r) => r.valor === rol)?.descripcion;

  return (
    <PantallaCuidador>
      <Tarjeta titulo="¿A QUIÉN INVITAS?">
        <Chips
          opciones={ROLES.map((r) => ({ valor: r.valor, texto: r.nombre }))}
          valor={rol}
          onCambiar={(nuevo) => {
            setRol(nuevo);
            setCodigo(null);
          }}
        />
        {descripcion && <TextoSuave>{descripcion}</TextoSuave>}
        <Boton texto="Crear código de invitación" icono="ticket-account" onPress={generar} cargando={cargando} />
      </Tarjeta>
      {codigo && (
        <Tarjeta>
          <View style={estilos.centro}>
            <TextoSuave>Código de invitación</TextoSuave>
            <Text style={estilos.codigo}>{codigo}</Text>
            <TextoSuave>
              La otra persona instala Memoria Cuidador, crea su cuenta y elige “Me invitaron a un
              equipo”.
            </TextoSuave>
          </View>
          <Boton texto="Compartir invitación" icono="share-variant" variante="secundario" onPress={compartir} />
        </Tarjeta>
      )}
      <MensajeError texto={error} />
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  centro: { alignItems: 'center', gap: 6 },
  codigo: { fontSize: 34, fontWeight: '900', letterSpacing: 6, color: colores.texto },
});
